"""Offline workflow integration against an ephemeral database and explicit synthetic providers."""

import asyncio
import copy
import importlib
import io
import json
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from unittest.mock import patch

import httpx
import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from contracts.workflows import Caps, IdeationInput, WorkflowStart, usage
from scd_shared.workflow_models import WorkflowBase, WorkflowReservation
from services.ideation.src.debate import debate
from services.orchestrator.src.engine import ALLOWANCE, Coordinator
from services.orchestrator.src.providers import ReplayProvider
from services.orchestrator.src.store import Store
from services.profile.src.accounts_repository import AccountProfile, IdeaRecord, IdeaVersion
from services.profile.src.repository import Base
from services.verdict.src.configuration import load_settings
from services.verdict.src.engine import evaluate
from services.verdict.src.examples import example_request


@pytest.fixture
def world():
    engine = create_engine(
        "sqlite://",
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
        execution_options={"schema_translate_map": {"scd_app": None}},
    )
    Base.metadata.create_all(engine)
    WorkflowBase.metadata.create_all(engine)
    profile = example_request().profile.model_copy(update={"user_id": "alice"})
    with Session(engine) as db, db.begin():
        db.add(
            AccountProfile(
                id="alice", owner_id="alice", version=1, payload=profile.model_dump(mode="json")
            )
        )

    async def config():
        return load_settings().model_dump(mode="json")

    async def verdict(payload):
        return evaluate(payload, load_settings().configs[payload.profile.goal]).model_dump(
            mode="json"
        )

    store = Store(engine)
    yield Coordinator(store, ReplayProvider(), verdict, config), store
    engine.dispose()


def start(layer, **kwargs):
    return asyncio.run(
        layer.start(
            "alice",
            kwargs.pop("key", "unique-key"),
            WorkflowStart(
                profile_version=1,
                title="Deadline planner",
                description="Manual deadlines and completion tracking",
                **kwargs,
            ),
        )
    )


def spending_grant(world, **allowance):
    layer, store = world
    run = start(layer, customer="Students")
    store.lease(run["id"], "test")
    store.checkpoint(run["id"], "test", "RETRIEVING")
    grant = store.reserve(run["id"], {"model": usage(**allowance).model_dump()})["model"]
    store.receipt(grant)
    return store, run, grant


def test_parallel_calls_cannot_exceed_operation_budget(world):
    store, run, grant = spending_grant(world, requests=1, tokens=200, steps=1)

    def authorize(number):
        try:
            return store.spending_call(
                grant, str(number), allowance=usage(requests=1, tokens=200).model_dump()
            )["authorized"]
        except HTTPException as exc:
            assert exc.status_code == 409
            return False

    with ThreadPoolExecutor(max_workers=4) as executor:
        assert sum(executor.map(authorize, range(4))) == 1
    assert store.get(run["id"])["spent"]["requests"] == 0
    assert store.get(run["id"])["reserved"]["tokens"] == 200


def test_call_receipts_release_only_unused_allowance_and_reconcile_exactly(world):
    store, run, grant = spending_grant(world, requests=2, tokens=300, steps=1)
    first = usage(requests=1, tokens=200).model_dump()
    assert store.spending_call(grant, "first", allowance=first)["authorized"]
    assert not store.spending_call(grant, "first", allowance=first)["authorized"]
    with pytest.raises(HTTPException):
        store.spending_call(grant, "retry", allowance=first)
    observed = usage(requests=1, tokens=80).model_dump()
    assert store.spending_call(grant, "first", actual=observed)["state"] == "SETTLED"
    assert store.spending_call(grant, "first", actual=observed)["state"] == "SETTLED"
    with pytest.raises(HTTPException):
        store.spending_call(grant, "first", actual=first)
    assert store.spending_call(grant, "retry", allowance=first)["authorized"]
    with pytest.raises(HTTPException):
        store.receipt(grant, usage(requests=1, tokens=80, steps=1).model_dump())
    store.spending_call(grant, "retry", actual=observed)
    with pytest.raises(HTTPException):
        store.receipt(grant, usage(steps=1).model_dump())
    total = usage(requests=2, tokens=160, steps=1).model_dump()
    store.receipt(grant, total)
    assert store.get(run["id"])["spent"] == total
    assert store.get(run["id"])["reserved"] == usage().model_dump()
    store.save_output(run["id"], "model", {"scores": []})
    assert store.operation(run["id"], "model")["output"] == {"scores": []}
    with Session(store.engine) as db:
        reservation = db.get(WorkflowReservation, grant["reservation_id"])
        assert reservation.output["_spending_calls"]["retry"]["actual"] == observed


