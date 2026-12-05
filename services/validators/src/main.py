from __future__ import annotations

import os

from contracts.models import Evidence, Nonempty, Profile, WireModel
from scd_shared.readiness import check_http
from scd_shared.runtime import make_app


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
    """Phase 1 development fixture stub; 4 concurrent M9 agents arrive in Phase 5."""
    return {
        "fixture": True,
        "status": "SYNTHETIC_FIXTURE",
        "run_id": payload.run_id,
        "agent_replies": [],
    }
