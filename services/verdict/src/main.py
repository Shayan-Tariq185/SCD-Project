import os

from fastapi import Depends, HTTPException, Request

from contracts.models import ThinRequest, ThinResult, WhatIfSuggestion
from contracts.verdict import EngineVerdict, VerdictRequest, VerdictSettings, WhatIfResult
from scd_shared.runtime import make_app

from .configuration import load_settings
from .thin import transport_fixture
from .whatif import search


async def ready():
    try:
        load_settings()
        return {"verdict_rules_valid": True}
    except Exception:
        return {"verdict_rules_valid": False}


app = make_app("verdict", ready)


def settings() -> VerdictSettings:
    try:
        return load_settings()
    except Exception:
        raise HTTPException(503, "Verdict rules are unavailable or invalid") from None


def assessment(payload: VerdictRequest, rules: VerdictSettings) -> WhatIfResult:
    config = rules.configs[payload.profile.goal]
    if payload.versions.config != config.version or payload.versions.engine != rules.engine_version:
        raise HTTPException(409, "Verdict configuration version changed; reload current versions")
    try:
        return search(payload, config, rules.whatif)
    except ValueError:
        raise HTTPException(422, "Verdict input/configuration is inconsistent") from None


@app.get("/config", response_model=VerdictSettings)
def configuration(rules: VerdictSettings = Depends(settings)):
    return rules


@app.post("/verdict", response_model=EngineVerdict)
def decide(payload: VerdictRequest, rules: VerdictSettings = Depends(settings)):
    result = assessment(payload, rules)
    baseline = result.baseline
    if result.status == "FOUND" and result.projected:
        baseline.what_would_make_go = [
            WhatIfSuggestion(
                change="; ".join(f"{c.field}: {c.before:g} -> {c.after:g}" for c in result.changes),
                kind="provisional_score"
                if any(c.kind == "provisional_score" for c in result.changes)
                else result.changes[0].kind,
                cost=sum(c.normalized_cost for c in result.changes),
                new_score=result.projected.score,
                new_verdict=result.projected.verdict,
                requires_rescoring=True,
            )
        ]
    elif result.status in ("BLOCKED", "NO_SOLUTION"):
        baseline.what_would_make_go = [
            WhatIfSuggestion(
                change=result.reason,
                kind="evidence",
                cost=0,
                new_score=None,
                new_verdict=baseline.verdict,
                requires_rescoring=True,
            )
        ]
    return baseline


@app.post("/whatif", response_model=WhatIfResult)
def whatif(payload: VerdictRequest, rules: VerdictSettings = Depends(settings)):
    return assessment(payload, rules)


@app.post("/dev/verdict", response_model=ThinResult)
async def verdict(payload: ThinRequest, request: Request):
    if os.getenv("SCAFFOLD_MODE", "false").lower() != "true":
        raise HTTPException(404, "Development route disabled")
    return transport_fixture(payload, request.state.request_id)
