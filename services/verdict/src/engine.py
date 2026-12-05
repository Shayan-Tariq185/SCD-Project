"""Pure M11 decisions. Exact rational arithmetic; no IO, LLM, or mutable run state."""

import hashlib
import json
from dataclasses import dataclass
from fractions import Fraction
from typing import Literal, cast

from contracts.models import (
    DIMENSIONS,
    Abstention,
    Config,
    Dimension,
    DimensionScore,
    GateResult,
    SensitivityScenario,
    VerdictLabel,
)
from contracts.verdict import EngineVerdict, VerdictRequest

ORDER = cast(tuple[Dimension, ...], DIMENSIONS)
ENGINE_VERSION = "m11-v1"
RationalWeights = dict[Dimension, Fraction]
GateName = Literal["evidence", "feasibility", "risk", "duplicate"]
GATE_ORDER: tuple[GateName, ...] = ("evidence", "feasibility", "risk", "duplicate")


def number(value: int | float | str | Fraction) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(str(value))


def capacity(request: VerdictRequest) -> Fraction:
    p = request.profile
    return number(p.hours_per_week) * p.weeks_available * p.team_size


def aggregate(scores: dict[Dimension, Fraction], weights: RationalWeights) -> Fraction:
    if (
        set(weights) != set(ORDER)
        or sum(weights.values()) != 100
        or any(w < 0 for w in weights.values())
    ):
        raise ValueError("Six nonnegative weights summing exactly to100 required")
    return sum((weights[d] * scores[d] for d in ORDER), Fraction(0)) / 5


def confidence(values: list[Fraction], source_count: int) -> Fraction:
    if len(values) != 6:
        raise ValueError("Six confidences required")
    return Fraction(7, 10) * sum(values) / 6 + Fraction(3, 10) * min(
        Fraction(1), Fraction(source_count, 5)
    )


def score_label(
    total: Fraction, conf: Fraction, scores: dict[Dimension, Fraction], config: Config
) -> tuple[VerdictLabel, str]:
    if conf < number(config.confidence_threshold):
        return "INSUFFICIENT_EVIDENCE", "Aggregate confidence is below the configured threshold"
    if total < number(config.thresholds.T_no):
        return "NO-GO", "Weighted score is below T_no"
    breaches = [d for d in ORDER[:5] if scores[d] < number(config.thresholds.floor)]
    if total >= number(config.thresholds.T_go) and not breaches:
        return "GO", "All gates, confidence, score threshold and first-five floor pass"
    return "PIVOT", (
        "First-five floor breached: " + ", ".join(breaches)
        if breaches
        else "Weighted score is between T_no and T_go"
    )


def adjusted_scores(
    request: VerdictRequest,
) -> tuple[
    list[DimensionScore | Abstention], dict[str, object], dict[Dimension, tuple[Fraction, Fraction]]
]:
    original = {s.dimension: s for s in request.scores}
    records: list[DimensionScore | Abstention] = []
    audit: dict[str, object] = {}
    exact: dict[Dimension, tuple[Fraction, Fraction]] = {}
    unique = {o.id: o for o in request.challenge.objections} if request.challenge else {}
    if request.challenge:
        canonical = [original[d].model_dump(mode="json") for d in ORDER if d in original]
        audit = {
            "assessment_id": request.challenge.assessment_id,
            "baseline_sha256": hashlib.sha256(
                json.dumps(canonical, sort_keys=True).encode()
            ).hexdigest(),
            "accepted_ids": sorted(k for k, o in unique.items() if o.supported),
            "unsupported_ids": sorted(k for k, o in unique.items() if not o.supported),
            "dimensions": {},
        }
    dimensions_audit: dict[str, object] = {}
    for dimension in ORDER:
        record = original.get(dimension)
        if record is None:
            record = Abstention(
                dimension=dimension,
                status="ABSTAINED",
                reason="Required dimension missing",
                missing=[dimension],
                evidence_ids=[],
                versions=request.versions,
            )
        elif isinstance(record, Abstention):
            record = record.model_copy(update={"versions": request.versions})
        if isinstance(record, DimensionScore):
            accepted = sorted(
                o.id for o in unique.values() if o.supported and o.dimension == dimension
            )
            reduction = min(Fraction(1), Fraction(len(accepted), 2))
            score = max(Fraction(0), number(record.score) - reduction)
            conf = max(Fraction(0), number(record.confidence) - Fraction(len(accepted), 10))
            exact[dimension] = (score, conf)
            if accepted:
                dimensions_audit[dimension] = {
                    "objection_ids": accepted,
                    "original_score": record.score,
                    "adjusted_score": float(score),
                    "original_confidence": record.confidence,
                    "adjusted_confidence": float(conf),
                    "score_reduction_cap": 1.0,
                }
                record = record.model_copy(
                    update={"score": float(score), "confidence": float(conf)}
                )
        records.append(record)
    if request.challenge:
        audit["dimensions"] = dimensions_audit
    return records, audit, exact


