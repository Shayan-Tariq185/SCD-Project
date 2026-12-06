"""Receipt visibility, replay and accounting with synthetic records in temporary storage."""

import json

import pytest
from fastapi.testclient import TestClient

from contracts.models import Trace
from contracts.workflows import usage
from services.agentops.src.main import app
from services.agentops.src.store import aggregate_metrics, append_trace


def legacy_trace(run_id="run1", cost=0):
    return Trace.model_validate({
        "run_id": run_id, "step_id": 1, "parent_step": None, "agent": "tools",
        "kind": "llm_call", "tool": "m5_llm_fallback", "input": "Synthetic input",
        "output": "Synthetic output", "tokens_in": 150, "tokens_out": 50,
        "cost_usd": cost, "pricing_version": "offline-free-assumption",
        "cost_kind": "unknown" if cost is None else "measured",
        "latency_ms": 10, "retries": 0, "model": "offline-model", "cache_hit": False,
        "error": None, "timestamp": "2026-12-06T00:00:00Z", "replay": False,
    })


def receipt_body(run_id="run1", mode="live"):
    return {"trace_id": f"{run_id}:op:reservation1", "event": {
        "run_id": run_id, "operation_id": "candidate0:demand", "mode": mode,
        "actual": usage(requests=2, tokens=200, steps=1).model_dump(), "retry": False,
        "profile_version": 1, "idea_version": 1,
        "versions": {"model": "offline-model"}, "model_ids": ["offline-model"],
    }}


def test_workflow_receipts_visible_in_history_replay_and_metrics_without_double_count(tmp_path, monkeypatch):
    monkeypatch.setenv("TRACE_DIR", str(tmp_path))
    client = TestClient(app)
    assert client.post("/trace", json=legacy_trace().model_dump(mode="json")).status_code == 200
    body = receipt_body()
    assert client.post("/workflow/traces", json=body).status_code == 200
    assert client.post("/workflow/traces", json=body).json()["duplicate"]
    history = client.get("/runs/run1/trace").json()
    assert history["step_count"] == 2
    assert history["steps"][1]["actual"]["tokens"] == 200
    path = next((tmp_path / "workflow-events").glob("*.json"))
    original = path.read_bytes()
    replay = client.post("/replay", json={"run_id": "run1"}).json()
    assert replay["recorded_only"] and replay["step_count"] == 2
    assert all(row["mode"] == "replay" for row in replay["steps"])
    assert path.read_bytes() == original
    metrics = client.get("/metrics").json()
    assert metrics["total_tokens"] == 200  # Not400 from double-counted annotations.
    assert metrics["total_runs"] == 1 and metrics["total_steps"] == 1
    assert metrics["workflow_receipt_count"] == 1
    assert metrics["cost_per_verdict_usd"] is None
    assert metrics["workflow_tokens_by_mode"] == {"live": 200, "replay": 0}
    assert "outbox" in metrics["accounting_completeness"]


def test_workflow_only_quality_observations_stay_unknown(tmp_path, monkeypatch):
    monkeypatch.setenv("TRACE_DIR", str(tmp_path))
    client = TestClient(app)
    client.post("/workflow/traces", json=receipt_body(mode="replay"))
    metrics = client.get("/metrics").json()
    assert metrics["total_tokens"] == 200
    assert metrics["fallback_count"] is None and metrics["cache_hit_rate"] is None
    assert metrics["blocked_injections"] is None
    assert metrics["avg_latency_by_agent_ms"] == {}
    assert metrics["workflow_tokens_by_mode"] == {"live": 0, "replay": 200}


def test_unknown_cost_and_legacy_only_run_are_not_zeroed(tmp_path):
    append_trace(legacy_trace(cost=None), trace_dir=tmp_path)
    result = aggregate_metrics(trace_dir=tmp_path)
    assert result["total_tokens"] == 200
    assert result["cost_per_verdict_usd"] is None and result["cost_per_run_usd"] is None


def test_unsafe_trace_ids_cannot_escape_trace_directory(tmp_path, monkeypatch):
    monkeypatch.setenv("TRACE_DIR", str(tmp_path))
    client = TestClient(app)
    assert client.post("/replay", json={"run_id": "../outside"}).status_code == 422
    payload = legacy_trace().model_dump(mode="json")
    payload["run_id"] = "../outside"
    assert client.post("/trace", json=payload).status_code == 422
    assert list(tmp_path.iterdir()) == []


def test_corrupt_receipt_cannot_silently_produce_zero_metrics(tmp_path, monkeypatch):
    monkeypatch.setenv("TRACE_DIR", str(tmp_path))
    TestClient(app).post("/workflow/traces", json=receipt_body())
    path = next((tmp_path / "workflow-events").glob("*.json"))
    value = json.loads(path.read_text())
    value["trace_id"] = "another-run:op:forged"
    path.write_text(json.dumps(value))
    with pytest.raises(ValueError, match="identity"):
        aggregate_metrics(trace_dir=tmp_path)
