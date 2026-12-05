import hashlib
import json
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from contracts.models import VerdictLabel, WireModel
from contracts.verdict import VerdictRequest


class HumanLabel(WireModel):
    reviewer: Annotated[str, Field(min_length=1, max_length=100)]
    verdict: VerdictLabel
    independently_authored: Literal[True]


class Case(WireModel):
    case_id: Annotated[str, Field(min_length=1, max_length=200)]
    idea_family_id: Annotated[str, Field(min_length=1, max_length=200)]
    split: Literal["tuning", "holdout"]
    provenance: Literal["independent_human", "synthetic_fixture"]
    labels: Annotated[list[HumanLabel], Field(min_length=2)]
    consensus: VerdictLabel
    reconciliation_reason: str | None
    scorer_training_excluded: Literal[True]
    request: VerdictRequest

    @model_validator(mode="after")
    def distinct_reviewers_and_consensus(self) -> Self:
        reviewers = [label.reviewer.strip().casefold() for label in self.labels]
        if not all(reviewers) or len(set(reviewers)) != len(reviewers):
            raise ValueError("Distinct named reviewers are required")
        opinions = {label.verdict for label in self.labels}
        if len(opinions) == 1 and self.consensus not in opinions:
            raise ValueError("Consensus disagrees with unanimous original labels")
        if len(opinions) > 1 and not (self.reconciliation_reason or "").strip():
            raise ValueError("Disagreement requires a reconciliation reason")
        return self


def load_cases(path: Path, split: str, *, fixture_only: bool = False) -> tuple[list[Case], str]:
    raw = path.read_bytes()
    cases = [
        Case.model_validate(json.loads(line))
        for line in raw.decode("utf-8-sig").splitlines()
        if line.strip()
    ]
    validate_cases(cases, split, fixture_only=fixture_only)
    return cases, hashlib.sha256(raw).hexdigest()


def validate_cases(cases: list[Case], split: str, *, fixture_only: bool = False):
    if not cases or len(cases) > 1000:
        raise ValueError("Dataset must contain1..1000 cases")
    if any(c.split != split for c in cases):
        raise ValueError("Wrong split: tuning must never consume holdout cases")
    expected = "synthetic_fixture" if fixture_only else "independent_human"
    if any(c.provenance != expected for c in cases):
        raise ValueError("Provenance mismatch; synthetic fixtures require explicit --fixture-only")
    if len({c.case_id for c in cases}) != len(cases):
        raise ValueError("Duplicate case IDs")
    if len({c.idea_family_id for c in cases}) != len(cases):
        raise ValueError("Use one aggregated case per idea family in this evaluation")
    if len({c.request.idea_id for c in cases}) != len(cases):
        raise ValueError("Repeated idea IDs cannot be split into independent cases")
