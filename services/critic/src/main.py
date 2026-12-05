from __future__ import annotations

import os

from pydantic import Field

from contracts.models import Evidence, Nonempty, WireModel
from scd_shared.readiness import check_http
from scd_shared.runtime import make_app


class ClaimItem(WireModel):
    claim_id: Nonempty
    text: Nonempty
    evidence_ids: list[Nonempty] = Field(default_factory=list)


class CriticCheckRequest(WireModel):
    run_id: Nonempty
    claims: list[ClaimItem] = Field(min_length=1)
    evidence: list[Evidence] = Field(default_factory=list)


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"fixture_mode": True}
    return await check_http({"kb": os.getenv("KB_URL", "http://kb:8000")})


app = make_app("critic", ready)


@app.post("/check")
async def check_claims(payload: CriticCheckRequest) -> dict[str, object]:
    """Phase 1 development fixture stub; live claim/poison verification arrives in Phase 3."""
    return {
        "fixture": True,
        "status": "SYNTHETIC_FIXTURE",
        "run_id": payload.run_id,
        "checked_claims": len(payload.claims),
        "results": [],
    }
