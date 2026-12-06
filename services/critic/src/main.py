from __future__ import annotations

import os

from pydantic import Field

from contracts.models import Evidence, Nonempty, WireModel
from scd_shared.partner_protocol import WorkflowDispatch, execute_reserved
from scd_shared.readiness import check_http
from scd_shared.runtime import make_app
from services.critic.src.verifier import ClaimItem, ObjectionItem, verify_claim, verify_objections
from services.critic.src.workflow import critique_context


class CriticCheckRequest(WireModel):
    run_id: Nonempty
    claims: list[ClaimItem] = Field(default_factory=list)
    objections: list[ObjectionItem] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"fixture_mode": True}
    return await check_http({"kb": os.getenv("KB_URL", "http://kb:8000")})


app = make_app("critic", ready)


@app.post("/check")
async def check_claims(payload: CriticCheckRequest) -> dict[str, object]:
    ev_map = {ev.evidence_id: ev for ev in payload.evidence}
    results = [verify_claim(claim, ev_map) for claim in payload.claims]
    accepted_objections, obj_blocked = verify_objections(payload.objections, ev_map)
    blocked_injections = sum(1 for r in results if r["blocked_injection"]) + obj_blocked
    return {
        "fixture": False,
        "status": "OK",
        "run_id": payload.run_id,
        "checked_claims": len(results),
        "supported_count": sum(1 for r in results if r["supported"]),
        "rejected_count": sum(1 for r in results if not r["supported"]),
        "blocked_injections": blocked_injections,
        "results": results,
        "accepted_objections": accepted_objections,
    }


@app.post("/workflow/critic")
async def workflow_critic(payload: WorkflowDispatch) -> dict:
    async def execute():
        return critique_context(payload.context).model_dump(mode="json")

    return await execute_reserved(payload, "critic", execute)
