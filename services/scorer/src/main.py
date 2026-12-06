from __future__ import annotations

import os
from pathlib import Path

from contracts.models import Dimension, Evidence, Nonempty, WireModel
from scd_shared.runtime import make_app
from services.scorer.src.inference import score_with_retry_and_fallback


class ScoreRequest(WireModel):
    dimension: Dimension
    idea_text: Nonempty
    rubric_version: Nonempty = "v1"
    prompt_version: Nonempty = "v1"
    evidence: list[Evidence] = []


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"fixture_mode": True}
    model_path = os.getenv("SCORER_MODEL_PATH", "/models/scorer.gguf")
    # Model absence must report unready (503), never silent base fallback.
    return {"model_artifact_present": Path(model_path).is_file()}


app = make_app("scorer", ready)


@app.post("/score")
async def score_dimension(payload: ScoreRequest) -> dict[str, object]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true" and not payload.evidence:
        return {
            "fixture": True,
            "status": "ABSTAINED",
            "dimension": payload.dimension,
            "reason": "SYNTHETIC_FIXTURE: fine-tuned model artifact not loaded in Phase 1",
            "missing": ["fine_tuned_model"],
            "evidence_ids": [],
        }

    model_id = os.getenv("SCORER_MODEL_ID", "qwen2.5-1.5b-qlora-v1")
    outcome = await score_with_retry_and_fallback(
        dimension=payload.dimension,
        idea_text=payload.idea_text,
        evidence=payload.evidence,
        rubric_version=payload.rubric_version,
        prompt_version=payload.prompt_version,
        model_id=model_id,
    )
    return {"fixture": False, **outcome}
