from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

from contracts.models import Trace, Usage

SECRET_KEYS = frozenset(
    {"api_key", "authorization", "x-goog-api-key", "password", "token", "secret", "hosted_api_key"}
)
SECRET_STR_RE = re.compile(
    r'("(?:api_key|authorization|x-goog-api-key|password|token|secret|hosted_api_key)"\s*:\s*)"[^"]*"',
    re.I,
)


def get_trace_dir() -> Path:
    return Path(os.getenv("TRACE_DIR", "/traces"))


def safe_run_id(run_id: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", run_id):
        raise ValueError("Invalid trace run ID")
    return run_id


def workflow_receipts(root: Path, run_id: str | None = None) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in sorted((root / "workflow-events").glob("*.json")):
        saved = json.loads(path.read_text(encoding="utf-8"))
        event = saved["event"]
        identity = saved["trace_id"]
        safe_run_id(event["run_id"])
        if (not identity.startswith(event["run_id"] + ":op:")
                or path.stem != hashlib.sha256(identity.encode()).hexdigest()):
            raise ValueError("Invalid persisted workflow receipt identity")
        actual = Usage.model_validate(event["actual"])
        if run_id is None or event["run_id"] == run_id:
            rows.append({
                "run_id": event["run_id"], "step_id": identity,
                "kind": "workflow_receipt", "agent": event["operation_id"].rsplit(":", 1)[-1],
                "operation_id": event["operation_id"], "mode": event["mode"],
                "actual": actual.model_dump(mode="json"), "versions": event["versions"],
                "model_ids": event["model_ids"], "retry": event["retry"],
                "usage_source": "authoritative_operation_receipt",
            })
    return sorted(rows, key=lambda row: (row["run_id"], row["operation_id"], row["step_id"]))


def redact_secrets(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {
            k: ("[REDACTED]" if str(k).lower() in SECRET_KEYS else redact_secrets(v))
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [redact_secrets(item) for item in obj]
    if isinstance(obj, str):
        return SECRET_STR_RE.sub(r'\1"[REDACTED]"', obj)
    return obj


def record_workflow_event(trace_id: str, event: dict[str, Any]) -> bool:
    """Atomically persist one redacted outbox event; reject conflicting retries."""
    run_id = str(event.get("run_id", ""))
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", run_id) or not trace_id.startswith(
        run_id + ":op:"
    ):
        raise ValueError("Invalid workflow trace identity")
    root = get_trace_dir() / "workflow-events"
    root.mkdir(parents=True, exist_ok=True)
    target = root / (hashlib.sha256(trace_id.encode()).hexdigest() + ".json")
    value = {"trace_id": trace_id, "event": redact_secrets(event)}
    body = json.dumps(value, sort_keys=True, separators=(",", ":"))
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=root, delete=False) as out:
            temporary = Path(out.name)
            out.write(body)
            out.flush()
            os.fsync(out.fileno())
        try:
            os.link(temporary, target)
            return False
        except FileExistsError:
            if target.read_text(encoding="utf-8") != body:
                raise ValueError("Conflicting workflow trace retry") from None
            return True
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def append_trace(trace: Trace, *, trace_dir: Path | None = None) -> dict[str, Any]:
    safe_run_id(trace.run_id)
    root = trace_dir or get_trace_dir()
    root.mkdir(parents=True, exist_ok=True)
    dumped = redact_secrets(trace.model_dump(mode="json"))
    path = root / f"{trace.run_id}.jsonl"
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(dumped) + "\n")
    return dict(dumped)


def load_run_traces(run_id: str, *, trace_dir: Path | None = None) -> list[dict[str, Any]]:
    safe_run_id(run_id)
    root = trace_dir or get_trace_dir()
    path = root / f"{run_id}.jsonl"
    rows: list[dict[str, Any]] = []
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows + workflow_receipts(root, run_id)


def replay_run_traces(run_id: str, *, trace_dir: Path | None = None) -> dict[str, Any]:
    """Replay recorded steps without modifying the original trace file."""
    original = load_run_traces(run_id, trace_dir=trace_dir)
    replayed_steps = [
        {**step, "mode": "replay", "replayed_from_step": step["step_id"]} for step in original
    ]
    return {
        "mode": "replay",
        "run_id": run_id,
        "step_count": len(replayed_steps),
        "steps": replayed_steps,
        "recorded_only": True,
        "ordering": "Legacy file order, then workflow receipts sorted by operation ID; not execution chronology",
    }


