from __future__ import annotations

import os
from pathlib import Path

from fastapi import HTTPException
from pydantic import Field

from contracts.models import Nonempty, WireModel
from scd_shared.partner_protocol import WorkflowDispatch, execute_reserved
from scd_shared.readiness import check_http
from scd_shared.runtime import make_app
from services.analyst.src.trends import compute_niche_stats, extract_gaps
from services.kb.src.retrieval import HybridIndex


class AnalyzeRequest(WireModel):
    query: Nonempty
    snapshot: Nonempty | None = None
    top_k: int = Field(default=5, ge=1, le=20, strict=True)


def _load_index() -> HybridIndex | None:
    snap_path = os.getenv("KB_SNAPSHOT_PATH", "")
    if snap_path and Path(snap_path).is_file():
        return HybridIndex.from_file(Path(snap_path))
    return None


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"fixture_mode": True}
    if _load_index() is not None:
        return {"snapshot_loaded": True}
    return await check_http({"kb": os.getenv("KB_URL", "http://kb:8000")})


app = make_app("analyst", ready)


@app.post("/workflow/gaps")
async def workflow_gaps(payload: WorkflowDispatch) -> dict:
    async def execute():
        context = payload.context
        result = await analyze_niches(AnalyzeRequest(query=context["query"], top_k=5))
        if result.get("fixture") or result.get("snapshot") != context.get("snapshot"):
            raise HTTPException(503, "Gap analysis needs the same real evidence snapshot")
        allowed = {item["evidence_id"] for item in context.get("evidence", [])}
        items = []
        gaps = result["gaps"]
        if not isinstance(gaps, list):
            raise HTTPException(503, "Gap analysis returned an invalid list")
        for gap in gaps:
            refs = [ref for ref in gap["evidence_ids"] if ref in allowed]
            if refs:
                items.append({**gap, "evidence_ids": refs})
        return {"items": items}

    return await execute_reserved(payload, "gaps", execute)


@app.post("/analyze")
async def analyze_niches(payload: AnalyzeRequest) -> dict[str, object]:
    index = _load_index()
    if index is None:
        if os.getenv("FIXTURE_MODE", "false").lower() == "true":
            return {
                "fixture": True,
                "status": "SYNTHETIC_FIXTURE",
                "query": payload.query,
                "snapshot": payload.snapshot or "fixture-snapshot-v0",
                "niches": [],
                "gaps": [],
            }
        raise HTTPException(503, "KB snapshot not available for analyst")

    stats = compute_niche_stats(list(index.cards.values()))
    gaps = extract_gaps(index, payload.query, top_k=payload.top_k)
    return {
        "fixture": False,
        "status": "OK",
        "query": payload.query,
        "snapshot": index.snapshot_version,
        "niches": list(stats.values()),
        "gaps": [g.model_dump(mode="json") for g in gaps],
    }


@app.get("/niches")
async def list_niches() -> dict[str, object]:
    index = _load_index()
    if index is None:
        return {"fixture": True, "status": "SYNTHETIC_FIXTURE", "niches": []}
    stats = compute_niche_stats(list(index.cards.values()))
    return {"fixture": False, "status": "OK", "niches": list(stats.values())}


@app.get("/niches/{niche_id}/trends")
async def niche_trends(niche_id: str) -> dict[str, object]:
    index = _load_index()
    if index is None:
        return {
            "fixture": True,
            "status": "SYNTHETIC_FIXTURE",
            "niche_id": niche_id,
            "monthly_series": [],
            "label": "INSUFFICIENT_HISTORY",
        }
    stats = compute_niche_stats(list(index.cards.values()))
    if niche_id.lower() not in stats:
        raise HTTPException(404, f"Niche '{niche_id}' not found")
    return {"fixture": False, "status": "OK", **stats[niche_id.lower()]}
