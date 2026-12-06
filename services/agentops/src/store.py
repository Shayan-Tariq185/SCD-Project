from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

from contracts.models import Trace

SECRET_KEYS = frozenset(
    {"api_key", "authorization", "x-goog-api-key", "password", "token", "secret", "hosted_api_key"}
)
SECRET_STR_RE = re.compile(
    r'("(?:api_key|authorization|x-goog-api-key|password|token|secret|hosted_api_key)"\s*:\s*)"[^"]*"',
    re.I,
)


def get_trace_dir() -> Path:
    return Path(os.getenv("TRACE_DIR", "/traces"))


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
    root = trace_dir or get_trace_dir()
    root.mkdir(parents=True, exist_ok=True)
    dumped = redact_secrets(trace.model_dump(mode="json"))
    path = root / f"{trace.run_id}.jsonl"
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(dumped) + "\n")
    return dict(dumped)


def load_run_traces(run_id: str, *, trace_dir: Path | None = None) -> list[dict[str, Any]]:
    root = trace_dir or get_trace_dir()
    path = root / f"{run_id}.jsonl"
    if not path.is_file():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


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

    n_runs = len(run_files)
    n_steps = len(all_steps)
    total_tokens = sum(int(s.get("tokens_in", 0)) + int(s.get("tokens_out", 0)) for s in all_steps)
    total_cost = sum(float(s.get("cost_usd", 0.0)) for s in all_steps)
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
        "cost_per_verdict_usd": round(total_cost / max(n_runs, 1), 6),
        "cache_hit_rate": round(cache_hits / max(n_steps, 1), 4) if n_steps else 0.0,
        "fallback_count": fallbacks,
        "blocked_injections": blocked,
        "avg_latency_by_agent_ms": avg_latency,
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
