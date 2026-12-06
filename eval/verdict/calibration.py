"""Pure grid evaluation. Does not train a model or fetch evidence."""

import hashlib
import json

from contracts.models import VerdictLabel
from contracts.verdict import VerdictSettings
from services.verdict.src.engine import classify

from .dataset import Case, validate_cases

LABELS: tuple[VerdictLabel, ...] = ("GO", "PIVOT", "NO-GO", "INSUFFICIENT_EVIDENCE")


def evaluate_cases(cases: list[Case], settings: VerdictSettings) -> dict:
    matrix = {label: {prediction: 0 for prediction in LABELS} for label in LABELS}
    predictions = []
    correct = harmful = 0
    for case in cases:
        original = case.request
        config = settings.configs[original.profile.goal]
        request = original.model_copy(
            update={
                "versions": original.versions.model_copy(
                    update={"config": config.version, "engine": settings.engine_version}
                )
            }
        )
        prediction = classify(request, config).verdict
        matrix[case.consensus][prediction] += 1
        correct += int(case.consensus == prediction)
        harmful += int(case.consensus == "NO-GO" and prediction == "GO")
        predictions.append(
            {
                "case_id": case.case_id,
                "human": case.consensus,
                "system": prediction,
                "input_sha256": hashlib.sha256(original.model_dump_json().encode()).hexdigest(),
            }
        )
    return {
        "sample_size": len(cases),
        "agreement": correct / len(cases) if cases else None,
        "harmful_human_no_go_system_go": harmful,
        "confusion_matrix": matrix,
        "predictions": predictions,
        "scope": "deterministic_engine_on_supplied_scores_not_end_to_end_model_accuracy",
    }


def propose(base: VerdictSettings) -> list[dict]:
    candidates = [{"id": "baseline", "settings": base.model_dump(mode="json")}]

    def add(identifier: str, raw: dict):
        for config in raw["configs"].values():
            config["version"] += "-" + identifier
        candidates.append(
            {
                "id": identifier,
                "settings": VerdictSettings.model_validate(raw).model_dump(mode="json"),
            }
        )

    for field, values in (("T_go", [65, 75]), ("T_no", [45, 55]), ("floor", [1.0, 2.0])):
        for value in values:
            raw = base.model_dump(mode="json")
            for config in raw["configs"].values():
                config["thresholds"][field] = value
            add(f"{field}-{value}", raw)
    for goal in base.configs:
        for delta in (-5, 5):
            raw = base.model_dump(mode="json")
            weights = raw["configs"][goal]["weights"]
            if weights["competition"] - delta < 0 or weights["demand_pain"] + delta < 0:
                continue
            weights["demand_pain"] += delta
            weights["competition"] -= delta
            add(f"weights-{goal}-{delta:+d}", raw)
    return candidates


def tune(
    cases: list[Case], candidates: list[dict], dataset_sha: str, *, fixture_only: bool = False
) -> dict:
    validate_cases(cases, "tuning", fixture_only=fixture_only)
    if not 1 <= len(candidates) <= 100 or candidates[0].get("id") != "baseline":
        raise ValueError("Grid must start with baseline and contain at most100 candidates")
    if len({c["id"] for c in candidates}) != len(candidates):
        raise ValueError("Candidate IDs must be unique")
    rows: list[tuple[tuple[int, int, int], dict, dict]] = []
    for index, candidate in enumerate(candidates):
        settings = VerdictSettings.model_validate(candidate["settings"])
        metrics = evaluate_cases(cases, settings)
        errors = sum(p["human"] != p["system"] for p in metrics["predictions"])
        rows.append(((metrics["harmful_human_no_go_system_go"], errors, index), candidate, metrics))
    _, winner, metrics = min(rows, key=lambda row: row[0])
    return {
        "result_kind": "SYNTHETIC_TOOLING_TEST" if fixture_only else "HUMAN_LABELLED_ENGINE_TUNING",
        "tuning_dataset_sha256": dataset_sha,
        "grid_sha256": hashlib.sha256(json.dumps(candidates, sort_keys=True).encode()).hexdigest(),
        "tuning_case_ids": [c.case_id for c in cases],
        "tuning_family_ids": [c.idea_family_id for c in cases],
        "tuning_idea_ids": [c.request.idea_id for c in cases],
        "selected_id": winner["id"],
        "settings": winner["settings"],
        "selection_rule": "Min harmful false-GO, then total disagreements, then grid order (baseline first)",
        "baseline": rows[0][2],
        "tuned": metrics,
        "candidates_evaluated": len(rows),
        "holdout_used_for_selection": False,
        "provenance_note": "Human declarations validated, not independent certification of authorship or scorer-training exclusion",
    }


def holdout(cases: list[Case], selection: dict, *, fixture_only: bool = False) -> dict:
    validate_cases(cases, "holdout", fixture_only=fixture_only)
    expected = "SYNTHETIC_TOOLING_TEST" if fixture_only else "HUMAN_LABELLED_ENGINE_TUNING"
    if (
        selection.get("result_kind") != expected
        or selection.get("holdout_used_for_selection") is not False
    ):
        raise ValueError("Need a frozen tuning selection with matching provenance")
    if set(selection["tuning_case_ids"]) & {c.case_id for c in cases} or set(
        selection["tuning_family_ids"]
    ) & {c.idea_family_id for c in cases}:
        raise ValueError("Tuning and holdout overlap by case or idea family")
    if set(selection["tuning_idea_ids"]) & {c.request.idea_id for c in cases}:
        raise ValueError("Tuning and holdout overlap by idea ID")
    result = evaluate_cases(cases, VerdictSettings.model_validate(selection["settings"]))
    return {
        "result_kind": "SYNTHETIC_TOOLING_TEST"
        if fixture_only
        else "HUMAN_LABELLED_ENGINE_HOLDOUT",
        "selected_id": selection["selected_id"],
        "metrics": result,
        "selection_sha256": hashlib.sha256(
            json.dumps(selection, sort_keys=True).encode()
        ).hexdigest(),
        "warning": "Holdout reports must not be fed back into tuning. A rerun is not a new untouched holdout.",
    }
