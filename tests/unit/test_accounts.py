"""Offline ASGI + ephemeral SQLite; no installed services or persistent migrations."""
import json
import time
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, update
from sqlalchemy.pool import StaticPool

from contracts.models import Evidence, Verdict
from scd_shared.cache import ResultCache, ResultScope
from services.gateway.src.main import app as gateway
from services.profile.src.account_routes import accounts
from services.profile.src.accounts import AccountsService
from services.profile.src.accounts_repository import (
    AccountProfile,
    AccountsRepository,
    ApprovalRecord,
    AuthWindow,
    ConversationRecord,
    RunRecord,
    SessionRecord,
    UserRecord,
)
from services.profile.src.main import app as profile
from services.profile.src.repository import Base
from services.profile.src.result_cache import CachedResults, ResultVersions
from services.profile.src.security import HASH_SLOT, digest, password_matches

HEADERS = {"x-scd-client": "web", "origin": "http://localhost:8080"}
PASSWORD = "local-test-password-123"
EDIT = {"expected_version": 0, "skills": ["python"], "hours_per_week": 10,
        "weeks_available": 4, "team_size": 2, "compute": "laptop", "goal": "portfolio",
        "interests": ["education"]}


@pytest.fixture
def world():
    engine = create_engine("sqlite://", poolclass=StaticPool,
                           connect_args={"check_same_thread": False},
                           execution_options={"schema_translate_map": {"scd_app": None}})
    Base.metadata.create_all(engine)
    repository = AccountsRepository(engine)
    profile.dependency_overrides[accounts] = lambda: AccountsService(repository)

    async def route(request):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=profile)) as inner:
            return await inner.request(request.method, str(request.url), content=request.content,
                                       headers=request.headers)

    def client():
        return httpx.AsyncClient(transport=httpx.MockTransport(route))

    wrapper = FastAPI()
    wrapper.mount("/api", gateway)
    with patch("services.gateway.src.main.client", client), patch.dict(
        "os.environ", COOKIE_SECURE="false"), TestClient(wrapper) as a, TestClient(wrapper) as b:
        yield a, b, repository
    profile.dependency_overrides.clear()
    engine.dispose()


def account(client, name="alice"):
    credentials = {"username": name, "password": PASSWORD}
    assert client.post("/api/auth/register", json=credentials, headers=HEADERS).status_code == 201
    response = client.post("/api/auth/login", json=credentials, headers=HEADERS)
    assert response.status_code == 200
    client.headers.update({**HEADERS, "x-csrf-token": response.json()["csrf_token"]})
    return response.json()["user_id"], response


def idea(client):
    return client.post("/api/ideas", json={"title": "Planner", "description": "Plan coursework deadlines"}).json()


def test_passwords_session_storage_cookie_logout(world):
    a, _, repo = world
    owner, response = account(a)
    header = response.headers["set-cookie"]
    assert "HttpOnly" in header and "SameSite=strict" in header and "Path=/api" in header
    raw = a.cookies.get("scd_session")
    with repo.engine.connect() as connection:
        saved = connection.execute(select(UserRecord.password_hash)).scalar_one()
        stored = connection.execute(select(SessionRecord.token_hash)).scalar_one()
    assert PASSWORD not in saved and password_matches(PASSWORD, saved)
    assert not password_matches("wrong password", saved)
    assert raw != stored and digest(raw) == stored
    assert a.get("/api/auth/session").json()["user_id"] == owner
    assert a.post("/api/auth/logout", json={}).status_code == 200
    a.cookies.set("scd_session", raw, path="/api")
    assert a.get("/api/me/profile").status_code == 401


def test_secure_cookie_default(world, monkeypatch):
    a, _, _ = world
    monkeypatch.setenv("COOKIE_SECURE", "true")
    a.post("/api/auth/register", json={"username": "secure-user", "password": PASSWORD}, headers=HEADERS)
    result = a.post("/api/auth/login", json={"username": "secure-user", "password": PASSWORD}, headers=HEADERS)
    assert "Secure" in result.headers["set-cookie"]


@pytest.mark.parametrize("path", ["/me/profile", "/ideas", "/runs", "/approvals", "/verdict-references"])
def test_unauthenticated_denied(world, path):
    assert world[0].get("/api"+path).status_code == 401


