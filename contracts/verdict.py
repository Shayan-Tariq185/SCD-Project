"""M11 additive contracts. Scores/evidence come from trusted internal producers."""

from fractions import Fraction
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from .models import (
    Abstention,
    Config,
    Dimension,
    DimensionScore,
    Evidence,
    GateFacts,
    Goal,
    Nonempty,
    PositiveInt,
    Profile,
    Record,
    Verdict,
    Versions,
    WireModel,
)


def platform(value: str) -> str:
    value = value.casefold().strip().replace(" ", "").replace("_", "").replace("-", "")
    return {"hn": "hackernews", "stackoverflow": "stackexchange"}.get(value, value)


class Objection(WireModel):
    id: Annotated[str, Field(min_length=1, max_length=100)]
    dimension: Dimension
    supported: bool
    evidence_ids: Annotated[list[Nonempty], Field(max_length=50)]
    reason: Annotated[str, Field(min_length=1, max_length=2000)]


class ChallengeAssessment(WireModel):
    assessment_id: Annotated[str, Field(min_length=1, max_length=100)]
    objections: Annotated[list[Objection], Field(max_length=100)]

    @model_validator(mode="after")
    def stable_identities(self) -> Self:
        seen: dict[str, dict] = {}
        for objection in self.objections:
            content = objection.model_dump()
            if objection.id in seen and seen[objection.id] != content:
                raise ValueError("One objection ID cannot describe two different objections")
            seen[objection.id] = content
            if objection.supported and not objection.evidence_ids:
                raise ValueError("Supported objections require evidence IDs")
        return self


class VerdictRequest(Record):
    idea_id: Annotated[str, Field(min_length=1, max_length=200)]
    version: PositiveInt
    run_id: Annotated[str, Field(min_length=1, max_length=200)]
    profile: Profile
    scores: Annotated[list[DimensionScore | Abstention], Field(max_length=6)]
    evidence: Annotated[list[Evidence], Field(max_length=100)]
    facts: GateFacts
    versions: Versions
    challenge: ChallengeAssessment | None = None

    @model_validator(mode="after")
    def coherent_references(self) -> Self:
        names = [s.dimension for s in self.scores]
        if None in names or len(set(names)) != len(names):
            raise ValueError("Score dimensions must be named and unique")
        index = {e.evidence_id: e for e in self.evidence}
        if len(index) != len(self.evidence):
            raise ValueError("Evidence IDs must be unique")
        used = set(self.facts.evidence_ids)
        for name in (
            self.facts.risk_blocker,
            self.facts.duplicate_product_id,
            self.facts.duplicate_product_name,
        ):
            if name is not None and not name.strip():
                raise ValueError("Named gate facts must contain non-whitespace text")
        for score in self.scores:
            used.update(score.evidence_ids)
            if isinstance(score, DimensionScore) and (
                score.rubric_version != self.versions.rubric
                or score.prompt_version != self.versions.prompt
            ):
                raise ValueError("Score rubric/prompt versions differ from the assessment")
        model_ids = sorted({score.model for score in self.scores if isinstance(score, DimensionScore)})
        if model_ids and self.versions.model != "|".join(model_ids):
            raise ValueError("Model version manifest must match the actual per-dimension model IDs")
        if self.challenge:
            for objection in self.challenge.objections:
                if objection.supported:
                    used.update(objection.evidence_ids)
        if not used.issubset(index):
            raise ValueError("An evidence reference is missing from the supplied snapshot")
        groups, sources = set(), set()
        cards: dict[str, tuple[str, str]] = {}
        for key in sorted(used):
            item = index[key]
            if not all(value.strip() for value in (item.quote, item.source, item.provenance_group)):
                raise ValueError("Used evidence needs nonblank quote, platform and provenance")
            identity = (item.provenance_group, platform(item.source))
            if item.card_id in cards and cards[item.card_id] != identity:
                raise ValueError("Chunks from a card must share provenance and platform")
            cards[item.card_id] = identity
            groups.add(item.provenance_group)
            sources.add(platform(item.source))
            if item.snapshot_version != self.versions.evidence_snapshot:
                raise ValueError("Mixed evidence snapshots are not allowed")
        if (
            groups != set(self.facts.provenance_groups)
            or sources != {platform(p) for p in self.facts.platforms}
            or len(groups) != self.facts.independent_sources
            or len(sources) != self.facts.platform_count
        ):
            raise ValueError(
                "Declared source facts must equal distinct referenced provenance/platforms"
            )
        capacity = (
            Fraction(str(self.profile.hours_per_week))
            * self.profile.weeks_available
            * self.profile.team_size
        )
        if Fraction(str(self.facts.available_hours)) != capacity:
            raise ValueError("Available hours must match the profile capacity")
        if self.versions.profile != str(self.profile.version) or self.versions.idea != str(
            self.version
        ):
            raise ValueError("Profile/idea version metadata is stale")
        return self


class EngineVerdict(Verdict):
    reason: str
    challenge_audit: dict[str, object] = Field(default_factory=dict)


class WhatIfChange(WireModel):
    field: str
    kind: Literal["provisional_score", "profile", "scope"]
    before: float
    after: float
    normalized_cost: float


class WhatIfResult(Record):
    status: Literal["ALREADY_GO", "FOUND", "NO_SOLUTION", "BLOCKED"]
    baseline: EngineVerdict
    projected: EngineVerdict | None
    changes: list[WhatIfChange]
    search_version: str
    max_changed_fields: int
    evaluated_candidates: int
    candidate_count: int
    minimum_in_declared_space: bool
    requires_rescoring: Literal[True] = True
    reason: str


class WhatIfPolicy(WireModel):
    version: Literal["grid-halfpoint-two-fields-v1"] = "grid-halfpoint-two-fields-v1"
    max_changed_fields: Literal[1, 2] = 2
    hours_add: list[Annotated[int, Field(ge=1, le=10)]] = Field(default_factory=lambda: [2, 5])
    weeks_add: list[Annotated[int, Field(ge=1, le=4)]] = Field(default_factory=lambda: [1, 2])
    team_add: list[Annotated[int, Field(ge=1, le=2)]] = Field(default_factory=lambda: [1])
    scope_effort_factors: list[Annotated[float, Field(gt=0, lt=1)]] = Field(
        default_factory=lambda: [0.75, 0.5]
    )

    @model_validator(mode="after")
    def bounded_options(self) -> Self:
        if any(
            len(values) > 4
            for values in (self.hours_add, self.weeks_add, self.team_add, self.scope_effort_factors)
        ):
            raise ValueError("At most four options per profile/scope field")
        return self


class VerdictSettings(WireModel):
    engine_version: Literal["m11-v1"] = "m11-v1"
    configs: dict[Goal, Config]
    whatif: WhatIfPolicy = Field(default_factory=WhatIfPolicy)

    @model_validator(mode="after")
    def complete_presets(self) -> Self:
        if set(self.configs) != {"startup", "portfolio", "course_project"}:
            raise ValueError("All goal presets are required")
        for goal, config in self.configs.items():
            if config.goal != goal or sum(Fraction(str(w)) for w in config.weights.values()) != 100:
                raise ValueError("Preset goal/weight sum mismatch")
            if config.sensitivity_version != "relative20-leastconfidence-v1":
                raise ValueError("Unsupported sensitivity policy")
            if config.whatif_search_version != self.whatif.version:
                raise ValueError("Config/search policy version mismatch")
        return self
