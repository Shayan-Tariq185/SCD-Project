from __future__ import annotations

import os
from typing import Literal

from pydantic import Field

from contracts.models import Nonempty, WireModel
from scd_shared.readiness import check_http
from scd_shared.runtime import make_app


class ScoutRequest(WireModel):
    sources: list[Literal["hackernews", "github", "stackexchange"]] = Field(min_length=1)
    query: Nonempty
    limit: int = Field(default=10, ge=1, le=100, strict=True)


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"fixture_mode": True}
    return await check_http({"tools": os.getenv("TOOLS_URL", "http://tools:8000")})


app = make_app("scouts", ready)


@app.post("/scout")
async def run_scout(payload: ScoutRequest) -> dict[str, object]:
    """Phase 1 development fixture stub; live M5 connector calls arrive in Phase 2."""
    return {
        "fixture": True,
        "status": "SYNTHETIC_FIXTURE",
        "sources": payload.sources,
        "query": payload.query,
        "collected": 0,
        "cards": [],
    }
