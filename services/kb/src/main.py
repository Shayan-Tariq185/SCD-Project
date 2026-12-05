from __future__ import annotations

import os

from fastapi import HTTPException
from pydantic import Field

from contracts.models import Nonempty, WireModel
from scd_shared.runtime import make_app


class SearchRequest(WireModel):
    query: Nonempty
    top_k: int = Field(default=5, ge=1, le=50, strict=True)
    snapshot: Nonempty | None = None
    sources: list[Nonempty] = Field(default_factory=list)


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"fixture_mode": True}
    # Do not report ready until KB_DATABASE_URL and indexed snapshot are configured.
    return {
        "kb_db_configured": bool(os.getenv("KB_DATABASE_URL")),
        "kb_snapshot_ready": bool(os.getenv("KB_SNAPSHOT_VERSION")),
    }


app = make_app("kb", ready)


@app.post("/search")
async def search_kb(payload: SearchRequest) -> dict[str, object]:
    """Phase 1 development fixture stub; live Postgres pgvector+FTS arrives in Phase 2."""
    return {
        "fixture": True,
        "status": "SYNTHETIC_FIXTURE",
        "snapshot": payload.snapshot or "fixture-snapshot-v0",
        "evidence": [],
    }


@app.get("/cards/{card_id}")
async def get_card(card_id: str) -> dict[str, object]:
    if not card_id.strip():
        raise HTTPException(422, "card_id must not be empty")
    raise HTTPException(404, f"Card {card_id} not indexed in Phase 1 fixture mode")
