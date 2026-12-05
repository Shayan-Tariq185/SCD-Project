from __future__ import annotations

import os
from pathlib import Path

from fastapi import HTTPException

from contracts.models import Nonempty, Trace, WireModel
from scd_shared.runtime import make_app


class ReplayRequest(WireModel):
    run_id: Nonempty


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"fixture_mode": True}
    trace_dir = Path(os.getenv("TRACE_DIR", "/traces"))
    return {"trace_dir_writable": trace_dir.is_dir() and os.access(trace_dir, os.W_OK)}


app = make_app("agentops", ready)


@app.post("/trace")
async def record_trace(payload: Trace) -> dict[str, object]:
    """Phase 1 development fixture stub; persistent JSONL trace storage arrives in Phase 5."""
    return {
        "fixture": True,
        "status": "SYNTHETIC_FIXTURE",
        "run_id": payload.run_id,
        "step_id": payload.step_id,
    }


@app.get("/runs/{run_id}/trace")
async def get_run_trace(run_id: str) -> dict[str, object]:
    if not run_id.strip():
        raise HTTPException(422, "run_id must not be empty")
    return {
        "fixture": True,
        "status": "SYNTHETIC_FIXTURE",
        "run_id": run_id,
        "steps": [],
    }


@app.post("/replay")
async def replay_run(payload: ReplayRequest) -> dict[str, object]:
    return {
        "fixture": True,
        "mode": "replay",
        "run_id": payload.run_id,
        "steps": [],
    }


@app.get("/metrics")
async def get_metrics() -> dict[str, object]:
    return {
        "fixture": True,
        "status": "SYNTHETIC_FIXTURE",
        "cost_per_verdict_usd": 0.0,
        "cache_hit_rate": 0.0,
        "fallback_count": 0,
        "blocked_injections": 0,
    }


@app.get("/drift")
async def get_drift() -> dict[str, object]:
    return {
        "fixture": True,
        "status": "NO_BASELINE_YET",
        "freshness_days": None,
        "niche_coverage": {},
        "verdict_distribution": {},
    }