@dataclass(frozen=True)
class Decision:
    verdict: VerdictLabel
    reason: str
    score: Fraction | None
    confidence: Fraction | None
    gates: dict[GateName, GateResult]
    records: list[DimensionScore | Abstention]
    weakest: Dimension | None
    audit: dict[str, object]


def classify(
    request: VerdictRequest,
    config: Config,
    *,
    weights: RationalWeights | None = None,
    score_overrides: dict[Dimension, Fraction] | None = None,
) -> Decision:
    if config.goal != request.profile.goal or config.version != request.versions.config:
        raise ValueError("Config/profile goal or config version mismatch")
    if request.versions.engine != ENGINE_VERSION:
        raise ValueError("Engine version mismatch")
    active_weights = (
        weights if weights is not None else {d: number(config.weights[d]) for d in ORDER}
    )
    if sum(active_weights.values()) != 100 or any(w < 0 for w in active_weights.values()):
        raise ValueError("Weights must sum exactly to100")
    records, audit, exact = adjusted_scores(request)
    for i, record in enumerate(records):
        if (
            isinstance(record, DimensionScore)
            and score_overrides
            and record.dimension in score_overrides
        ):
            records[i] = record.model_copy(
                update={"score": float(score_overrides[record.dimension])}
            )
            exact[record.dimension] = (
                score_overrides[record.dimension],
                exact[record.dimension][1],
            )
    scored = {r.dimension: r for r in records if isinstance(r, DimensionScore)}
    values = {d: pair[0] for d, pair in exact.items()}
    weakest = min(ORDER, key=lambda d: (values[d], ORDER.index(d))) if len(scored) == 6 else None
    gates: dict[GateName, GateResult] = {
        name: GateResult(
            status="NOT_EVALUATED",
            reason="Earlier gate or missing input stops evaluation",
            evidence_ids=[],
        )
        for name in GATE_ORDER
    }
    citations = sorted(set(request.facts.evidence_ids))

    def gate(name: GateName, status: str, reason: str):
        gates[name] = GateResult.model_validate(
            {"status": status, "reason": reason, "evidence_ids": citations}
        )

    def stop(label: VerdictLabel, reason: str, total=None, conf=None):
        return Decision(label, reason, total, conf, gates, records, weakest, audit)

    facts = request.facts
    if facts.independent_sources < 3 or facts.platform_count < 2:
        gate(
            "evidence",
            "FAIL",
            f"Need 3 independent sources / 2 platforms; got {facts.independent_sources}/{facts.platform_count}",
        )
        return stop("INSUFFICIENT_EVIDENCE", gates["evidence"].reason)
    gate("evidence", "PASS", "At least 3 distinct referenced provenance groups across 2 platforms")
    if len(scored) != 6:
        return stop(
            "INSUFFICIENT_EVIDENCE",
            "Six evidence-backed dimensions required; missing/abstained scores",
        )
    if facts.estimated_effort_hours is None or not citations:
        gate("feasibility", "UNKNOWN", "Evidence-linked total effort estimate is required")
        return stop("INSUFFICIENT_EVIDENCE", gates["feasibility"].reason)
    gap = number(facts.estimated_effort_hours) - capacity(request)
    if gap > 0:
        gate(
            "feasibility",
            "FAIL",
            f"Effort exceeds total person-hour capacity by {float(gap):g} hours",
        )
        return stop("NO-GO", gates["feasibility"].reason)
    gate("feasibility", "PASS", "Estimated total effort fits total person-hour capacity")
    if facts.risk_blocker:
        gate("risk", "FAIL", "Named blocker: " + facts.risk_blocker)
        return stop("NO-GO", gates["risk"].reason)
    gate("risk", "PASS", "No named legal/safety blocker supplied by the trusted assessment")
    if facts.same_user_core_features is None:
        gate("duplicate", "UNKNOWN", "Same-user/core-feature comparison is missing")
        return stop("INSUFFICIENT_EVIDENCE", gates["duplicate"].reason)
    if facts.same_user_core_features:
        if not facts.duplicate_product_id or not facts.duplicate_product_name:
            gate("duplicate", "UNKNOWN", "Duplicate comparison requires actual product ID and name")
            return stop("INSUFFICIENT_EVIDENCE", gates["duplicate"].reason)
        if values["differentiation"] < 3:
            gate(
                "duplicate",
                "FAIL",
                f"Same core product/user: {facts.duplicate_product_name} ({facts.duplicate_product_id}); differentiation below 3",
            )
            return stop("NO-GO", gates["duplicate"].reason)
    gate("duplicate", "PASS", "No same-user clone, or differentiation meets the 3-point exception")
    total = aggregate(values, active_weights)
    conf = confidence([exact[d][1] for d in ORDER], facts.independent_sources)
    label, reason = score_label(total, conf, values, config)
    if label == "PIVOT" and weakest:
        reason += "; weakest dimension: " + weakest
    return stop(label, reason, total, conf)


