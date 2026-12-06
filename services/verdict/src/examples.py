"""Synthetic worked example only; no collected evidence or model output."""

import json

from contracts.verdict import VerdictRequest

from .configuration import load_settings
from .engine import ORDER, evaluate


def example_request(source_count: int = 3) -> VerdictRequest:
    evidence = [
        {
            "evidence_id": f"fixture-{i}#chunk-1",
            "card_id": f"fixture-{i}",
            "chunk_id": "chunk-1",
            "quote": "SYNTHETIC test statement; not a source observation.",
            "source": "hackernews" if i % 2 == 0 else "github",
            "url": f"https://example.org/fixture/{i}",
            "retrieved_at": "2026-12-05T00:00:00Z",
            "provenance_group": f"fixture-group-{i}",
            "snapshot_version": "synthetic-example-v1",
        }
        for i in range(source_count)
    ]
    ids = [e["evidence_id"] for e in evidence]
    versions = dict(
        engine="m11-v1",
        rubric="example-rubric-v1",
        prompt="example-prompt-v1",
        config="verdict-defaults-v1",
        profile="1",
        idea="1",
        model="synthetic-no-model",
        evidence_snapshot="synthetic-example-v1",
    )
    scores: list[dict[str, object]] = [
        {
            "dimension": d,
            "score": value,
            "confidence": 0.6 if d == "feasibility" else 0.8,
            "evidence_ids": ids,
            "features": {},
            "reason": "Invented score for arithmetic tests only",
            "rubric_version": versions["rubric"],
            "model": versions["model"],
            "prompt_version": versions["prompt"],
        }
        for d, value in zip(ORDER, [3.5, 2, 3, 4, 3.5, 4.5])
    ]
    return VerdictRequest.model_validate(
        dict(
            idea_id="synthetic-idea",
            version=1,
            run_id="synthetic-run",
            profile=dict(
                user_id="synthetic-user",
                skills=["python"],
                hours_per_week=10,
                weeks_available=4,
                team_size=2,
                compute="laptop",
                goal="portfolio",
                interests=["education"],
                version=1,
            ),
            scores=scores,
            evidence=evidence,
            facts=dict(
                independent_sources=source_count,
                platform_count=len({e["source"] for e in evidence}),
                provenance_groups=[e["provenance_group"] for e in evidence],
                platforms=sorted({e["source"] for e in evidence}),
                estimated_effort_hours=60,
                available_hours=80,
                risk_blocker=None,
                duplicate_product_id=None,
                duplicate_product_name=None,
                same_user_core_features=False,
                evidence_ids=ids,
            ),
            versions=versions,
        )
    )


if __name__ == "__main__":
    request = example_request()
    result = evaluate(request, load_settings().configs["portfolio"])
    print(
        json.dumps(
            {
                "notice": "SYNTHETIC ENGINE UNIT EXAMPLE, not full-system accuracy",
                "score": result.score,
                "verdict": result.verdict,
                "stability": result.stability,
                "scenarios": result.sensitivity["scenarios"],
            },
            indent=2,
        )
    )