def test_call_scope_expiry_and_claim_are_required(world):
    store, run, grant = spending_grant(world, requests=1, tokens=100, steps=1)
    allowance = usage(requests=1, tokens=50).model_dump()
    for field in ("owner_id", "operation_id", "token"):
        with pytest.raises(HTTPException) as exc:
            store.spending_call({**grant, field: "forged"}, "call", allowance=allowance)
        assert exc.value.status_code == 403
    with Session(store.engine) as db, db.begin():
        reservation = db.get(WorkflowReservation, grant["reservation_id"])
        reservation.expires_at = 0
    with pytest.raises(HTTPException) as exc:
        store.spending_call(grant, "call", allowance=allowance)
    assert exc.value.status_code == 409
    assert "_spending_calls" not in str(store.get(run["id"]))


def test_uncertain_call_remains_held_across_store_restart(world):
    store, run, grant = spending_grant(world, requests=2, tokens=200, steps=1)
    allowance = usage(requests=1, tokens=100).model_dump()
    store.spending_call(grant, "call", allowance=allowance)
    store.uncertain(run["id"], "model")
    restarted = Store(store.engine)
    with pytest.raises(HTTPException):
        restarted.receipt(grant, usage(steps=1).model_dump())
    with pytest.raises(HTTPException):
        restarted.spending_call(grant, "retry", allowance=allowance)
    restarted.spending_call(grant, "call", actual=allowance)
    restarted.receipt(grant, usage(requests=1, tokens=100, steps=1).model_dump())
    assert restarted.get(run["id"])["spent"]["tokens"] == 100


def test_provider_call_overage_is_retained_and_stops_further_dispatch(world):
    store, run, grant = spending_grant(world, requests=2, tokens=200, steps=1)
    store.spending_call(grant, "call", allowance=usage(requests=1, tokens=50).model_dump())
    store.spending_call(grant, "call", actual=usage(requests=1, tokens=60).model_dump())
    assert store.get(run["id"])["state"] == "FAILED"
    with pytest.raises(HTTPException):
        store.spending_call(grant, "retry", allowance=usage(requests=1, tokens=50).model_dump())
    store.receipt(grant, usage(requests=1, tokens=60, steps=1).model_dump())
    assert store.get(run["id"])["spent"]["tokens"] == 60


def test_call_http_contract_checks_credentials_and_rejects_duplicate_dispatch(world):
    from services.orchestrator.src.main import app

    layer, _ = world
    store, run, grant = spending_grant(world, requests=1, tokens=100, steps=1)
    credential = {key: value for key, value in grant.items() if key != "state"}
    with patch("services.orchestrator.src.main.coordinator", return_value=layer):
        client = TestClient(app)
        request = {**credential, "call_id": "native-attempt-1",
                   "allowance": usage(requests=1, tokens=100).model_dump()}
        assert client.post("/internal/reservations/authorize-call", json=request).json()["authorized"]
        assert not client.post("/internal/reservations/authorize-call", json=request).json()["authorized"]
        assert client.post(
            "/internal/reservations/authorize-call", json={**request, "token": "forged"}
        ).status_code == 403
        response = client.post("/internal/reservations/settle-call", json={
            **credential, "call_id": "native-attempt-1",
            "actual": usage(requests=1, tokens=45).model_dump(),
        })
        assert response.status_code == 200 and response.json()["state"] == "SETTLED"
    assert store.get(run["id"])["reserved"]["requests"] == 1


