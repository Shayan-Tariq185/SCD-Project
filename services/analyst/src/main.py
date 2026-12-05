from __future__ import annotations

import os

from pydantic import Field

from contracts.models import Nonempty, WireModel
from scd_shared.readiness import check_http
from scd_shared.runtime import make_app


class AnalyzeRequest(WireModel):
    query: Nonempty
    snapshot: Nonempty | None = None
    top_k: int = Field(default=5, ge=1, le=20, strict=True)


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"fixture_mode": True}
    return await check_http({"kb": os.getenv("KB_URL", "http://kb:8000")})


app = make_app("analyst", ready)


@app.post("/analyze")
async def analyze_niches(payload: AnalyzeRequest) -> dict[str, object]:
    """Phase 1 development fixture stub; live niche/trend math arrives in Phase 3."""
    return {
        "fixture": True,
        "status": "SYNTHETIC_FIXTURE",
        "query": payload.query,
        "snapshot": payload.snapshot or "fixture-snapshot-v0",
        "niches": [],
        "gaps": [],
    }


@app.get("/niches")
async def list_niches() -> dict[str, object]:
    return {"fixture": True, "status": "SYNTHETIC_FIXTURE", "niches": []}


@app.get("/niches/{niche_id}/trends")
async def niche_trends(niche_id: str) -> dict[str, object]:
    return {
        "fixture": True,
        "status": "SYNTHETIC_FIXTURE",
        "niche_id": niche_id,
        "monthly_series": [],
        "label": "INSUFFICIENT_HISTORY",
    }
