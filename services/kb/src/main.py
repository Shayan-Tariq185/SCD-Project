from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Literal

from fastapi import HTTPException
from pydantic import Field

from contracts.models import Nonempty, WireModel
from scd_shared.partner_protocol import WorkflowDispatch, execute_reserved
from scd_shared.runtime import make_app
from services.kb.src.retrieval import HybridIndex


class SearchRequest(WireModel):
    query: Nonempty
    top_k: int = Field(default=5, ge=1, le=50, strict=True)
    snapshot: Nonempty | None = None
    mode: Literal["keyword", "dense", "hybrid"] = "hybrid"
    sources: list[Nonempty] = Field(default_factory=list)
    niche: Nonempty | None = None
    date_from: datetime | None = None


def _load_index() -> HybridIndex | None:
    snap_path = os.getenv("KB_SNAPSHOT_PATH", "")
    if snap_path and Path(snap_path).is_file():
        return HybridIndex.from_file(Path(snap_path))
    return None


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"fixture_mode": True}
    snap_path = os.getenv("KB_SNAPSHOT_PATH", "")
    has_snapshot = bool(snap_path and Path(snap_path).is_file())
    has_db = bool(os.getenv("KB_DATABASE_URL") and os.getenv("KB_SNAPSHOT_VERSION"))
    return {"kb_index_ready": has_snapshot or has_db}


app = make_app("kb", ready)


@app.post("/workflow/search")
async def workflow_search(payload: WorkflowDispatch) -> dict:
    async def execute():
        context = payload.context
        idea = context.get("idea", {})
        query = context.get("query") or (idea.get("title", "") + " " + idea.get("description", ""))
        result = await search_kb(SearchRequest(query=query.strip(), top_k=10))
        if result.get("fixture"):
            raise HTTPException(503, "Live workflow requires a real KB snapshot")
        return {"snapshot": result["snapshot"], "evidence": result["evidence"]}

    return await execute_reserved(payload, "search", execute)


@app.post("/search")
async def search_kb(payload: SearchRequest) -> dict[str, object]:
    index = _load_index()
    if index is None:
        if os.getenv("FIXTURE_MODE", "false").lower() == "true":
            return {
                "fixture": True,
                "status": "SYNTHETIC_FIXTURE",
                "snapshot": payload.snapshot or "fixture-snapshot-v0",
                "evidence": [],
            }
        raise HTTPException(503, "KB index snapshot not loaded")

    results = index.search(
        payload.query,
        top_k=payload.top_k,
        mode=payload.mode,
        sources=payload.sources or None,
        niche=payload.niche,
        date_from=payload.date_from,
    )
    return {
        "fixture": False,
        "snapshot": index.snapshot_version,
        "evidence": [ev.model_dump(mode="json") for ev in results],
    }


@app.get("/cards/{card_id}")
async def get_card(card_id: str) -> dict[str, object]:
    if not card_id.strip():
        raise HTTPException(422, "card_id must not be empty")
    index = _load_index()
    if index is None or card_id not in index.cards:
        raise HTTPException(404, f"Card {card_id} not found in KB index")
    return index.cards[card_id].model_dump(mode="json")
