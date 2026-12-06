from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from contracts.models import Evidence
from eval.models.compare import ModelPrediction, compare_models
from jobs.finetune.validate_data import validate_manifest
from services.scorer.src.inference import score_with_retry_and_fallback


def _sample_evidence() -> list[Evidence]:
    return [
        Evidence(
            evidence_id="hn_1#c0",
            card_id="hn_1",
            chunk_id="c0",
            quote="Students waste hours reconciling manual checklists.",
            source="hackernews",
            url="https://news.ycombinator.com/item?id=1",  # type: ignore[arg-type]
            retrieved_at=datetime(2026, 12, 6, tzinfo=UTC),
            provenance_group="hn_1",
            snapshot_version="snap-1",
        )
    ]


def test_m10_native_valid_and_retry_then_fallback() -> None:
    asyncio.run(_run_m10_native_valid_and_retry_then_fallback())


async def _run_m10_native_valid_and_retry_then_fallback() -> None:
    ev = _sample_evidence()

    async def good_local(_prompt: str) -> str:
        return json.dumps(
            {
                "score": 4.0,
                "confidence": 0.85,
                "evidence_ids": ["hn_1#c0"],
                "reason": "Clear pain in HN thread.",
            }
        )

    async def unused_hosted(_prompt: str) -> str:
        raise AssertionError("Hosted fallback should not be called when local succeeds")

    ok = await score_with_retry_and_fallback(
        dimension="demand_pain",
        idea_text="Checklist automation",
        evidence=ev,
        rubric_version="v1",
        prompt_version="v1",
        model_id="qwen2.5-1.5b-qlora-v1",
        local_infer=good_local,
        hosted_infer=unused_hosted,
    )
    assert ok["native_valid"] is True
    assert ok["retried"] is False
    assert ok["fallback_used"] is False
    assert ok["result"]["score"] == 4.0

    # Invalid JSON twice -> falls back to M5 hosted
    async def bad_local(_prompt: str) -> str:
        return "not-json-output"

    async def good_hosted(_prompt: str) -> str:
        return json.dumps(
            {
                "score": 3.5,
                "confidence": 0.8,
                "evidence_ids": ["hn_1#c0"],
                "reason": "Hosted fallback valid output.",
            }
        )

    fb = await score_with_retry_and_fallback(
        dimension="demand_pain",
        idea_text="Checklist automation",
        evidence=ev,
        rubric_version="v1",
        prompt_version="v1",
        model_id="qwen2.5-1.5b-qlora-v1",
        local_infer=bad_local,
        hosted_infer=good_hosted,
    )
    assert fb["native_valid"] is False
    assert fb["retried"] is True
    assert fb["fallback_used"] is True
    assert fb["result"]["score"] == 3.5

    # Unknown evidence ID in both -> explicit abstention
    async def hallucinated(_prompt: str) -> str:
        return json.dumps(
            {
                "score": 5.0,
                "confidence": 0.9,
                "evidence_ids": ["fake_999#c0"],
                "reason": "Invented citation.",
            }
        )

    abstained = await score_with_retry_and_fallback(
        dimension="demand_pain",
        idea_text="Checklist automation",
        evidence=ev,
        rubric_version="v1",
        prompt_version="v1",
        model_id="qwen2.5-1.5b-qlora-v1",
        local_infer=hallucinated,
        hosted_infer=hallucinated,
    )
    assert abstained["result"]["status"] == "ABSTAINED"


def test_validate_data_manifest_minimums(tmp_path: Path) -> None:
    small = tmp_path / "small.json"
    small.write_text(json.dumps({"train_rows": 50, "held_out_human_checked": 10}), encoding="utf-8")
    with pytest.raises(ValueError):
        validate_manifest(small, enforce_minimums=True)

    full = tmp_path / "full.json"
    full.write_text(json.dumps({"train_rows": 320, "held_out_human_checked": 64}), encoding="utf-8")
    assert validate_manifest(full, enforce_minimums=True)["status"] == "VALID"


def test_model_comparison_metrics_and_negative_case() -> None:
    report = compare_models(
        {
            "base": [
                ModelPrediction("r1", 4.0, 2.0, False, True, True, 800.0),
                ModelPrediction("r2", 3.0, 3.0, True, True, True, 750.0),
            ],
            "fine_tuned": [
                ModelPrediction("r1", 4.0, 4.0, True, True, True, 450.0),
                ModelPrediction("r2", 3.0, 1.5, True, True, True, 440.0),
            ],
        }
    )
    assert report["models"]["fine_tuned"]["native_json_valid_rate"] == 1.0
    assert report["models"]["base"]["native_json_valid_rate"] == 0.5
    assert len(report["negative_cases"]) == 1
    assert report["negative_cases"][0]["row_id"] == "r2"