@pytest.mark.parametrize("native_mode", ["valid", "invalid_json", "unknown_outcome", "budget_denied"])
def test_reserved_model_chain_over_http_contracts(world, monkeypatch, native_mode):
    """M9 -> M10 -> M5 -> M3, with real routes/ledger and fake model/provider only."""
    from services.orchestrator.src import main as coordinator_api
    from services.scorer.src import main as scorer_api
    from services.scorer.src import reserved_inference
    from services.tools.src import hosted
    from services.tools.src import main as tools_api
    from services.validators.src import main as validators_api

    layer, store = world
    run = start(layer, customer="Students", caps=Caps(tokens=100000))
    store.lease(run["id"], "test")
    store.checkpoint(run["id"], "test", "RETRIEVING")
    grant = store.reserve(run["id"], {
        "candidate0:demand": usage(requests=4, tokens=1 if native_mode == "budget_denied" else 10240,
                                   steps=1).model_dump()
    })["candidate0:demand"]
    credential = {key: value for key, value in grant.items() if key != "state"}
    monkeypatch.delenv("FIXTURE_MODE", raising=False)
    monkeypatch.setenv("HOSTED_FREE_TIER_CONFIRMED", "true")
    monkeypatch.setenv("HOSTED_API_KEY", "offline-fake-not-a-credential")
    monkeypatch.setenv("SCORER_MODEL_ID", "offline-tuned-model")
    calls = []
    evidence = example_request().evidence

    def output():
        return json.dumps({"score": 3.0, "confidence": 0.8,
                           "evidence_ids": [evidence[0].evidence_id],
                           "reason": "Synthetic response for route/budget mechanics"})

    class FakeModel:
        def create_chat_completion(self, **kwargs):
            calls.append("native")
            if native_mode == "unknown_outcome":
                raise TimeoutError("Synthetic uncertain execution")
            return {"choices": [{"message": {"content": output() if native_mode == "valid" else "bad-json"}}],
                    "usage": {"prompt_tokens": 20, "completion_tokens": 10, "total_tokens": 30}}

    async def fake_provider(model, method, contents, api_key):
        calls.append(method)
        if method == "countTokens":
            return {"totalTokens": 100}
        return {"candidates": [{"content": {"parts": [{"text": output()}]}}],
                "usageMetadata": {"totalTokenCount": 150}}

    monkeypatch.setattr(reserved_inference, "_load_local_gguf", lambda _: FakeModel())
    monkeypatch.setattr(hosted, "provider_post", fake_provider)
    monkeypatch.setattr(coordinator_api, "coordinator", lambda: layer)
    original_client = httpx.AsyncClient
    clients = {"orchestrator": TestClient(coordinator_api.app),
               "scorer": TestClient(scorer_api.app), "tools": TestClient(tools_api.app)}

    async def transport(request):
        assert request.url.host in clients, "Offline test attempted an external connection"
        response = clients[request.url.host].post(request.url.path, json=json.loads(request.content))
        return httpx.Response(response.status_code, json=response.json())

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: original_client(
        **kwargs, transport=httpx.MockTransport(transport)
    ))
    response = TestClient(validators_api.app).post("/workflow/demand", json={
        "reservation": credential,
        "context": {"run_id": run["id"], "profile": run["profile"], "idea": run["idea"],
                    "versions": {"rubric": "v1", "prompt": "v1"},
                    "evidence": [item.model_dump(mode="json") for item in evidence]},
    })
    if native_mode == "unknown_outcome":
        assert response.status_code == 409  # Final receipt cannot refund an uncertain native call.
        assert calls == ["native"]
        assert store.get(run["id"])["reserved"]["requests"] == 4
        assert store.operation(run["id"], "candidate0:demand")["state"] == "CLAIMED"
        return
    assert response.status_code == 200, response.text
    body = response.json()
    if native_mode == "valid":
        assert calls == ["native"]
        assert body["actual"] == usage(requests=1, tokens=30, steps=1).model_dump()
        assert body["output"]["scores"][0]["model"] == "offline-tuned-model"
    elif native_mode == "invalid_json":
        assert calls == ["native", "native", "countTokens", "generateContent"]
        assert body["actual"] == usage(requests=4, tokens=210, steps=1).model_dump()
        assert body["output"]["scores"][0]["model"] == "gemini-3.5-flash-lite"
    else:
        assert calls == []
        assert body["output"]["scores"][0]["status"] == "ABSTAINED"
        assert body["actual"] == usage(steps=1).model_dump()
    assert store.get(run["id"])["spent"] == body["actual"]
    assert store.operation(run["id"], "candidate0:demand")["state"] == "SETTLED"


