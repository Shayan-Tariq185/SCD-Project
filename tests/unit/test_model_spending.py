"""Budget/provenance failure checks with no provider, model load or external network."""

import asyncio
import json

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from contracts.workflows import ReservationCredential, usage
from scd_shared import spending
from scd_shared.spending import SpendingError
from services.scorer.src.inference import parse_and_validate_score
from services.scorer.src.main import app as scorer_app
from services.tools.src import hosted
from services.tools.src.main import app as tools_app
from services.verdict.src.examples import example_request


def credential():
    return ReservationCredential(
        run_id="offline-run", owner_id="alice", operation_id="candidate0:demand",
        reservation_id="offline-reservation", token="offline-private-capability",
    )


def test_live_model_routes_require_a_reservation(monkeypatch):
    monkeypatch.delenv("FIXTURE_MODE", raising=False)
    hosted_response = TestClient(tools_app).post("/llm", json={"task": "score_fallback", "prompt": "x"})
    assert hosted_response.status_code == 403
    scorer_response = TestClient(scorer_app).post("/score", json={
        "dimension": "demand_pain", "idea_text": "An offline request",
        "evidence": [item.model_dump(mode="json") for item in example_request().evidence],
    })
    assert scorer_response.status_code == 403


@pytest.mark.parametrize("guard", ["free_quota", "different_model", "invalid_model_identifier"])
def test_hosted_configuration_denies_before_authorization_or_provider(monkeypatch, guard):
    monkeypatch.setenv("HOSTED_FREE_TIER_CONFIRMED", "true")
    monkeypatch.setenv("HOSTED_API_KEY", "offline-fake-not-a-credential")
    monkeypatch.setenv("HOSTED_MODEL_ID", "approved-free-model")

    async def forbidden(*args, **kwargs):
        pytest.fail("A rejected model configuration must not contact anything")

    monkeypatch.setattr(spending, "receipt", forbidden)
    monkeypatch.setattr(hosted, "provider_post", forbidden)
    selected = None
    if guard == "free_quota":
        monkeypatch.delenv("HOSTED_FREE_TIER_CONFIRMED")
    elif guard == "different_model":
        selected = "unapproved-model"
    else:
        monkeypatch.setenv("HOSTED_MODEL_ID", "other-host/model?key=value")
    with pytest.raises(HTTPException):
        asyncio.run(hosted.generate_budgeted("x", selected, 50, credential()))


@pytest.mark.parametrize("failure", ["none", "missing_usage", "timeout", "authorization"])
def test_hosted_count_and_generation_each_require_separate_receipts(monkeypatch, failure):
    monkeypatch.setenv("HOSTED_FREE_TIER_CONFIRMED", "true")
    monkeypatch.setenv("HOSTED_API_KEY", "offline-fake-not-a-credential")
    monkeypatch.setenv("HOSTED_MODEL_ID", "approved-free-model")
    events = []
    allowances = []
    observed = []

    async def receipt(action, body):
        events.append(action)
        if action == "authorize-call":
            allowances.append(body["allowance"])
            return {"authorized": failure != "authorization"}
        observed.append(body["actual"])
        return {"state": "SETTLED"}

    async def provider(model, method, contents, key):
        events.append(method)
        assert model == "approved-free-model"
        if method == "countTokens":
            return {"totalTokens": 100}
        assert contents["generationConfig"]["maxOutputTokens"] == 50
        if failure == "timeout":
            raise TimeoutError("Synthetic unknown outcome")
        if failure == "missing_usage":
            return {"candidates": []}
        return {"candidates": [], "usageMetadata": {"totalTokenCount": 130}}

    monkeypatch.setattr(spending, "receipt", receipt)
    monkeypatch.setattr(hosted, "provider_post", provider)
    if failure == "none":
        result = asyncio.run(hosted.generate_budgeted("x", None, 50, credential()))
        assert result["usage"] == usage(requests=2, tokens=130).model_dump()
        assert events == ["authorize-call", "countTokens", "settle-call",
                          "authorize-call", "generateContent", "settle-call"]
        assert allowances == [usage(requests=1).model_dump(), usage(requests=1, tokens=150).model_dump()]
        assert observed == [usage(requests=1).model_dump(), usage(requests=1, tokens=130).model_dump()]
    else:
        with pytest.raises(SpendingError):
            asyncio.run(hosted.generate_budgeted("x", None, 50, credential()))
        if failure == "authorization":
            assert events == ["authorize-call"]
        else:
            assert events[-1] == "generateContent"  # No invented zero-token settlement.
            assert observed == [usage(requests=1).model_dump()]


@pytest.mark.parametrize("field", ["model", "rubric_version", "prompt_version"])
def test_scorer_output_cannot_spoof_execution_provenance(field):
    payload = {"score": 4, "confidence": .8, "reason": "Synthetic provenance check",
               "evidence_ids": ["e1"], field: "forged"}
    with pytest.raises(ValueError, match="provenance"):
        parse_and_validate_score(
            json.dumps(payload), dimension="demand_pain", valid_evidence_ids={"e1"},
            rubric_version="v1", prompt_version="v1", model_id="actual-model",
        )
