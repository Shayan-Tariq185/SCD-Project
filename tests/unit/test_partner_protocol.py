"""Real bridge contract checks with fake receipts: no network, model or database."""

import asyncio

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from contracts.workflows import usage
from scd_shared import partner_protocol as bridge


def dispatch(**changes):
    body = {
        "context": {"run_id": "run1", "profile": {"user_id": "owner1"}},
        "reservation": {
            "run_id": "run1",
            "owner_id": "owner1",
            "operation_id": "search",
            "reservation_id": "reservation1",
            "token": "private-test-value",
        },
    }
    return bridge.WorkflowDispatch.model_validate({**body, **changes})


def test_claim_precedes_operation_and_settlement(monkeypatch):
    calls = []

    async def receipt(action, body):
        calls.append(action)
        assert body["token"] == "private-test-value"
        if action == "claim":
            return {"authorized": True, "allowance": usage(steps=1).model_dump()}
        assert body["actual"] == usage(steps=1).model_dump()
        return {"state": "SETTLED"}

    async def operation():
        calls.append("execute")
        return {"snapshot": "real-snapshot"}

    monkeypatch.setattr(bridge, "receipt", receipt)
    result = asyncio.run(bridge.execute_reserved(dispatch(), "search", operation))
    assert calls == ["claim", "execute", "settle"]
    assert result["output"]["snapshot"] == "real-snapshot"
    assert "private-test-value" not in str(result)


def test_scope_mismatch_or_duplicate_claim_cannot_execute(monkeypatch):
    calls = []

    async def receipt(action, body):
        calls.append(action)
        return {"authorized": False, "state": "CLAIMED"}

    async def operation():
        pytest.fail("Unauthorized operation executed")

    monkeypatch.setattr(bridge, "receipt", receipt)
    with pytest.raises(HTTPException) as error:
        asyncio.run(
            bridge.execute_reserved(
                dispatch(settlement_base="https://evil.test"), "search", operation
            )
        )
    assert error.value.status_code == 403 and not calls
    with pytest.raises(HTTPException) as error:
        asyncio.run(bridge.execute_reserved(dispatch(), "search", operation))
    assert error.value.status_code == 409 and calls == ["claim"]


def test_uncertain_operation_does_not_fabricate_a_zero_receipt(monkeypatch):
    calls = []

    async def receipt(action, body):
        calls.append(action)
        return {"authorized": True, "allowance": usage(steps=1).model_dump()}

    async def operation():
        raise RuntimeError("Index failed after claim")

    monkeypatch.setattr(bridge, "receipt", receipt)
    with pytest.raises(RuntimeError):
        asyncio.run(bridge.execute_reserved(dispatch(), "search", operation))
    assert calls == ["claim"]


def test_orchestrator_search_contract_through_partner_http_route(monkeypatch):
    from services.kb.src import main as kb

    actions = []

    async def receipt(action, body):
        actions.append(action)
        if action == "claim":
            return {"authorized": True, "allowance": usage(steps=1).model_dump()}
        return {"state": "SETTLED"}

    async def search(payload):
        assert payload.query == "deadline planner"
        return {"fixture": False, "snapshot": "snapshot-a", "evidence": []}

    monkeypatch.setattr(bridge, "receipt", receipt)
    monkeypatch.setattr(kb, "search_kb", search)
    payload = dispatch().model_dump(mode="json")
    payload["reservation"]["token"] = "private-test-value"
    payload["context"]["query"] = "deadline planner"
    response = TestClient(kb.app).post("/workflow/search", json=payload)
    assert response.status_code == 200
    assert response.json()["output"] == {"snapshot": "snapshot-a", "evidence": []}
    assert actions == ["claim", "settle"]


def test_gap_http_bridge_cannot_introduce_unretrieved_citations(monkeypatch):
    from services.analyst.src import main as analyst

    async def receipt(action, body):
        if action == "claim":
            return {"authorized": True, "allowance": usage(steps=1).model_dump()}
        return {"state": "SETTLED"}

    async def analyze(payload):
        return {
            "fixture": False,
            "snapshot": "snapshot-a",
            "gaps": [
                {"id": "gap1", "problem": "A real gap", "evidence_ids": ["known", "unknown"]},
                {"id": "gap2", "problem": "Unsupported gap", "evidence_ids": ["unknown"]},
            ],
        }

    monkeypatch.setattr(bridge, "receipt", receipt)
    monkeypatch.setattr(analyst, "analyze_niches", analyze)
    payload = dispatch().model_dump(mode="json")
    payload["reservation"].update(token="private-test-value", operation_id="gaps")
    payload["context"].update(
        query="deadline planner", snapshot="snapshot-a", evidence=[{"evidence_id": "known"}]
    )
    response = TestClient(analyst.app).post("/workflow/gaps", json=payload)
    assert response.status_code == 200
    assert response.json()["output"]["items"] == [
        {"id": "gap1", "problem": "A real gap", "evidence_ids": ["known"]}
    ]


def test_effort_is_not_fabricated_from_available_capacity():
    from services.validators.src.agents import effort_from_scores
    from services.verdict.src.examples import example_request

    score = next(s for s in example_request().scores if s.dimension == "feasibility")
    for value in (None, True, -1.0, float("nan"), float("inf"), "20"):
        changed = score.model_copy(update={"features": {"estimated_effort_hours": value}})
        assert effort_from_scores([changed]) is None
    changed = score.model_copy(update={"features": {"estimated_effort_hours": 125.0}})
    assert effort_from_scores([changed]) == 125.0


def test_outbox_http_ack_is_idempotent_and_rejects_conflicting_retry(tmp_path, monkeypatch):
    from services.agentops.src.main import app

    monkeypatch.setenv("TRACE_DIR", str(tmp_path))
    client = TestClient(app)
    body = {
        "trace_id": "run1:op:receipt1",
        "event": {
            "run_id": "run1",
            "operation_id": "search",
            "mode": "live",
            "actual": usage(steps=1).model_dump(),
            "retry": False,
            "profile_version": 1,
            "idea_version": 1,
            "versions": {"model": "model1", "token": "never-write-this-secret"},
            "model_ids": [],
        },
    }
    first = client.post("/workflow/traces", json=body)
    assert first.status_code == 200 and first.json()["trace_id"] == body["trace_id"]
    assert first.json()["duplicate"] is False
    assert client.post("/workflow/traces", json=body).json()["duplicate"] is True
    files = list((tmp_path / "workflow-events").glob("*.json"))
    assert len(files) == 1 and "never-write-this-secret" not in files[0].read_text()
    body["event"]["operation_id"] = "other"
    assert client.post("/workflow/traces", json=body).status_code == 409