def rebalance(
    weights: RationalWeights, dimension: Dimension, multiplier: Fraction
) -> RationalWeights:
    target = min(Fraction(100), max(Fraction(0), weights[dimension] * multiplier))
    other = 100 - weights[dimension]
    result = {dimension: target}
    for d in ORDER:
        if d != dimension:
            result[d] = weights[d] * (100 - target) / other if other else (100 - target) / 5
    return result


def evaluate(
    request: VerdictRequest,
    config: Config,
    *,
    score_overrides: dict[Dimension, Fraction] | None = None,
) -> EngineVerdict:
    baseline = classify(request, config, score_overrides=score_overrides)
    weights = {d: number(config.weights[d]) for d in ORDER}
    scenarios: list[SensitivityScenario] = []
    detail: list[dict[str, object]] = []
    for dimension in ORDER:
        for label, multiplier in (("minus20", Fraction(4, 5)), ("plus20", Fraction(6, 5))):
            variant = rebalance(weights, dimension, multiplier)
            decision = classify(request, config, weights=variant, score_overrides=score_overrides)
            identifier = f"weight:{dimension}:{label}"
            scenarios.append(
                SensitivityScenario(
                    id=identifier,
                    change="Relative weight change; proportional redistribution, target clipped 0..100",
                    verdict=decision.verdict,
                    score=float(decision.score) if decision.score is not None else None,
                    flipped=decision.verdict != baseline.verdict,
                    reason=decision.reason,
                )
            )
            detail.append(
                {
                    "id": identifier,
                    "weights_exact": {d: str(variant[d]) for d in ORDER},
                    "score_exact": str(decision.score) if decision.score is not None else None,
                }
            )
    scored = {s.dimension: s for s in baseline.records if isinstance(s, DimensionScore)}
    _, _, exact = adjusted_scores(request)
    least = min(scored, key=lambda d: (exact[d][1], ORDER.index(d))) if scored else ORDER[0]
    for label, delta in (("minus1", -1), ("plus1", 1)):
        current = (score_overrides or {}).get(least, exact[least][0]) if scored else Fraction(0)
        value = min(Fraction(5), max(Fraction(0), current + delta))
        decision = classify(
            request, config, score_overrides={**(score_overrides or {}), least: value}
        )
        identifier = f"score:{least}:{label}"
        scenarios.append(
            SensitivityScenario(
                id=identifier,
                change=f"Least-confident score{delta:+d}, clamped 0..5; fixed dimension tie order",
                verdict=decision.verdict,
                score=float(decision.score) if decision.score is not None else None,
                flipped=decision.verdict != baseline.verdict,
                reason=decision.reason,
            )
        )
        detail.append({"id": identifier, "applicable": bool(scored), "score_exact": str(value)})
    return EngineVerdict(
        idea_id=request.idea_id,
        version=request.version,
        run_id=request.run_id,
        verdict=baseline.verdict,
        stability="BORDERLINE" if any(s.flipped for s in scenarios) else "STABLE",
        score=float(baseline.score) if baseline.score is not None else None,
        confidence=float(baseline.confidence) if baseline.confidence is not None else None,
        gates=baseline.gates,
        weights=config.weights,
        thresholds=config.thresholds,
        scores=baseline.records,
        weakest_dimension=baseline.weakest,
        what_would_make_go=[],
        sensitivity={
            "version": config.sensitivity_version,
            "scenarios": [s.model_dump() for s in scenarios],
            "least_confident_dimension": least,
            "arithmetic": "exact rational from decimal input strings",
            "score_exact": str(baseline.score) if baseline.score is not None else None,
            "confidence_exact": str(baseline.confidence)
            if baseline.confidence is not None
            else None,
            "scenario_details": detail,
        },
        versions=request.versions,
        reason=baseline.reason,
        challenge_audit=baseline.audit,
    )
