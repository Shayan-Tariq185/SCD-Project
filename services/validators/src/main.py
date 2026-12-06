from __future__ import annotations

import os

import httpx
from fastapi import HTTPException

from contracts.models import Evidence, Nonempty, Profile, Usage, WireModel
from contracts.workflows import Agent, usage
from scd_shared.partner_protocol import WorkflowDispatch, execute_reserved
from scd_shared.readiness import check_http
from scd_shared.runtime import make_app
from scd_shared.spending import add_usage, credential_body
from services.validators.src.agents import _run_one_agent, run_parallel_validation


class ValidateRequest(WireModel):
    run_id: Nonempty
    idea_title: Nonempty
    idea_description: Nonempty
    profile: Profile
    evidence: list[Evidence] = []


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"fixture_mode": True}
    return await check_http(
        {
            "kb": os.getenv("KB_URL", "http://kb:8000"),
            "scorer": os.getenv("SCORER_URL", "http://scorer:8000"),
        }
    )


app = make_app("validators", ready)


@app.post("/validate")
async def validate_idea(payload: ValidateRequest) -> dict[str, object]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true" and not payload.evidence:
        return {
            "fixture": True,
            "status": "SYNTHETIC_FIXTURE",
            "run_id": payload.run_id,
            "agent_replies": [],
        }

    result = await run_parallel_validation(
        run_id=payload.run_id,
        idea_title=payload.idea_title,
        idea_description=payload.idea_description,
        profile=payload.profile,
        evidence=payload.evidence,
    )
    return {"fixture": False, "status": "OK", **result}


@app.post("/workflow/{agent}")
async def workflow_agent(agent: Agent, payload: WorkflowDispatch) -> dict:
    context = payload.context
    actual = usage(steps=1)

    async def score(dimension, idea_text, evidence, run_id):
        nonlocal actual
        async with httpx.AsyncClient(timeout=90, trust_env=False, follow_redirects=False) as client:
            response = await client.post(
                os.getenv("SCORER_URL", "http://scorer:8000") + "/score",
                headers={"x-request-id": run_id},
                json={"dimension": dimension, "idea_text": idea_text,
                      "evidence": [item.model_dump(mode="json") for item in evidence],
                      "rubric_version": context["versions"]["rubric"],
                      "prompt_version": context["versions"]["prompt"],
                      "reservation": credential_body(payload.reservation)},
            )
            response.raise_for_status()
            result = response.json()
        if result.get("fixture") is not False:
            raise HTTPException(503, "Live validators cannot consume fixture scores")
        actual = add_usage(actual, Usage.model_validate(result["usage"]))
        return result

    async def execute():
        idea = context["idea"]
        result = await _run_one_agent(
            agent, run_id=context["run_id"],
            idea_text=f"{idea['title']}\n{idea['description']}",
            profile=Profile.model_validate(context["profile"]),
            evidence=[Evidence.model_validate(item) for item in context["evidence"]],
            scorer_fn=score, timeout_sec=90,
        )
        return dict(result["reply"])

    return await execute_reserved(payload, agent, execute, actual_usage=lambda: actual)
