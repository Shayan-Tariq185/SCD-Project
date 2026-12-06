from __future__ import annotations

import asyncio
import math
import os
import time
from collections.abc import Awaitable, Callable
from typing import Any

import httpx

from contracts.models import Abstention, Dimension, DimensionScore, Evidence, Profile, Versions
from contracts.workflows import Agent, AgentReply
from services.scorer.src.inference import score_with_retry_and_fallback

ScorerFn = Callable[[Dimension, str, list[Evidence], str], Awaitable[dict[str, Any]]]

AGENT_DIMENSIONS: dict[Agent, tuple[Dimension, ...]] = {
    "demand": ("demand_pain",),
    "competition": ("competition", "differentiation"),
    "feasibility": ("feasibility", "learning"),
    "risk": ("risk",),
}

RISK_BLOCKER_TERMS = ("scrape private", "bypass captcha", "stolen credentials", "medical prescription")


async def _default_scorer(
    dimension: Dimension,
    idea_text: str,
    evidence: list[Evidence],
    run_id: str,
) -> dict[str, Any]:
    scorer_url = os.getenv("SCORER_URL", "http://scorer:8000").rstrip("/")
    async with httpx.AsyncClient(timeout=60.0, follow_redirects=False, trust_env=False) as client:
        resp = await client.post(
            f"{scorer_url}/score",
            headers={"x-request-id": run_id},
            json={
                "dimension": dimension,
                "idea_text": idea_text,
                "rubric_version": "v1",
                "prompt_version": "v1",
                "evidence": [ev.model_dump(mode="json") for ev in evidence],
            },
        )
        resp.raise_for_status()
        return dict(resp.json())


async def local_eval_scorer(
    dimension: Dimension,
    idea_text: str,
    evidence: list[Evidence],
    _run_id: str,
) -> dict[str, Any]:
    """In-process fallback scorer helper for offline tests when SCORER_URL is not running."""
    return await score_with_retry_and_fallback(
        dimension=dimension,
        idea_text=idea_text,
        evidence=evidence,
        rubric_version="v1",
        prompt_version="v1",
        model_id="qwen2.5-1.5b-qlora-v1",
    )


def compute_profile_features(profile: Profile) -> dict[str, float]:
    available_hours = float(profile.hours_per_week * profile.weeks_available * profile.team_size)
    return {"available_hours": available_hours, "team_size": float(profile.team_size)}


def effort_from_scores(scores: list[DimensionScore | Abstention]) -> float | None:
    for score in scores:
        if isinstance(score, DimensionScore) and score.dimension == "feasibility":
            value = score.features.get("estimated_effort_hours")
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                effort = float(value)
                if math.isfinite(effort) and effort >= 0:
                    return effort
    # Capacity alone cannot establish the effort required by a project.
    return None


def detect_risk_blocker(idea_text: str) -> str | None:
    lower = idea_text.lower()
    for term in RISK_BLOCKER_TERMS:
        if term in lower:
            return f"Named legal/safety blocker: '{term}'"
    return None


def _abstain(dimension: Dimension, evidence: list[Evidence], reason: str) -> Abstention:
    return Abstention(
        dimension=dimension,
        status="ABSTAINED",
        reason=reason,
        missing=["valid_dimension_score"],
        evidence_ids=[ev.evidence_id for ev in evidence],
        versions=Versions(
            engine="m9-validators",
            rubric="v1",
            prompt="v1",
            config="v1",
            profile="v1",
            idea="v1",
            model="m10-scorer",
            evidence_snapshot=evidence[0].snapshot_version if evidence else "none",
        ),
    )


async def _run_one_agent(
    agent: Agent,
    *,
    run_id: str,
    idea_text: str,
    profile: Profile,
    evidence: list[Evidence],
    scorer_fn: ScorerFn,
    timeout_sec: float,
) -> dict[str, Any]:
    started = time.perf_counter()
    dims = AGENT_DIMENSIONS[agent]
    scores: list[DimensionScore | Abstention] = []
    for dim in dims:
        try:
            raw = await asyncio.wait_for(
                scorer_fn(dim, idea_text, evidence, run_id), timeout=timeout_sec
            )
            payload = raw.get("result", raw)
            if payload.get("status") == "ABSTAINED":
                scores.append(Abstention.model_validate(payload))
            else:
                scores.append(DimensionScore.model_validate(payload))
        except Exception as exc:
            scores.append(_abstain(dim, evidence, f"Agent {agent} failed or timed out: {exc}"))

    reply = AgentReply(
        agent=agent,
        scores=scores,
        estimated_effort_hours=effort_from_scores(scores) if agent == "feasibility" else None,
        risk_blocker=detect_risk_blocker(idea_text) if agent == "risk" else None,
    )
    return {
        "agent": agent,
        "latency_ms": round((time.perf_counter() - started) * 1000, 2),
        "reply": reply.model_dump(mode="json"),
    }


async def run_parallel_validation(
    *,
    run_id: str,
    idea_title: str,
    idea_description: str,
    profile: Profile,
    evidence: list[Evidence],
    scorer_fn: ScorerFn = _default_scorer,
    timeout_sec: float = 30.0,
) -> dict[str, Any]:
    """Run all 4 validation agents concurrently and return their mapped replies."""
    idea_text = f"{idea_title}\n{idea_description}"
    agents: tuple[Agent, ...] = ("demand", "competition", "feasibility", "risk")
    tasks = [
        _run_one_agent(
            agent,
            run_id=run_id,
            idea_text=idea_text,
            profile=profile,
            evidence=evidence,
            scorer_fn=scorer_fn,
            timeout_sec=timeout_sec,
        )
        for agent in agents
    ]
    agent_outputs = await asyncio.gather(*tasks)
    return {
        "run_id": run_id,
        "agent_replies": [item["reply"] for item in agent_outputs],
        "timings_ms": {item["agent"]: item["latency_ms"] for item in agent_outputs},
    }
