"""Budget/citation route mechanics with synthetic hosted output; no external calls."""

import asyncio
import copy
import json

import httpx
import pytest
from fastapi.testclient import TestClient

from contracts.workflows import IdeationInput, usage
from scd_shared import partner_protocol
from services.critic.src.main import app as critic_app
from services.ideation.src.debate import debate
from services.ideation.src.main import app
from services.verdict.src.examples import example_request


def body(role="ideator"):
    example = example_request()
    profile = example.profile.model_copy(update={"user_id": "alice"})
    evidence = example.evidence[0].model_copy(update={"quote": "Students need manual deadline tracking."})
    proposal = {"id": "p1", "title": "Manual planner", "description": "Manually enter and complete coursework deadlines.",
                "gap_id": "gap1", "evidence_ids": [evidence.evidence_id]}
    source = IdeationInput.model_validate({
        "query": "deadline tools", "profile": profile.model_dump(mode="json"),
        "evidence": [evidence.model_dump(mode="json")],
        "gaps": [{"id": "gap1", "problem": "Students need simple deadline tracking", "evidence_ids": [evidence.evidence_id]}],
    })
    return {"context": {"run_id": "run1", "profile": profile.model_dump(mode="json"),
                        "input": source.model_dump(mode="json"), "round": 1,
                        "versions": {"hosted_model": "offline-hosted-model"},
                        "candidates": [] if role == "ideator" else [proposal]},
            "reservation": {"run_id": "run1", "owner_id": "alice", "operation_id": f"debate:1:{role}",
                            "reservation_id": "r1", "token": "offline-private-value"}}, proposal


@pytest.mark.parametrize("case", ["valid", "invalid_json", "unknown_citation", "unknown_gap", "changed_model"])
def test_ideator_cites_known_gap_and_settles_even_invalid_content(monkeypatch, case):
    payload, proposal = body()
    if case == "unknown_citation":
        proposal["evidence_ids"] = ["invented-id"]
    if case == "unknown_gap":
        proposal["gap_id"] = "invented-gap"
    generated = "not JSON" if case == "invalid_json" else json.dumps({"items": [proposal]})
    events = []
    monkeypatch.setenv("WORKFLOW_MODE", "live")

    async def receipt(action, request):
        events.append(action)
        if action == "claim":
            return {"authorized": True, "allowance": usage(requests=2, tokens=8192, steps=1).model_dump()}
        assert request["actual"] == usage(requests=2, tokens=90, steps=1).model_dump()
        return {"state": "SETTLED"}

    async def transport(request):
        assert request.url.host == "tools" and request.url.path == "/llm"
        events.append("hosted")
        data = json.loads(request.content)
        assert data["task"] == "ideator" and data["reservation"]["run_id"] == "run1"
        assert data["reservation"]["token"] == "offline-private-value"
        assert "output_schema" in json.loads(data["prompt"])
        return httpx.Response(200, json={
            "fixture": False, "model_id": "changed" if case == "changed_model" else "offline-hosted-model",
            "usage": usage(requests=2, tokens=90).model_dump(),
            "output": {"candidates": [{"content": {"parts": [{"text": generated}]}}]},
        })

    monkeypatch.setattr(partner_protocol, "receipt", receipt)
    original_client = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: original_client(
        **kwargs, transport=httpx.MockTransport(transport)
    ))
    response = TestClient(app).post("/workflow/ideator", json=payload)
    assert response.status_code == 200 and events == ["claim", "hosted", "settle"]
    result = response.json()
    assert result["actual"] == usage(requests=2, tokens=90, steps=1).model_dump()
    if case == "valid":
        assert result["output"]["items"] == [proposal]
    else:
        assert result["output"]["invalid_output"] is True
    assert "offline-private-value" not in response.text


@pytest.mark.parametrize("supported", [True, False])
def test_skeptic_model_flag_needs_critic_screen(monkeypatch, supported):
    payload, proposal = body("skeptic")
    reference = proposal["evidence_ids"][0]
    text = "Students need manual deadline tracking" if supported else "Imaginary unicorn profit statistics"
    generated = {"objections": [{"proposal_id": proposal["id"], "supported": True,
                                  "evidence_ids": [reference], "reason": text}]}
    monkeypatch.setenv("WORKFLOW_MODE", "live")

    async def receipt(action, request):
        return ({"authorized": True, "allowance": usage(requests=2, tokens=8192, steps=1).model_dump()}
                if action == "claim" else {"state": "SETTLED"})

    async def transport(request):
        data = json.loads(request.content)
        if request.url.host == "tools":
            return httpx.Response(200, json={
                "fixture": False, "model_id": "offline-hosted-model",
                "usage": usage(requests=2, tokens=90).model_dump(),
                "output": {"candidates": [{"content": {"parts": [{"text": json.dumps(generated)}]}}]},
            })
        assert request.url.host == "critic" and request.url.path == "/check"
        response = TestClient(critic_app).post("/check", json=data)
        return httpx.Response(response.status_code, json=response.json())

    monkeypatch.setattr(partner_protocol, "receipt", receipt)
    original_client = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: original_client(
        **kwargs, transport=httpx.MockTransport(transport)
    ))
    response = TestClient(app).post("/workflow/skeptic", json=payload)
    assert response.status_code == 200
    assert response.json()["output"]["objections"][0]["supported"] is supported


def test_debate_scope_and_duplicate_claim_cannot_dispatch(monkeypatch):
    payload, _ = body()
    monkeypatch.setenv("WORKFLOW_MODE", "live")
    events = []

    async def receipt(action, request):
        events.append(action)
        return {"authorized": False, "state": "CLAIMED"}

    monkeypatch.setattr(partner_protocol, "receipt", receipt)
    wrong = copy.deepcopy(payload)
    wrong["context"]["input"]["profile"]["user_id"] = "bob"
    assert TestClient(app).post("/workflow/ideator", json=wrong).status_code == 403
    assert events == []
    assert TestClient(app).post("/workflow/ideator", json=payload).status_code == 409
    assert events == ["claim"]


def test_invalid_debate_output_fails_without_retry_or_invented_proposals():
    payload, _ = body()
    calls = []

    async def invalid(role, context):
        calls.append(role)
        return {"invalid_output": True}

    with pytest.raises(ValueError, match="invalid"):
        asyncio.run(debate(IdeationInput.model_validate(payload["context"]["input"]), invalid))
    assert calls == ["ideator"]