def test_clarification_survives_new_coordinator_and_completes(world):
    layer, store = world
    run = start(layer)
    asyncio.run(layer.drive(run["id"]))
    run = store.get(run["id"], "alice")
    assert run["state"] == "CLARIFYING"
    assert run["spent"]["requests"] == 0
    body = {
        "expected_version": run["version"],
        "question_id": "customer",
        "answer": "University students",
    }
    answered = store.mutate(run["id"], "alice", "answer-key", body, "answer")
    assert store.mutate(run["id"], "alice", "answer-key", body, "answer") == answered
    resumed = Coordinator(
        Store(store.engine), layer.provider, layer.verdict_call, layer.config_call
    )
    asyncio.run(resumed.drive(run["id"]))
    result = store.get(run["id"])
    assert result["state"] == "COMPLETED", result
    assert result["artifacts"]["results"][0]["decision"]["score"] == 70.5
    assert result["spent"]["requests"] == 6
    events = store.events(run["id"], "alice")
    assert [e["sequence"] for e in events] == list(range(1, len(events) + 1))
    assert "'token':" not in str(events)


def test_budget_pauses_before_dispatch_and_approval_is_versioned(world):
    layer, store = world
    run = start(layer, customer="Students", caps=Caps(requests=0))
    asyncio.run(layer.drive(run["id"]))
    run = store.get(run["id"])
    assert run["state"] == "WAITING_APPROVAL"
    assert run["spent"]["requests"] == run["reserved"]["requests"] == 0
    body = {
        "expected_version": run["version"] - 1,
        "approval_id": run["approval"]["id"],
        "decision": "approved",
    }
    with pytest.raises(HTTPException) as error:
        store.mutate(run["id"], "alice", "decision-key", body, "approval")
    assert error.value.status_code == 409
    body["expected_version"] = run["version"]
    body["decision"] = "declined"
    store.mutate(run["id"], "alice", "decision-key", body, "approval")
    assert store.get(run["id"])["state"] == "CANCELLED"


def test_parallel_reservations_cannot_overspend_and_claim_is_once(world):
    layer, store = world
    run = start(layer, customer="Students", caps=Caps(requests=1))
    assert store.lease(run["id"], "test")
    store.checkpoint(run["id"], "test", "RETRIEVING")
    with ThreadPoolExecutor(4) as executor:
        results = list(executor.map(lambda i: attempt(store, run["id"], i), range(4)))
    grants = [value for value in results if value]
    assert len(grants) == 1
    grant = next(iter(grants[0].values()))
    assert store.receipt(grant)["authorized"] is True
    assert store.receipt(grant)["authorized"] is False
    with pytest.raises(HTTPException):
        store.receipt(grant, release=True)
    store.receipt(grant, usage(requests=1, steps=1).model_dump())
    store.receipt(grant, usage(requests=1, steps=1).model_dump())
    assert store.get(run["id"])["spent"]["requests"] == 1


def attempt(store, run_id, i):
    try:
        return store.reserve(run_id, {f"op{i}": ALLOWANCE})
    except HTTPException:
        return None


def test_identity_idempotency_and_secret_scope(world):
    layer, store = world
    run = start(layer, customer="Students")
    assert start(layer, customer="Students")["id"] == run["id"]
    with pytest.raises(HTTPException):
        start(layer, customer="Different customer")
    with pytest.raises(HTTPException) as error:
        store.get(run["id"], "bob")
    assert error.value.status_code == 404
    store.lease(run["id"], "test")
    store.checkpoint(run["id"], "test", "RETRIEVING")
    grant = store.reserve(run["id"], {"search": ALLOWANCE})["search"]
    forged = {**grant, "owner_id": "bob"}
    with pytest.raises(HTTPException):
        store.receipt(forged)
    assert grant["token"] not in str(store.get(run["id"]))
    with Session(store.engine) as db:
        reservation = db.scalar(select(WorkflowReservation))
        assert reservation.token_hash != grant["token"]


def test_unknown_dispatch_retains_allowance(world):
    layer, store = world
    run = start(layer, customer="Students")
    store.lease(run["id"], "test")
    store.checkpoint(run["id"], "test", "RETRIEVING")
    grant = store.reserve(run["id"], {"search": ALLOWANCE})["search"]
    store.receipt(grant)
    store.uncertain(run["id"], "search")
    assert store.get(run["id"])["reserved"]["requests"] == 1
    assert store.operation(run["id"], "search")["state"] == "RECONCILING"
    store.receipt(grant, usage(requests=1).model_dump())
    assert store.get(run["id"])["reserved"]["requests"] == 0