def aggregate_metrics(*, trace_dir: Path | None = None) -> dict[str, Any]:
    root = trace_dir or get_trace_dir()
    if not root.is_dir():
        return {
            "total_runs": 0,
            "total_steps": 0,
            "total_tokens": 0,
            "cost_per_verdict_usd": 0.0,
            "cache_hit_rate": 0.0,
            "fallback_count": 0,
            "blocked_injections": 0,
            "avg_latency_by_agent_ms": {},
        }

    run_files = sorted(root.glob("*.jsonl"))
    all_steps: list[dict[str, Any]] = []
    for rf in run_files:
        for line in rf.read_text(encoding="utf-8").splitlines():
            if line.strip():
                all_steps.append(json.loads(line))

    receipts = workflow_receipts(root)
    workflow_runs = {row["run_id"] for row in receipts}
    # Child model/tool annotations can describe the same spending as an operation
    # receipt. Use the authoritative operation totals for those runs, not both.
    legacy_only = [row for row in all_steps if row["run_id"] not in workflow_runs]
    n_runs = len(workflow_runs | {row["run_id"] for row in all_steps})
    n_steps = sum(row["actual"]["steps"] for row in receipts) + len(legacy_only)
    total_tokens = (
        sum(row["actual"]["tokens"] for row in receipts)
        + sum(int(row["tokens_in"]) + int(row["tokens_out"]) for row in legacy_only)
    )
    costs = [row["actual"]["cost_usd"] for row in receipts] + [row["cost_usd"] for row in legacy_only]
    total_cost = None if any(cost is None for cost in costs) else sum(costs)
    cache_hits = sum(1 for s in all_steps if s.get("cache_hit") is True)
    fallbacks = sum(
        1
        for s in all_steps
        if "fallback" in str(s.get("tool", "")).lower()
        or "fallback" in str(s.get("kind", "")).lower()
    )
    blocked = sum(1 for s in all_steps if "injection" in str(s.get("error", "")).lower())

    by_agent: dict[str, list[float]] = {}
    for s in all_steps:
        agent = str(s.get("agent", "unknown"))
        by_agent.setdefault(agent, []).append(float(s.get("latency_ms", 0.0)))

    avg_latency = {
        agent: round(sum(vals) / len(vals), 2) for agent, vals in sorted(by_agent.items())
    }
    return {
        "total_runs": n_runs,
        "total_steps": n_steps,
        "total_tokens": total_tokens,
        # Legacy name retained; operation receipts do not prove completed verdicts.
        "cost_per_verdict_usd": None if receipts or total_cost is None else round(total_cost / max(n_runs, 1), 6),
        "cost_per_run_usd": None if total_cost is None else round(total_cost / max(n_runs, 1), 6),
        "cache_hit_rate": round(cache_hits / len(all_steps), 4) if all_steps else None,
        "fallback_count": fallbacks if all_steps else None,
        "blocked_injections": blocked if all_steps else None,
        "avg_latency_by_agent_ms": avg_latency,
        "workflow_receipt_count": len(receipts),
        "legacy_annotation_count": len(all_steps),
        "accounting_source": "Operation receipts take precedence over same-run legacy annotations",
        "accounting_completeness": "Recorded receipts only; outbox delivery/completed verdicts are not proven by this endpoint",
        "quality_metric_scope": "Cache/fallback/injection/latency observations are legacy annotations only",
        "workflow_tokens_by_mode": {
            mode: sum(row["actual"]["tokens"] for row in receipts if row["mode"] == mode)
            for mode in ("live", "replay")
        },
    }


def compute_drift_report(
    current_batch: dict[str, Any],
    baseline_batch: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute freshness, niche coverage, and verdict distribution drift with denominators."""
    if baseline_batch is None:
        return {
            "status": "NO_BASELINE_YET",
            "current": current_batch,
            "deltas": {},
        }
    cur_dist = current_batch.get("verdict_distribution", {})
    base_dist = baseline_batch.get("verdict_distribution", {})
    all_labels = sorted(set(cur_dist) | set(base_dist))
    verdict_delta = {
        lbl: round(float(cur_dist.get(lbl, 0.0)) - float(base_dist.get(lbl, 0.0)), 4)
        for lbl in all_labels
    }
    return {
        "status": "OK",
        "baseline": baseline_batch,
        "current": current_batch,
        "deltas": {
            "freshness_days_delta": round(
                float(current_batch.get("freshness_days", 0.0))
                - float(baseline_batch.get("freshness_days", 0.0)),
                2,
            ),
            "verdict_distribution_delta": verdict_delta,
        },
    }
