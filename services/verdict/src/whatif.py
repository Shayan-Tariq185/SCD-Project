"""Exhaustive bounded search; claims minimality only within the declared grid."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from typing import Any, cast

from contracts.models import Config, Dimension
from contracts.verdict import VerdictRequest, WhatIfChange, WhatIfPolicy, WhatIfResult

from .engine import ORDER, adjusted_scores, classify, evaluate, number

FIELDS = (*ORDER, "hours_per_week", "weeks_available", "team_size", "estimated_effort_hours")


@dataclass(frozen=True)
class Option:
    field: str
    kind: str
    before: Fraction
    after: Fraction
    cost: Fraction


def options(request: VerdictRequest, policy: WhatIfPolicy) -> list[list[Option]]:
    _, _, exact = adjusted_scores(request)
    groups: list[list[Option]] = []
    for dimension in ORDER:
        if dimension not in exact:
            continue
        original = exact[dimension][0]
        values = {min(Fraction(5), original + Fraction(step, 2)) for step in range(1, 11)}
        groups.append(
            [
                Option(dimension, "provisional_score", original, v, (v - original) / 5)
                for v in sorted(values)
                if v > original
            ]
        )
    for field, additions, maximum in (
        ("hours_per_week", policy.hours_add, 168),
        ("weeks_available", policy.weeks_add, 520),
        ("team_size", policy.team_add, 100),
    ):
        original = number(getattr(request.profile, field))
        profile_values = sorted({original + a for a in additions if original + a <= maximum})
        groups.append(
            [
                Option(field, "profile", original, value, (value - original) / maximum)
                for value in profile_values
            ]
        )
    if request.facts.estimated_effort_hours is not None:
        original = number(request.facts.estimated_effort_hours)
        groups.append(
            [
                Option("estimated_effort_hours", "scope", original, original * factor, 1 - factor)
                for factor in sorted({number(v) for v in policy.scope_effort_factors})
                if original > 0
            ]
        )
    return [g for g in groups if g]


def candidate(
    request: VerdictRequest, changes: tuple[Option, ...]
) -> tuple[VerdictRequest, dict[Dimension, Fraction]]:
    profile = request.profile.model_copy(deep=True)
    facts = request.facts.model_copy(deep=True)
    scores: dict[Dimension, Fraction] = {}
    for change in changes:
        if change.kind == "provisional_score":
            scores[cast(Dimension, change.field)] = change.after
        elif change.kind == "profile":
            value = float(change.after) if change.field == "hours_per_week" else int(change.after)
            setattr(profile, change.field, value)
        else:
            facts.estimated_effort_hours = float(change.after)
    facts.available_hours = float(
        number(profile.hours_per_week) * profile.weeks_available * profile.team_size
    )
    return request.model_copy(update={"profile": profile, "facts": facts}), scores


def rank(changes: tuple[Option, ...]):
    return (
        len(changes),
        sum((c.cost for c in changes), Fraction(0)),
        tuple(FIELDS.index(c.field) for c in changes),
        tuple(c.after for c in changes),
    )


def search(request: VerdictRequest, config: Config, policy: WhatIfPolicy) -> WhatIfResult:
    baseline = evaluate(request, config)
    common: dict[str, Any] = dict(
        baseline=baseline,
        search_version=policy.version,
        max_changed_fields=policy.max_changed_fields,
    )
    if baseline.verdict == "GO":
        return WhatIfResult(
            status="ALREADY_GO",
            projected=baseline,
            changes=[],
            evaluated_candidates=0,
            candidate_count=0,
            minimum_in_declared_space=True,
            reason="Baseline already GO; zero changes. GO does not necessarily mean STABLE.",
            **common,
        )
    if baseline.verdict == "INSUFFICIENT_EVIDENCE" or baseline.gates["risk"].status == "FAIL":
        return WhatIfResult(
            status="BLOCKED",
            projected=None,
            changes=[],
            evaluated_candidates=0,
            candidate_count=0,
            minimum_in_declared_space=False,
            reason="Missing evidence/scores/confidence or named risk needs actual new facts; score edits cannot fix it.",
            **common,
        )
    groups = options(request, policy)
    candidates: list[tuple[Option, ...]] = []
    for count in range(1, policy.max_changed_fields + 1):
        for selected in combinations(groups, count):
            candidates.extend(product(*selected))
    candidates.sort(key=rank)
    for count, changes in enumerate(candidates, 1):
        proposal, overrides = candidate(request, changes)
        if classify(proposal, config, score_overrides=overrides).verdict != "GO":
            continue
        projected = evaluate(proposal, config, score_overrides=overrides)
        return WhatIfResult(
            status="FOUND",
            projected=projected,
            changes=[
                WhatIfChange.model_validate(
                    dict(
                        field=c.field,
                        kind=c.kind,
                        before=float(c.before),
                        after=float(c.after),
                        normalized_cost=float(c.cost),
                    )
                )
                for c in changes
            ],
            evaluated_candidates=count,
            candidate_count=len(candidates),
            minimum_in_declared_space=True,
            reason="Minimum under (changed fields, sum normalized cost, fixed field order, new values). Provisional only: real changes require rescoring and an immutable new version.",
            **common,
        )
    return WhatIfResult(
        status="NO_SOLUTION",
        projected=None,
        changes=[],
        evaluated_candidates=len(candidates),
        candidate_count=len(candidates),
        minimum_in_declared_space=True,
        reason="No GO exists in this bounded grid; not a claim that no real-world improvement is possible.",
        **common,
    )
