import json
from fractions import Fraction
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from contracts.models import Abstention
from contracts.verdict import VerdictRequest
from services.verdict.src.configuration import load_settings
from services.verdict.src.engine import (
    ORDER,
    adjusted_scores,
    classify,
    confidence,
    evaluate,
    rebalance,
    score_label,
)
from services.verdict.src.examples import example_request
from services.verdict.src.main import app
from services.verdict.src.whatif import candidate, options, rank, search


def config():
    return load_settings().configs["portfolio"]


def changed(*, scores=None, confidences=None, facts=None, profile=None, source_count=3):
    raw = example_request(source_count).model_dump(mode="json")
    if scores is not None:
        for record, value in zip(raw["scores"], scores):
            record["score"] = value
    if confidences is not None:
        for record, value in zip(raw["scores"], confidences):
            record["confidence"] = value
    if profile:
        raw["profile"].update(profile)
        p = raw["profile"]
        raw["facts"]["available_hours"] = (
            p["hours_per_week"] * p["weeks_available"] * p["team_size"]
        )
    if facts:
        raw["facts"].update(facts)
    return VerdictRequest.model_validate(raw)


@pytest.mark.parametrize("count,label", [(2, "INSUFFICIENT_EVIDENCE"), (3, "GO")])
def test_evidence_source_boundary(count, label):
    assert classify(changed(source_count=count), config()).verdict == label


def test_platform_boundary_unused_evidence_and_correlated_copies():
    raw = example_request().model_dump(mode="json")
    for e in raw["evidence"]:
        e["source"] = "github"
    raw["facts"].update(platforms=["github"], platform_count=1)
    assert classify(VerdictRequest.model_validate(raw), config()).verdict == "INSUFFICIENT_EVIDENCE"
    raw = example_request().model_dump(mode="json")
    extra = {
        **raw["evidence"][0],
        "evidence_id": "unused#x",
        "card_id": "unused",
        "chunk_id": "x",
        "provenance_group": "extra",
    }
    raw["evidence"].append(extra)
    assert VerdictRequest.model_validate(raw).facts.independent_sources == 3
    for e in raw["evidence"]:
        e["provenance_group"] = "copied-announcement"
    raw["facts"].update(provenance_groups=["copied-announcement"], independent_sources=1)
    assert classify(VerdictRequest.model_validate(raw), config()).verdict == "INSUFFICIENT_EVIDENCE"


def test_one_card_chunks_count_as_one_and_inconsistent_card_identity_rejected():
    raw = example_request().model_dump(mode="json")
    for i, e in enumerate(raw["evidence"]):
        e.update(
            card_id="one-card",
            chunk_id=str(i),
            evidence_id=f"one-card#{i}",
            source="github",
            provenance_group="one-owner",
        )
    ids = [e["evidence_id"] for e in raw["evidence"]]
    for score in raw["scores"]:
        score["evidence_ids"] = ids
    raw["facts"].update(
        evidence_ids=ids,
        provenance_groups=["one-owner"],
        independent_sources=1,
        platforms=["github"],
        platform_count=1,
    )
    assert classify(VerdictRequest.model_validate(raw), config()).verdict == "INSUFFICIENT_EVIDENCE"
    raw["evidence"][1]["provenance_group"] = "pretend-second-source"
    with pytest.raises(ValidationError):
        VerdictRequest.model_validate(raw)


@pytest.mark.parametrize("effort,expected", [(79.99, "GO"), (80, "GO"), (80.01, "NO-GO")])
def test_effort_capacity_boundary(effort, expected):
    assert classify(changed(facts={"estimated_effort_hours": effort}), config()).verdict == expected


def test_ordered_gate_precedence_and_named_reasons():
    result = classify(
        changed(
            source_count=2, facts={"estimated_effort_hours": 100, "risk_blocker": "Privacy law"}
        ),
        config(),
    )
    assert result.verdict == "INSUFFICIENT_EVIDENCE"
    assert result.gates["feasibility"].status == "NOT_EVALUATED"
    result = classify(
        changed(facts={"estimated_effort_hours": 100, "risk_blocker": "Privacy law"}), config()
    )
    assert "20 hours" in result.reason and result.gates["risk"].status == "NOT_EVALUATED"
    result = classify(
        changed(facts={"risk_blocker": "Collecting private student records"}), config()
    )
    assert result.verdict == "NO-GO" and "private student" in result.reason


