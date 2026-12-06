from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ModelPrediction:
    row_id: str
    gold_score: float
    predicted_score: float | None
    native_json_valid: bool
    end_to_end_valid: bool
    valid_evidence_ids: bool
    latency_ms: float
    cost_usd: float = 0.0
    fallback_used: bool = False


def summarize_model_predictions(
    model_name: str,
    predictions: list[ModelPrediction],
) -> dict[str, Any]:
    """Compute MAE, within-1 share, native JSON validity, evidence share, latency, and cost."""
    n = len(predictions)
    if n == 0:
        return {"model": model_name, "sample_count": 0}

    scored = [p for p in predictions if p.predicted_score is not None]
    errors = [abs(p.gold_score - float(p.predicted_score)) for p in scored]
    mae = round(sum(errors) / len(errors), 4) if errors else None
    within_1 = round(sum(1 for e in errors if e <= 1.0) / len(errors), 4) if errors else 0.0

    return {
        "model": model_name,
        "sample_count": n,
        "scored_count": len(scored),
        "mae": mae,
        "within_1_share": within_1,
        "native_json_valid_rate": round(sum(1 for p in predictions if p.native_json_valid) / n, 4),
        "end_to_end_valid_rate": round(sum(1 for p in predictions if p.end_to_end_valid) / n, 4),
        "valid_evidence_id_share": round(sum(1 for p in predictions if p.valid_evidence_ids) / n, 4),
        "fallback_rate": round(sum(1 for p in predictions if p.fallback_used) / n, 4),
        "avg_latency_ms": round(sum(p.latency_ms for p in predictions) / n, 2),
        "cost_per_score_usd": round(sum(p.cost_usd for p in predictions) / n, 6),
    }


def compare_models(
    by_model: dict[str, list[ModelPrediction]],
) -> dict[str, Any]:
    """Compare base, fine_tuned, and hosted predictions on identical held-out rows."""
    summaries = {name: summarize_model_predictions(name, preds) for name, preds in by_model.items()}
    negative_cases: list[dict[str, Any]] = []
    if "base" in by_model and "fine_tuned" in by_model:
        base_map = {p.row_id: p for p in by_model["base"]}
        for ft in by_model["fine_tuned"]:
            b = base_map.get(ft.row_id)
            if b is None or b.predicted_score is None or ft.predicted_score is None:
                continue
            b_err = abs(b.gold_score - b.predicted_score)
            ft_err = abs(ft.gold_score - ft.predicted_score)
            if ft_err > b_err:
                negative_cases.append(
                    {
                        "row_id": ft.row_id,
                        "gold_score": ft.gold_score,
                        "base_pred": b.predicted_score,
                        "fine_tuned_pred": ft.predicted_score,
                        "reason": "Fine-tuned error exceeded base error",
                    }
                )
    return {"models": summaries, "negative_cases": negative_cases}
