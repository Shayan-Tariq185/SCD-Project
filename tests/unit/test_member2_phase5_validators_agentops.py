from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path

from fastapi.testclient import TestClient

from contracts.models import Dimension, Evidence, Profile, Trace
from jobs.evaluation.__main__ import main as eval_main
from services.agentops.src.main import app as agentops_app
from services.agentops.src.store import compute_drift_report
from services.validators.src.agents import run_parallel_validation


def _profile() -> Profile:
    return Profile(
        user_id="u1",
        skills=["python", "react"],
        hours_per_week=15,
        weeks_available=6,
        team_size=2,
        compute="laptop",
        goal="course_project",
        interests=["developer-tools"],
        version=1,
    )


def _evidence() -> list[Evidence]:
    return [
        Evidence(
            evidence_id="hn_1#c0",
            card_id="hn_1",
            chunk_id="c0",
            quote="Students need fast offline validation.",
            source="hackernews",
            url="https://news.ycombinator.com/item?id=1",  # type: ignore[arg-type]
            retrieved_at=datetime(2026, 12, 6, tzinfo=UTC),
            provenance_group="hn_1",
            snapshot_version="snap-1",
        )
    ]


def test_m9_four_parallel_agents_and_timeout_abstention() -> None:
    async def mock_scorer(
        dim: Dimension, _idea: str, ev: list[Evidence], _run_id: str
    ) -> dict[str, object]:
        if dim == "risk":
            raise TimeoutError("simulated timeout")
        return {
            "result": {
                "dimension": dim,
                "score": 4.0,
                "confidence": 0.85,
                "evidence_ids": [ev[0].evidence_id],
                "features": {"estimated_effort_hours": 120} if dim == "feasibility" else {},
                "reason": "Evidence-backed score.",
                "rubric_version": "v1",
                "model": "qwen2.5-1.5b-qlora-v1",
                "prompt_version": "v1",
            }
        }

    res = asyncio.run(
        run_parallel_validation(
            run_id="run-m9-1",
            idea_title="Offline validator",
            idea_description="A tool that validates student ideas.",
            profile=_profile(),
            evidence=_evidence(),
            scorer_fn=mock_scorer,
        )
    )
    replies = {r["agent"]: r for r in res["agent_replies"]}
    assert set(replies.keys()) == {"demand", "competition", "feasibility", "risk"}
    assert replies["demand"]["scores"][0]["dimension"] == "demand_pain"
    assert len(replies["competition"]["scores"]) == 2
    assert replies["feasibility"]["estimated_effort_hours"] == 120
    assert replies["risk"]["scores"][0]["status"] == "ABSTAINED"


def test_m13_traces_redaction_replay_metrics_and_drift(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("TRACE_DIR", str(tmp_path))
    client = TestClient(agentops_app)

    trace = Trace(
        run_id="run-123",
        step_id=1,
        parent_step=None,
        agent="tools",
        kind="llm_call",
        tool="m5_llm_fallback",
        input=json.dumps({"api_key": "SECRET_KEY_123", "prompt": "score idea"}),
        output=json.dumps({"score": 4.0}),
        tokens_in=120,
        tokens_out=45,
        cost_usd=0.0,
        pricing_version="free-tier-2026-12",
        cost_kind="measured",
        latency_ms=350.0,
        retries=1,
        model="gemini-3.5-flash-lite",
        cache_hit=False,
        error=None,
        timestamp=datetime(2026, 12, 6, tzinfo=UTC),
        replay=False,
    )
    post_res = client.post("/trace", json=trace.model_dump(mode="json"))
    assert post_res.status_code == 200

    got = client.get("/runs/run-123/trace")
    assert got.status_code == 200
    steps = got.json()["steps"]
    assert len(steps) == 1
    assert json.loads(steps[0]["input"])["api_key"] == "[REDACTED]"

    replay = client.post("/replay", json={"run_id": "run-123"})
    assert replay.status_code == 200
    assert replay.json()["mode"] == "replay"
    assert replay.json()["steps"][0]["mode"] == "replay"

    # Original trace file untouched
    assert len(client.get("/runs/run-123/trace").json()["steps"]) == 1

    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert metrics.json()["total_tokens"] == 165
    assert metrics.json()["cost_per_verdict_usd"] == 0.0
    assert metrics.json()["fallback_count"] == 1

    no_base = compute_drift_report({"freshness_days": 1.0, "verdict_distribution": {"GO": 0.5}}, None)
    assert no_base["status"] == "NO_BASELINE_YET"
    with_base = compute_drift_report(
        {"freshness_days": 2.0, "verdict_distribution": {"GO": 0.6}},
        {"freshness_days": 1.0, "verdict_distribution": {"GO": 0.4}},
    )
    assert with_base["deltas"]["verdict_distribution_delta"]["GO"] == 0.2


def test_eval_behavior_suite_cli(tmp_path: Path) -> None:
    out = tmp_path / "behavior.json"
    code = eval_main(["--suite", "behavior", "--output", str(out)])
    assert code == 0
    assert json.loads(out.read_text(encoding="utf-8"))["status"] == "PASS"
