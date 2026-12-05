from __future__ import annotations

import os
from pathlib import Path

from contracts.models import Dimension, Evidence, Nonempty, WireModel
from scd_shared.runtime import make_app


class ScoreRequest(WireModel):
    dimension: Dimension
    idea_text: Nonempty
    rubric_version: Nonempty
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
    """Phase 1 development fixture stub; fine-tuned CPU GGUF serving arrives in Phase 4."""
    return {
        "fixture": True,
        "status": "ABSTAINED",
        "dimension": payload.dimension,
        "reason": "SYNTHETIC_FIXTURE: fine-tuned model artifact not loaded in Phase 1",
        "missing": ["fine_tuned_model"],
        "evidence_ids": [e.evidence_id for e in payload.evidence],
    }