@pytest.mark.parametrize("score,label", [(2.99, "NO-GO"), (3, "GO")])
def test_duplicate_differentiation_boundary(score, label):
    request = changed(
        scores=[3.5, 2, score, 4, 3.5, 4.5],
        facts={
            "same_user_core_features": True,
            "duplicate_product_id": "existing-123",
            "duplicate_product_name": "Existing Planner",
        },
    )
    result = classify(request, config())
    assert result.verdict == label
    if label == "NO-GO":
        assert "existing-123" in result.reason and "Existing Planner" in result.reason


@pytest.mark.parametrize(
    "total,label", [(49.99, "NO-GO"), (50, "PIVOT"), (69.99, "PIVOT"), (70, "GO")]
)
def test_weighted_threshold_boundaries(total, label):
    request = changed(scores=[total / 20] * 6)
    result = classify(request, config())
    assert result.verdict == label
    assert result.score is not None
    assert float(result.score) == pytest.approx(total)


@pytest.mark.parametrize("floor,label", [(1.49, "PIVOT"), (1.5, "GO")])
def test_first_five_floor_boundary(floor, label):
    assert classify(changed(scores=[floor, 5, 5, 5, 5, 5]), config()).verdict == label


def test_learning_excluded_from_floor_and_low_score_no_go_precedes_floor():
    assert classify(changed(scores=[5, 5, 5, 5, 5, 0]), config()).verdict == "GO"
    assert classify(changed(scores=[0.1] * 6), config()).verdict == "NO-GO"


def test_confidence_exact_threshold_and_source_boost():
    scores = {d: Fraction(4) for d in ORDER}
    assert (
        score_label(Fraction(80), Fraction(".499999"), scores, config())[0]
        == "INSUFFICIENT_EVIDENCE"
    )
    assert score_label(Fraction(80), Fraction(".5"), scores, config())[0] == "GO"
    assert score_label(Fraction(80), Fraction(".500001"), scores, config())[0] == "GO"
    assert (
        confidence([Fraction(".8")] * 6, 5)
        == confidence([Fraction(".8")] * 6, 10)
        == Fraction(".86")
    )
    assert classify(changed(confidences=[0] * 6), config()).verdict == "INSUFFICIENT_EVIDENCE"


def test_missing_scores_abstain_and_missing_gate_facts_do_not_pass():
    raw = example_request().model_dump(mode="json")
    raw["scores"] = raw["scores"][:-1]
    result = evaluate(VerdictRequest.model_validate(raw), config())
    assert result.verdict == "INSUFFICIENT_EVIDENCE" and len(result.scores) == 6
    assert isinstance(result.scores[-1], Abstention)
    assert result.scores[-1].status == "ABSTAINED"
    for facts in (
        {"estimated_effort_hours": None},
        {"same_user_core_features": None},
        {"same_user_core_features": True},
    ):
        assert classify(changed(facts=facts), config()).verdict == "INSUFFICIENT_EVIDENCE"


@pytest.mark.parametrize(
    "mutation",
    [
        "missing_evidence",
        "snapshot",
        "counts",
        "capacity",
        "duplicate_dimension",
        "prompt",
        "model_manifest",
        "version",
        "llm_verdict",
    ],
)
def test_inconsistent_input_is_rejected(mutation):
    raw = example_request().model_dump(mode="json")
    if mutation == "missing_evidence":
        raw["scores"][0]["evidence_ids"] = ["absent#chunk"]
    elif mutation == "snapshot":
        raw["evidence"][0]["snapshot_version"] = "another-snapshot"
    elif mutation == "counts":
        raw["facts"]["provenance_groups"] = ["a", "b", "c"]
    elif mutation == "capacity":
        raw["facts"]["available_hours"] = 160
    elif mutation == "duplicate_dimension":
        raw["scores"][0]["dimension"] = "competition"
    elif mutation == "prompt":
        raw["scores"][0]["prompt_version"] = "unknown"
    elif mutation == "model_manifest":
        raw["versions"]["model"] = "pretend-fine-tuned-model"
    elif mutation == "version":
        raw["versions"]["profile"] = "99"
    else:
        raw["verdict"] = "GO"
    with pytest.raises(ValidationError):
        VerdictRequest.model_validate(raw)


def test_sensitivity_worked_example_and_full_stability_not_assumed():
    request = example_request()
    result = evaluate(request, config())
    assert result.score == 70.5 and result.verdict == "GO" and result.stability == "BORDERLINE"
    assert len(result.model_dump()["sensitivity"]["scenarios"]) == 14
    scenario = next(
        s
        for s in result.model_dump()["sensitivity"]["scenarios"]
        if s["id"] == "weight:feasibility:minus20"
    )
    assert scenario["score"] == pytest.approx(69.8666666667)
    assert scenario["flipped"] is True
    improved = evaluate(changed(scores=[3.5, 3, 3, 4, 3.5, 4.5]), config())
    assert improved.score == 73.5
    scenario = next(
        s
        for s in improved.model_dump()["sensitivity"]["scenarios"]
        if s["id"] == "weight:feasibility:minus20"
    )
    assert scenario["score"] == pytest.approx(73.0666666667)
    assert improved.stability == "BORDERLINE"  # Least-confident feasibility minus1 still flips.
    assert evaluate(changed(scores=[5] * 6), config()).stability == "STABLE"