def test_stale_profile_is_not_published(world):
    layer, store = world
    original = layer.verdict_call

    async def edited(payload):
        with Session(store.engine) as db, db.begin():
            profile = db.get(AccountProfile, "alice")
            profile.version = 2
        return await original(payload)

    layer.verdict_call = edited
    run = start(layer, customer="Students")
    asyncio.run(layer.drive(run["id"]))
    assert store.get(run["id"])["state"] == "FAILED"
    assert "results" not in store.get(run["id"])["artifacts"]


def test_four_agents_are_dispatched_concurrently(world):
    layer, store = world
    original = layer.provider.dispatch
    active, maximum = 0, 0

    async def tracking(operation, context, grant):
        nonlocal active, maximum
        if operation in {"demand", "competition", "feasibility", "risk"}:
            active += 1
            maximum = max(maximum, active)
            await asyncio.sleep(0.01)
            active -= 1
        return await original(operation, context, grant)

    layer.provider.dispatch = tracking
    run = start(layer, customer="Students")
    asyncio.run(layer.drive(run["id"]))
    assert store.get(run["id"])["state"] == "COMPLETED"
    assert maximum == 4


def test_different_capacity_changes_gate_and_discover_has_citations(world):
    layer, store = world
    run = start(layer, customer="Students")
    asyncio.run(layer.drive(run["id"]))
    with Session(store.engine) as db, db.begin():
        profile = db.get(AccountProfile, "alice")
        changed = copy.deepcopy(profile.payload)
        changed["hours_per_week"] = 5
        profile.payload = changed
    second = start(layer, customer="Students", key="other-key")
    asyncio.run(layer.drive(second["id"]))
    assert store.get(second["id"])["artifacts"]["results"][0]["decision"]["verdict"] == "NO-GO"
    original_dispatch = layer.provider.dispatch
    debate_contexts = []

    async def capture_context(operation, context, grant):
        if operation in {"ideator", "gap_analyst", "skeptic"}:
            assert context["run_id"] == grant["run_id"]
            assert context["profile"]["user_id"] == grant["owner_id"]
            assert "input" in context and "versions" in context
            debate_contexts.append(operation)
        return await original_dispatch(operation, context, grant)

    layer.provider.dispatch = capture_context
    discovered = asyncio.run(
        layer.start(
            "alice",
            "discover-key",
            WorkflowStart(profile_version=1, query="deadline tools", customer="Students"),
            "discover",
        )
    )
    asyncio.run(layer.drive(discovered["id"]))
    final = store.get(discovered["id"])
    assert final["state"] == "COMPLETED", final
    assert final["artifacts"]["results"][0]["candidate"]["evidence_ids"]
    assert debate_contexts == ["ideator", "gap_analyst", "skeptic"]


def test_approval_resumes_once_and_duplicate_does_not_rerun(world):
    layer, store = world
    run = start(layer, customer="Students", caps=Caps(requests=0))
    for step in range(5):
        asyncio.run(layer.drive(run["id"]))
        current = store.get(run["id"])
        if current["state"] == "COMPLETED":
            break
        assert current["state"] == "WAITING_APPROVAL"
        body = {
            "expected_version": current["version"],
            "approval_id": current["approval"]["id"],
            "decision": "approved",
        }
        response = store.mutate(run["id"], "alice", f"approval-{step}", body, "approval")
        assert store.mutate(run["id"], "alice", f"approval-{step}", body, "approval") == response
    assert store.get(run["id"])["state"] == "COMPLETED"
    assert store.get(run["id"])["spent"]["requests"] == 6
    asyncio.run(layer.drive(run["id"]))
    assert store.get(run["id"])["spent"]["requests"] == 6


def test_only_dependent_agent_refreshes_on_capacity_edit(world):
    layer, store = world
    run = start(layer, customer="Students")
    asyncio.run(layer.drive(run["id"]))
    source = store.get(run["id"])
    with Session(store.engine) as db, db.begin():
        profile = db.get(AccountProfile, "alice")
        profile.version = 2
        profile.payload = {**profile.payload, "hours_per_week": 5, "version": 2}
    second = asyncio.run(
        layer.start(
            "alice",
            "refresh-key",
            WorkflowStart(
                profile_version=2,
                idea_id=source["idea"]["id"],
                idea_version=1,
                customer="Students",
                seed_run_id=run["id"],
            ),
        )
    )
    asyncio.run(layer.drive(second["id"]))
    result = store.get(second["id"])
    assert result["state"] == "COMPLETED", result
    assert result["spent"]["requests"] == 2  # Feasibility+learning agent and critic only.
    assert result["artifacts"]["results"][0]["decision"]["verdict"] == "NO-GO"


