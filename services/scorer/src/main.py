from __future__ import annotations

import os
from pathlib import Path

from fastapi import HTTPException

from contracts.models import Dimension, Evidence, Nonempty, WireModel
from contracts.workflows import ReservationCredential
from scd_shared.runtime import make_app
from scd_shared.spending import SpendingError
from services.scorer.src.inference import score_with_retry_and_fallback
from services.scorer.src.reserved_inference import ReservedInference


class ScoreRequest(WireModel):
    dimension: Dimension
    idea_text: Nonempty
    rubric_version: Nonempty = "v1"
    prompt_version: Nonempty = "v1"
    evidence: list[Evidence] = []
    reservation: ReservationCredential | None = None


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

    if payload.reservation is None:
        raise HTTPException(403, "A workflow reservation is required before model inference")
    runner = ReservedInference(payload.reservation)
    try:
        outcome = await score_with_retry_and_fallback(
            dimension=payload.dimension,
            idea_text=payload.idea_text,
            evidence=payload.evidence,
            rubric_version=payload.rubric_version,
            prompt_version=payload.prompt_version,
            model_id=os.getenv("SCORER_MODEL_ID", "qwen2.5-1.5b-qlora-v1"),
            local_infer=runner.local,
            hosted_infer=runner.hosted,
        )
    except SpendingError as exc:
        raise HTTPException(503, "Model budget/usage unresolved; operation requires inspection") from exc
    return {"fixture": False, **outcome, "usage": runner.actual.model_dump(mode="json")}