def test_sensitivity_tie_order_clamps_and_duplicate_gate_recomputed():
    result = evaluate(changed(confidences=[0.8] * 6), config())
    assert result.model_dump()["sensitivity"]["least_confident_dimension"] == "demand_pain"
    request = changed(
        scores=[5, 5, 3, 5, 5, 5],
        confidences=[0.8, 0.8, 0.6, 0.8, 0.8, 0.8],
        facts={
            "same_user_core_features": True,
            "duplicate_product_id": "p",
            "duplicate_product_name": "Planner",
        },
    )
    result = evaluate(request, config())
    scenario = next(
        s
        for s in result.model_dump()["sensitivity"]["scenarios"]
        if s["id"] == "score:differentiation:minus1"
    )
    assert scenario["verdict"] == "NO-GO" and scenario["flipped"] is True
    result = evaluate(
        changed(scores=[0, 5, 5, 5, 5, 5], confidences=[0.6, 0.8, 0.8, 0.8, 0.8, 0.8]), config()
    )
    detail = next(
        s
        for s in result.model_dump()["sensitivity"]["scenario_details"]
        if s["id"] == "score:demand_pain:minus1"
    )
    assert detail["score_exact"] == "0"


def test_zero_and_full_weights_redistribute_exactly():
    weights = {d: Fraction(100 if i == 0 else 0) for i, d in enumerate(ORDER)}
    down = rebalance(weights, "demand_pain", Fraction(4, 5))
    assert down["demand_pain"] == 80 and all(down[d] == 4 for d in ORDER[1:])
    assert sum(down.values()) == 100
    assert rebalance(weights, "demand_pain", Fraction(6, 5)) == weights
    assert rebalance(weights, "learning", Fraction(6, 5)) == weights


def test_challenge_support_cap_deduplication_confidence_and_replay():
    raw = example_request().model_dump(mode="json")
    objection = dict(
        id="o1",
        dimension="competition",
        supported=True,
        evidence_ids=[raw["evidence"][0]["evidence_id"]],
        reason="Synthetic supported objection",
    )
    raw["challenge"] = {
        "assessment_id": "assessment-1",
        "objections": [
            objection,
            objection,
            {**objection, "id": "o2"},
            {**objection, "id": "o3"},
            {**objection, "id": "unsupported", "supported": False},
        ],
    }
    request = VerdictRequest.model_validate(raw)
    first = evaluate(request, config())
    assert evaluate(request, config()) == first
    _, _, exact = adjusted_scores(request)
    assert exact["competition"] == (Fraction(1), Fraction(".5"))
    assert len(first.model_dump()["challenge_audit"]["accepted_ids"]) == 3
    assert first.model_dump()["challenge_audit"]["dimensions"]["competition"]["original_score"] == 2
    raw["challenge"]["objections"][1] = {**objection, "dimension": "risk"}
    with pytest.raises(ValidationError):
        VerdictRequest.model_validate(raw)


def test_challenge_clamps_and_unsupported_does_nothing():
    raw = changed(scores=[0.1] * 6, confidences=[0.05] * 6).model_dump(mode="json")
    raw["challenge"] = {
        "assessment_id": "x",
        "objections": [
            dict(
                id="o",
                dimension="demand_pain",
                supported=True,
                evidence_ids=[raw["evidence"][0]["evidence_id"]],
                reason="test",
            )
        ],
    }
    _, _, exact = adjusted_scores(VerdictRequest.model_validate(raw))
    assert exact["demand_pain"] == (0, 0)
    raw["challenge"]["objections"][0]["supported"] = False
    _, _, exact = adjusted_scores(VerdictRequest.model_validate(raw))
    assert exact["demand_pain"] == (Fraction(".1"), Fraction(".05"))


def test_order_and_repeated_assessment_are_deterministic_and_inputs_not_mutated():
    request = example_request()
    saved = request.model_dump_json()
    expected = evaluate(request, config()).model_dump_json()
    assert evaluate(request, config()).model_dump_json() == expected
    raw = request.model_dump(mode="json")
    raw["scores"].reverse()
    raw["evidence"].reverse()
    assert evaluate(VerdictRequest.model_validate(raw), config()).model_dump_json() == expected
    assert request.model_dump_json() == saved


