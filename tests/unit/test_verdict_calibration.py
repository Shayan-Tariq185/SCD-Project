import json
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

from eval.verdict.__main__ import main
from eval.verdict.calibration import evaluate_cases, holdout, propose, tune
from eval.verdict.dataset import Case, load_cases, validate_cases
from services.verdict.src.configuration import load_settings
from services.verdict.src.examples import example_request


def fixture_case(label="GO", split="tuning", identifier="a"):
    request = example_request().model_dump(mode="json")
    request["idea_id"] = "synthetic-" + identifier
    return Case.model_validate(
        dict(
            case_id="fixture-" + identifier,
            idea_family_id="family-" + identifier,
            split=split,
            provenance="synthetic_fixture",
            labels=[
                dict(reviewer=name, verdict=label, independently_authored=True)
                for name in ("fixture-reviewer-a", "fixture-reviewer-b")
            ],
            consensus=label,
            reconciliation_reason=None,
            scorer_training_excluded=True,
            request=request,
        )
    )


def test_confusion_counts_and_harmful_false_go():
    result = evaluate_cases(
        [fixture_case("GO"), fixture_case("NO-GO", identifier="b")], load_settings()
    )
    assert result["sample_size"] == 2 and result["agreement"] == 0.5
    assert result["harmful_human_no_go_system_go"] == 1
    assert result["confusion_matrix"]["NO-GO"]["GO"] == 1
    assert "not_end_to_end" in result["scope"]


def test_tuning_only_and_explicit_synthetic_provenance():
    with pytest.raises(ValueError, match="synthetic"):
        validate_cases([fixture_case()], "tuning")
    with pytest.raises(ValueError, match="split"):
        tune([fixture_case(split="holdout")], propose(load_settings()), "unit", fixture_only=True)
    validate_cases([fixture_case()], "tuning", fixture_only=True)


def test_labels_need_distinct_reviewers_disagreement_reason_and_training_exclusion():
    raw = fixture_case().model_dump(mode="json")
    raw["labels"][1]["reviewer"] = raw["labels"][0]["reviewer"]
    with pytest.raises(ValidationError):
        Case.model_validate(raw)
    raw = fixture_case().model_dump(mode="json")
    raw["labels"][1]["verdict"] = "PIVOT"
    with pytest.raises(ValidationError):
        Case.model_validate(raw)
    raw["reconciliation_reason"] = "Synthetic unit test reconciliation, not a real human judgement"
    Case.model_validate(raw)
    raw["scorer_training_excluded"] = False
    with pytest.raises(ValidationError):
        Case.model_validate(raw)


def test_grid_is_bounded_valid_and_baseline_wins_ties():
    grid = propose(load_settings())
    assert len(grid) == 13 and grid[0]["id"] == "baseline"
    selected = tune([fixture_case()], grid, "fixture-sha", fixture_only=True)
    assert selected["selected_id"] == "baseline"
    assert selected["holdout_used_for_selection"] is False
    assert selected["result_kind"] == "SYNTHETIC_TOOLING_TEST"


def test_tune_improves_fixture_but_not_claimed_as_measured_human_accuracy():
    selected = tune(
        [fixture_case("PIVOT")], propose(load_settings()), "fixture-sha", fixture_only=True
    )
    assert selected["baseline"]["agreement"] == 0 and selected["tuned"]["agreement"] == 1
    assert selected["selected_id"] == "T_go-75"
    assert selected["result_kind"] == "SYNTHETIC_TOOLING_TEST"


@pytest.mark.parametrize("overlap", ["case", "family", "idea"])
def test_holdout_rejects_any_training_selection_overlap(overlap):
    selected = tune([fixture_case()], propose(load_settings()), "fixture-sha", fixture_only=True)
    raw = fixture_case(split="holdout", identifier="b").model_dump(mode="json")
    if overlap == "case":
        raw["case_id"] = "fixture-a"
    elif overlap == "family":
        raw["idea_family_id"] = "family-a"
    else:
        raw["request"]["idea_id"] = "synthetic-a"
    with pytest.raises(ValueError, match="overlap"):
        holdout([Case.model_validate(raw)], selected, fixture_only=True)


def test_disjoint_holdout_uses_frozen_selection_and_is_labelled():
    selected = tune([fixture_case()], propose(load_settings()), "fixture-sha", fixture_only=True)
    result = holdout([fixture_case(split="holdout", identifier="b")], selected, fixture_only=True)
    assert result["selected_id"] == "baseline" and result["metrics"]["sample_size"] == 1
    assert result["result_kind"] == "SYNTHETIC_TOOLING_TEST"


def test_jsonl_validation_digest_and_no_output_overwrite(tmp_path, monkeypatch):
    path = tmp_path / "fixture.jsonl"
    path.write_text(fixture_case().model_dump_json() + "\n")
    rows, digest = load_cases(path, "tuning", fixture_only=True)
    assert len(rows) == 1 and len(digest) == 64
    output = tmp_path / "report.json"
    args = [
        "verdict-eval",
        "evaluate",
        "--cases",
        str(path),
        "--fixture-only",
        "--output",
        str(output),
    ]
    monkeypatch.setattr(sys, "argv", args)
    main()
    assert json.loads(output.read_text())["result_kind"] == "SYNTHETIC_TOOLING_TEST"
    with pytest.raises(SystemExit):
        main()


def test_packaged_rules_and_configmap_copies_are_identical():
    assert (
        Path("services/verdict/config/verdict.json").read_bytes()
        == Path("k8s/base/verdict-rules.json").read_bytes()
    )