def test_challenge_is_cumulative_from_original_scores_not_adjusted_output(world):
    layer, store = world
    first = start(layer, customer="Students")
    asyncio.run(layer.drive(first["id"]))
    original = layer.provider.dispatch

    async def objection(operation, context, grant):
        result = await original(operation, context, grant)
        if operation == "critic":
            result["output"]["objections"] = [
                {
                    "id": "same-objection",
                    "dimension": "demand_pain",
                    "supported": True,
                    "evidence_ids": ["fixture-0#chunk-1"],
                    "reason": "Synthetic supported objection",
                }
            ]
        return result

    layer.provider.dispatch = objection
    source = store.get(first["id"])
    baseline = source["artifacts"]["results"][0]["decision"]["score"]
    for number in (2, 3):
        revised = asyncio.run(
            layer.start(
                "alice",
                f"challenge-{number}",
                WorkflowStart(
                    profile_version=1,
                    idea_id=source["idea"]["id"],
                    idea_version=number - 1,
                    customer="Students",
                ),
                "challenge",
                {"source_run_id": source["id"], "text": "Please reconsider demand"},
            )
        )
        asyncio.run(layer.drive(revised["id"]))
        source = store.get(revised["id"])
        assert source["state"] == "COMPLETED", source
        assert source["spent"]["requests"] == 1
        assert source["artifacts"]["results"][0]["decision"]["score"] == baseline - 1.5
    assert store.get(first["id"])["artifacts"]["results"][0]["decision"]["score"] == baseline
    with Session(store.engine) as db:
        assert db.get(IdeaRecord, source["idea"]["id"]).version == 3
        assert db.get(IdeaVersion, source["idea"]["id"] + ":1")


def test_whatif_rescores_before_atomic_new_version(world):
    layer, store = world
    first = start(layer, customer="Students")
    asyncio.run(layer.drive(first["id"]))
    source = store.get(first["id"])
    second = asyncio.run(
        layer.start(
            "alice",
            "whatif-key",
            WorkflowStart(
                profile_version=1, idea_id=source["idea"]["id"], idea_version=1, customer="Students"
            ),
            "whatif",
            {"source_run_id": source["id"], "text": "Only manual deadlines, exclude notifications"},
        )
    )
    with Session(store.engine) as db:
        assert db.get(IdeaRecord, source["idea"]["id"]).version == 1
    asyncio.run(layer.drive(second["id"]))
    result = store.get(second["id"])
    assert result["state"] == "COMPLETED", result
    assert result["spent"]["requests"] == 6
    assert result["artifacts"]["results"][0]["decision"]["version"] == 2
    with Session(store.engine) as db:
        assert db.get(IdeaRecord, source["idea"]["id"]).version == 2
    assert store.get(first["id"])["idea"]["version"] == 1


def test_invalid_scores_retry_once_then_abstain_without_invention(world):
    layer, store = world
    original = layer.provider.dispatch

    async def broken(operation, context, grant):
        result = await original(operation, context, grant)
        if operation == "demand":
            result["output"] = {"agent": "demand", "scores": []}
        return result

    layer.provider.dispatch = broken
    run = start(layer, customer="Students")
    asyncio.run(layer.drive(run["id"]))
    result = store.get(run["id"])
    assert result["state"] == "COMPLETED", result
    assert result["spent"]["requests"] == 7
    assert result["artifacts"]["results"][0]["decision"]["verdict"] == "INSUFFICIENT_EVIDENCE"


def test_expired_approval_cross_owner_and_invalid_cursor(world):
    layer, store = world
    run = start(layer, customer="Students", caps=Caps(requests=0))
    asyncio.run(layer.drive(run["id"]))
    current = store.get(run["id"])
    body = {
        "expected_version": current["version"],
        "approval_id": current["approval"]["id"],
        "decision": "approved",
    }
    with pytest.raises(HTTPException) as error:
        store.mutate(run["id"], "bob", "approval-key", body, "approval")
    assert error.value.status_code == 404
    with store.transaction(run["id"]) as (_, row):
        row.payload["approval"]["expires_at"] = 0
    with pytest.raises(HTTPException) as error:
        store.mutate(run["id"], "alice", "approval-key", body, "approval")
    assert error.value.status_code == 409
    with pytest.raises(HTTPException):
        store.events(run["id"], "alice", 9999)