def test_expired_revoked_and_rotated_session(world):
    a, _, repo = world
    account(a)
    old = a.cookies.get("scd_session")
    credentials = {"username": "alice", "password": PASSWORD}
    a.post("/api/auth/login", json=credentials)
    assert repo.session(digest(old)) is None
    with repo.engine.begin() as connection:
        connection.execute(update(SessionRecord).values(expires_at=time.time()-1))
    assert a.get("/api/auth/session").status_code == 401


def test_csrf_and_origin_checks(world):
    a, _, _ = world
    account(a)
    assert a.put("/api/me/profile", json=EDIT, headers={"x-csrf-token": "wrong"}).status_code == 403
    assert a.put("/api/me/profile", json=EDIT, headers={"origin": "https://evil.example"}).status_code == 403
    assert a.put("/api/me/profile", json=EDIT, headers={"sec-fetch-site": "cross-site"}).status_code == 403
    assert a.post("/api/auth/login", json={"username": "alice", "password": PASSWORD},
                  headers={"x-scd-client": ""}).status_code == 403


def test_profile_ownership_version_and_fresh_service(world):
    a, b, repo = world
    owner, _ = account(a)
    account(b, "bob")
    assert a.put("/api/me/profile", json={**EDIT, "user_id": "bob"}).status_code == 422
    first = a.put("/api/me/profile", json=EDIT)
    assert first.status_code == 200 and first.json()["profile"]["version"] == 1
    assert b.get("/api/me/profile").json()["profile"] is None
    assert a.put("/api/me/profile", json=EDIT).status_code == 409
    updated = a.put("/api/me/profile", json={**EDIT, "expected_version": 1, "hours_per_week": 12})
    assert updated.json()["profile"]["version"] == 2
    fresh = AccountsService(AccountsRepository(repo.engine))
    assert fresh.profile(owner)["hours_per_week"] == 12
    assert repo.get(AccountProfile, owner, owner)["version"] == 2


def test_ideas_versions_runs_and_cross_account_access(world):
    a, b, repo = world
    owner, _ = account(a)
    account(b, "bob")
    a.put("/api/me/profile", json=EDIT)
    saved = idea(a)
    key = saved["id"]
    edit = {"title": "Smaller planner", "description": "Reduced coursework scope", "expected_version": 1}
    assert b.get(f"/api/ideas/{key}").status_code == 404
    assert b.put(f"/api/ideas/{key}", json=edit).status_code == 404
    assert b.get(f"/api/ideas/{key}/versions").status_code == 404
    assert b.post("/api/runs", json={"idea_id": key, "mode": "validate"}).status_code == 404
    assert a.put(f"/api/ideas/{key}", json=edit).json()["version"] == 2
    assert a.put(f"/api/ideas/{key}", json=edit).status_code == 409
    assert len(a.get(f"/api/ideas/{key}/versions").json()["items"]) == 2
    run = a.post("/api/runs", json={"idea_id": key, "mode": "validate"}).json()
    assert run["state"] == "CLARIFYING" and run["execution_available"] is False
    run_id = run["id"]
    assert b.get(f"/api/runs/{run_id}").status_code == 404
    assert b.get(f"/api/runs/{run_id}/conversation").status_code == 404
    message = {"expected_version": 1, "message": "A two-person student team"}
    assert b.post(f"/api/runs/{run_id}/conversation", json=message).status_code == 404
    assert a.post(f"/api/runs/{run_id}/conversation", json=message).json()["version"] == 2
    assert a.post(f"/api/runs/{run_id}/conversation", json=message).status_code == 409
    fresh = AccountsRepository(repo.engine)
    assert fresh.get(RunRecord, owner, run_id)["idea_version"] == 2
    assert fresh.get(ConversationRecord, owner, run_id)["messages"][0]["text"] == message["message"]


def test_approval_is_owned_durable_and_not_executed(world):
    a, b, repo = world
    owner, _ = account(a)
    account(b, "bob")
    # Trusted producer fixture, not a browser endpoint or a real budget reservation.
    repo.write(ApprovalRecord, owner, "pending-test", 0,
               {"status": "pending", "run_id": "fixture-run", "estimated_tokens": 200,
                "estimated_cost_usd": 0, "fixture": True})
    payload = {"expected_version": 1, "decision": "approved"}
    assert b.get("/api/approvals").json()["items"] == []
    assert b.post("/api/approvals/pending-test/decision", json=payload).status_code == 404
    assert a.post("/api/approvals/pending-test/decision", json=payload).json()["status"] == "approved"
    assert a.post("/api/approvals/pending-test/decision", json=payload).status_code == 409
    assert AccountsRepository(repo.engine).get(ApprovalRecord, owner, "pending-test")["version"] == 2