def test_whatif_minimality_against_all_single_field_candidates():
    rules = load_settings()
    request = changed(scores=[3, 3, 3, 3, 3, 3])
    result = search(request, config(), rules.whatif)
    assert result.status == "FOUND" and result.minimum_in_declared_space
    assert [(c.field, c.before, c.after) for c in result.changes] == [("feasibility", 3, 5)]
    assert result.projected is not None
    assert result.projected.verdict == "GO" and result.requires_rescoring
    found = []
    for group in options(request, rules.whatif):
        for option in group:
            proposal, overrides = candidate(request, (option,))
            if classify(proposal, config(), score_overrides=overrides).verdict == "GO":
                found.append((option,))
    expected = min(found, key=rank)
    assert [(c.field, c.after) for c in result.changes] == [
        (c.field, float(c.after)) for c in expected
    ]


def test_whatif_profile_scope_and_blocked_or_impossible_cases():
    rules = load_settings()
    result = search(changed(facts={"estimated_effort_hours": 100}), config(), rules.whatif)
    assert result.status == "FOUND" and result.changes[0].kind in ("profile", "scope")
    assert search(changed(source_count=2), config(), rules.whatif).status == "BLOCKED"
    assert (
        search(
            changed(facts={"risk_blocker": "Named legal blocker"}), config(), rules.whatif
        ).status
        == "BLOCKED"
    )
    assert search(changed(scores=[0] * 6), config(), rules.whatif).status == "NO_SOLUTION"
    assert search(example_request(), config(), rules.whatif).status == "ALREADY_GO"


def test_whatif_two_floor_breaches_need_two_halfpoint_changes():
    result = search(changed(scores=[1, 1, 5, 5, 5, 5]), config(), load_settings().whatif)
    assert result.status == "FOUND"
    assert [(c.field, c.before, c.after) for c in result.changes] == [
        ("demand_pain", 1, 1.5),
        ("competition", 1, 1.5),
    ]
    assert result.projected is not None and result.projected.score == 79
    assert sum(c.normalized_cost for c in result.changes) == 0.2


def test_blank_named_gate_facts_are_rejected():
    raw = example_request().model_dump(mode="json")
    for name in ("risk_blocker", "duplicate_product_id", "duplicate_product_name"):
        bad = {**raw, "facts": {**raw["facts"], name: "  "}}
        with pytest.raises(ValidationError):
            VerdictRequest.model_validate(bad)


def test_low_confidence_remains_abstention_and_threshold_uses_unrounded_input():
    request = changed(scores=[3.4999999999999996] * 6)
    assert classify(request, config()).verdict == "PIVOT"
    # Weight perturbations cannot alter confidence; low confidence remains abstention.
    result = evaluate(changed(confidences=[0.1] * 6), config())
    assert result.verdict == "INSUFFICIENT_EVIDENCE"
    assert all(
        s["verdict"] == "INSUFFICIENT_EVIDENCE"
        for s in result.model_dump()["sensitivity"]["scenarios"]
    )


def test_http_config_validation_abstention_and_unready_rules(monkeypatch):
    with TestClient(app) as client:
        assert client.get("/config").status_code == 200
        result = client.post("/verdict", json=example_request().model_dump(mode="json"))
        assert result.status_code == 200 and result.json()["score"] == 70.5
        assert (
            client.post("/whatif", json=changed(source_count=2).model_dump(mode="json")).json()[
                "status"
            ]
            == "BLOCKED"
        )
        raw = example_request().model_dump(mode="json")
        raw["versions"]["config"] = "stale"
        assert client.post("/verdict", json=raw).status_code == 409
        assert client.post("/verdict", json={"verdict": "GO"}).status_code == 422
        monkeypatch.setenv("VERDICT_CONFIG_PATH", "not-present-rules.json")
        assert client.get("/health").status_code == 200
        assert client.get("/ready").status_code == 503
        assert client.get("/config").status_code == 503


def test_config_presets_schema_and_packaged_k8s_rules_match():
    rules = load_settings()
    assert [rules.configs["startup"].weights[d] for d in ORDER] == [25, 20, 20, 15, 15, 5]
    assert (
        Path("services/verdict/config/verdict.json").read_bytes()
        == Path("k8s/base/verdict-rules.json").read_bytes()
    )
    raw = json.loads(Path("services/verdict/config/verdict.json").read_text())
    raw["configs"]["portfolio"]["weights"]["learning"] = 21
    with pytest.raises(ValidationError):
        type(rules).model_validate(raw)
