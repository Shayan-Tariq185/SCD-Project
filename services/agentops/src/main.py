from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from fastapi import HTTPException

from contracts.models import Nonempty, Trace, Usage, WireModel
from contracts.workflows import Mode
from scd_shared.runtime import make_app
from services.agentops.src.store import (
    aggregate_metrics,
    append_trace,
    compute_drift_report,
    get_trace_dir,
    load_run_traces,
    record_workflow_event,
    replay_run_traces,
    safe_run_id,
)


class ReplayRequest(WireModel):
    run_id: Nonempty


class DriftRequest(WireModel):
    current: dict[str, Any]
    baseline: dict[str, Any] | None = None


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"fixture_mode": True}
    trace_dir = get_trace_dir()
    return {"trace_dir_writable": trace_dir.is_dir() and os.access(trace_dir, os.W_OK)}


app = make_app("agentops", ready)


class WorkflowTraceEvent(WireModel):
    run_id: Nonempty
    operation_id: Nonempty
    mode: Mode
    actual: Usage
    retry: bool
    profile_version: int
    idea_version: int
    versions: dict[str, Any]
    model_ids: list[str]


class WorkflowTraceEnvelope(WireModel):
    trace_id: Nonempty
    event: WorkflowTraceEvent


@app.post("/workflow/traces")
async def workflow_trace(payload: WorkflowTraceEnvelope) -> dict:
    try:
        duplicate = record_workflow_event(payload.trace_id, payload.event.model_dump(mode="json"))
    except ValueError as error:
        raise HTTPException(409, str(error)) from None
    return {"trace_id": payload.trace_id, "duplicate": duplicate}


@app.post("/trace")
async def record_trace(payload: Trace) -> dict[str, object]:
    try:
        saved = append_trace(payload)
    except ValueError as error:
        raise HTTPException(422, str(error)) from None
    return {
        "fixture": False,
        "status": "RECORDED",
        "run_id": saved["run_id"],
        "step_id": saved["step_id"],
    }


@app.get("/runs/{run_id}/trace")
async def get_run_trace(run_id: str) -> dict[str, object]:
    try:
        safe_run_id(run_id)
    except ValueError as error:
        raise HTTPException(422, str(error)) from None
    steps = load_run_traces(run_id)
    return {
        "fixture": False,
        "status": "OK",
        "run_id": run_id,
        "step_count": len(steps),
        "steps": steps,
    }


@app.post("/replay")
async def replay_run(payload: ReplayRequest) -> dict[str, object]:
    try:
        safe_run_id(payload.run_id)
    except ValueError as error:
        raise HTTPException(422, str(error)) from None
    return replay_run_traces(payload.run_id)


@app.get("/metrics")
async def get_metrics() -> dict[str, object]:
    return {"fixture": False, **aggregate_metrics()}


@app.get("/drift")
async def get_drift() -> dict[str, object]:
    baseline_path = Path(os.getenv("DRIFT_BASELINE_PATH", "artifacts/drift-baseline.json"))
    if not baseline_path.is_file():
        return {
            "status": "NO_BASELINE_YET",
            "freshness_days": None,
            "niche_coverage": {},
            "verdict_distribution": {},
        }
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    return compute_drift_report(baseline, None)


@app.post("/drift")
async def post_drift(payload: DriftRequest) -> dict[str, object]:
    return compute_drift_report(payload.current, payload.baseline)