def test_bounded_debate_drops_defeated_and_unknown_citations():
    example = example_request()
    payload = IdeationInput(
        query="tools",
        profile=example.profile,
        evidence=example.evidence,
        gaps=[{"id": "g", "problem": "Observed pain", "evidence_ids": ["fixture-0#chunk-1"]}],
        rounds=3,
    )
    calls = []

    async def call(role, context):
        calls.append((role, context["round"]))
        if role == "ideator":
            return {
                "items": [
                    {
                        "id": "p",
                        "title": "A tool",
                        "description": "A candidate that will be rejected",
                        "gap_id": "g",
                        "evidence_ids": ["fixture-0#chunk-1"],
                    },
                    {
                        "id": "bad",
                        "title": "Another tool",
                        "description": "Invented citation must be ignored",
                        "gap_id": "g",
                        "evidence_ids": ["unknown"],
                    },
                ]
            }
        return {
            "objections": [
                {"proposal_id": "p", "supported": True, "evidence_ids": ["fixture-0#chunk-1"]}
            ]
        }

    result = asyncio.run(debate(payload, call))
    assert result["items"] == [] and result["rejected"] == ["p"]
    assert len(calls) == 9 and result["rounds"] == 3
    with pytest.raises(ValueError):
        IdeationInput.model_validate({**payload.model_dump(), "rounds": 4})


def test_empty_discovery_makes_no_proposals(world):
    layer, store = world
    original = layer.provider.dispatch

    async def empty(operation, context, grant):
        result = await original(operation, context, grant)
        if operation == "gaps":
            result["output"] = {"items": []}
        return result

    layer.provider.dispatch = empty
    run = asyncio.run(
        layer.start(
            "alice",
            "empty-discovery",
            WorkflowStart(profile_version=1, query="unknown tools", customer="Students"),
            "discover",
        )
    )
    asyncio.run(layer.drive(run["id"]))
    result = store.get(run["id"])
    assert result["state"] == "COMPLETED"
    assert result["artifacts"]["results"] == []


def test_run_lease_prevents_duplicate_workers_and_cancel_blocks_claim(world):
    layer, store = world
    run = start(layer, customer="Students")
    assert store.lease(run["id"], "worker-a")
    assert not store.lease(run["id"], "worker-b")
    store.checkpoint(run["id"], "worker-a", "RETRIEVING")
    grant = store.reserve(run["id"], {"search": ALLOWANCE})["search"]
    current = store.get(run["id"])
    store.mutate(
        run["id"], "alice", "cancel-key", {"expected_version": current["version"]}, "cancel"
    )
    with pytest.raises(HTTPException):
        store.receipt(grant)


def test_api_sse_cursor_and_cross_owner_are_checked(world):
    layer, store = world
    from services.orchestrator.src.main import app, identity

    run = start(layer, customer="Students")
    asyncio.run(layer.drive(run["id"]))
    current = store.get(run["id"])
    app.dependency_overrides[identity] = lambda: SimpleNamespace(user_id="alice")
    try:
        with patch("services.orchestrator.src.main.coordinator", return_value=layer):
            client = TestClient(app)
            assert (
                client.get(
                    f"/runs/{run['id']}/events", headers={"last-event-id": "wrong:1"}
                ).status_code
                == 409
            )
            response = client.get(
                f"/runs/{run['id']}/events",
                headers={"last-event-id": f"{run['id']}:{current['last_sequence'] - 1}"},
            )
            assert response.status_code == 200
            assert response.text.count("event: progress") == 1
            assert f"id: {run['id']}:{current['last_sequence']}" in response.text
            app.dependency_overrides[identity] = lambda: SimpleNamespace(user_id="bob")
            assert client.get(f"/runs/{run['id']}").status_code == 404
    finally:
        app.dependency_overrides.clear()


def test_owned_migration_compiles_to_frozen_postgres_ddl_offline():
    module = importlib.import_module("services.profile.migrations.versions.0003_workflows")
    output = io.StringIO()
    context = MigrationContext.configure(
        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": output}
    )
    with Operations.context(context):
        module.upgrade()
    sql = output.getvalue()
    for table in WorkflowBase.metadata.tables.values():
        assert f"CREATE TABLE scd_app.{table.name}" in sql
        for column in table.columns:
            assert column.name in sql
    assert "uq_wf_owner_key" in sql and "uq_wf_operation" in sql