def test_bad_login_validation_and_durable_throttle(world):
    a, _, repo = world
    account(a)
    assert a.post("/api/auth/login", json={"username": "alice", "password": "incorrect-password"}).status_code == 401
    assert a.post("/api/auth/register", json={"username": "new", "password": "short"}).status_code == 422
    assert a.post("/api/auth/register", json={"username": "ALICE", "password": PASSWORD}).status_code == 409
    with repo.engine.begin() as connection:
        connection.execute(update(AuthWindow).where(AuthWindow.key == digest("login:alice")).values(attempts=10))
    assert a.post("/api/auth/login", json={"username": "alice", "password": PASSWORD}).status_code == 429


def test_password_hash_concurrency_is_bounded(world):
    a, _, _ = world
    with HASH_SLOT:
        response = a.post("/api/auth/register", headers=HEADERS,
                          json={"username": "busy-user", "password": PASSWORD})
    assert response.status_code == 503
    assert response.json()["message"] == "Authentication busy; please try again"


class FakeCache:
    def __init__(self):
        self.rows = {}
    def get(self, key):
        return self.rows.get(key)
    def setex(self, key, ttl, value):
        self.rows[key] = value
        self.last_ttl = ttl


def test_cache_every_version_identity_ttl_and_observation(caplog):
    backend = FakeCache()
    cache = ResultCache(backend, 60)
    scope = ResultScope("alice", 1, "idea-a", 1, "r1", "c1", "m1", "s1", "p1", "e1")
    cache.put("retrieval", scope, "query", {"items": ["fixture"]})
    with caplog.at_level("INFO", logger="scd.cache"):
        assert cache.get("retrieval", scope, "query") == {"items": ["fixture"]}
    assert '"hit": true' in caplog.text
    assert backend.last_ttl == 60
    for field, value in scope.__dict__.items():
        altered = replace(scope, **{field: value+1 if isinstance(value, int) else value+"-changed"})
        assert cache.get("retrieval", altered, "query") is None
    assert cache.get("verdict", scope, "query") is None
    assert cache.get("retrieval", scope, "other query") is None
    backend.rows[cache.key("retrieval", scope, "query")] = "not-json"
    assert cache.get("retrieval", scope, "query") is None
    with pytest.raises(ValueError):
        ResultCache(backend, 0)


def test_development_verdict_fixtures_match_shared_contract():
    path = Path("services/ui/src/phase02-fixtures.json")
    fixtures = json.loads(path.read_text())
    assert {f["verdict"]["verdict"] for f in fixtures} == {"GO", "PIVOT", "NO-GO", "INSUFFICIENT_EVIDENCE"}
    for fixture in fixtures:
        assert fixture["fixture"] is True
        Verdict.model_validate(fixture["verdict"])
        for item in fixture["evidence"]:
            Evidence.model_validate(item)


def test_authorized_result_adapter_invalidation_after_profile_edit(world):
    a, b, repo = world
    owner, _ = account(a)
    other, _ = account(b, "bob")
    a.put("/api/me/profile", json=EDIT)
    saved = idea(a)
    service = CachedResults(AccountsService(repo), ResultCache(FakeCache()))
    versions = ResultVersions("r1", "c1", "m1", "s1", "p1", "e1")
    calls = []
    def producer():
        calls.append(True)
        return {"fixture": True}
    assert service.resolve("retrieval", owner, saved["id"], "planner", versions, producer)[1] is False
    assert service.resolve("retrieval", owner, saved["id"], "planner", versions, producer)[1] is True
    a.put("/api/me/profile", json={**EDIT, "expected_version": 1})
    assert service.resolve("retrieval", owner, saved["id"], "planner", versions, producer)[1] is False
    assert len(calls) == 2
    with pytest.raises(Exception) as error:
        service.resolve("retrieval", other, saved["id"], "planner", versions, producer)
    assert error.value.status_code == 404
    assert len(calls) == 2
