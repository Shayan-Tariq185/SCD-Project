"""Shared wire records; domain calculations stay in their owning services.

Models reject extra fields and non-finite numbers. Cross-record constraints are
validated at the service boundary; full verdict behavior belongs to Phase 3.
"""
from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator

DIMENSIONS = ("demand_pain", "competition", "differentiation", "feasibility", "risk", "learning")
Dimension = Literal["demand_pain", "competition", "differentiation", "feasibility", "risk", "learning"]
Goal = Literal["startup", "portfolio", "course_project"]
VerdictLabel = Literal["GO", "PIVOT", "NO-GO", "INSUFFICIENT_EVIDENCE"]
ErrorCode = Literal["UNAUTHENTICATED", "FORBIDDEN", "NOT_FOUND", "CONFLICT", "INVALID_INPUT", "RATE_LIMITED", "DEPENDENCY_UNAVAILABLE", "TIMEOUT", "INTERNAL_ERROR", "NOT_IMPLEMENTED"]
RunState = Literal["CREATED", "CLARIFYING", "RETRIEVING", "SCORING", "CRITIQUING", "DECIDING", "WAITING_APPROVAL", "COMPLETED", "FAILED", "CANCELLED"]
Nonempty = Annotated[str, Field(min_length=1, max_length=10000)]
Score = Annotated[float, Field(ge=0, le=5)]
Confidence = Annotated[float, Field(ge=0, le=1)]
Count = Annotated[int, Field(ge=0, strict=True)]
PositiveInt = Annotated[int, Field(ge=1, strict=True)]
Nonnegative = Annotated[float, Field(ge=0)]


class WireModel(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Record(WireModel):
    schema_version: Literal["0.1.0-draft"] = "0.1.0-draft"


class Versions(WireModel):
    engine: Nonempty
    rubric: Nonempty
    prompt: Nonempty
    config: Nonempty
    profile: Nonempty
    idea: Nonempty
    model: Nonempty
    evidence_snapshot: Nonempty


class Profile(Record):
    user_id: Annotated[str, Field(min_length=1, max_length=200)]
    skills: list[Nonempty]
    hours_per_week: Annotated[float, Field(ge=0, le=168)]
    hours_semantics: Literal["per_member_per_week"] = "per_member_per_week"
    weeks_available: PositiveInt
    team_size: PositiveInt
    compute: Literal["laptop", "free_gpu", "paid"]
    goal: Goal
    interests: list[Nonempty]
    version: PositiveInt


class IdeaCard(Record):
    id: Nonempty
    name: Nonempty
    summary: Nonempty
    problem: Nonempty
    customer: Nonempty
    niche_tags: list[Nonempty]
    stage: Nonempty | None
    funding_usd: Nonnegative | None
    source: Nonempty
    url: HttpUrl
    published_at: datetime | None
    fetched_at: datetime
    text: Nonempty
    record_type: Literal["product", "problem", "repository", "question"]
    source_identity: Nonempty
    license: Nonempty | None
    attribution: Nonempty | None
    provenance_group: Nonempty


class Evidence(Record):
    evidence_id: Annotated[str, Field(pattern=r"^[^#]+#[^#]+$")]
    card_id: Nonempty
    chunk_id: Nonempty
    quote: Nonempty
    source: Nonempty
    url: HttpUrl
    retrieved_at: datetime
    provenance_group: Nonempty
    snapshot_version: Nonempty

    @model_validator(mode="after")
    def consistent_identity(self) -> Self:
        if self.evidence_id != f"{self.card_id}#{self.chunk_id}":
            raise ValueError("evidence_id must equal card_id#chunk_id")
        return self


class DimensionScore(Record):
    dimension: Dimension
    score: Score
    confidence: Confidence
    evidence_ids: Annotated[list[Nonempty], Field(min_length=1)]
    features: dict[str, float | str | bool | None]
    reason: Nonempty
    rubric_version: Nonempty
    model: Nonempty
    prompt_version: Nonempty

    @field_validator("evidence_ids")
    @classmethod
    def unique_evidence(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("evidence IDs must be unique")
        return value


class Abstention(Record):
    dimension: Dimension | None
    status: Literal["ABSTAINED"]
    reason: Nonempty
    missing: Annotated[list[Nonempty], Field(min_length=1)]
    evidence_ids: list[Nonempty]
    versions: Versions


class GateFacts(Record):
    independent_sources: Count
    platform_count: Count
    provenance_groups: list[Nonempty]
    platforms: list[Nonempty]
    estimated_effort_hours: Nonnegative | None
    available_hours: Nonnegative
    risk_blocker: Nonempty | None
    duplicate_product_id: Nonempty | None
    duplicate_product_name: Nonempty | None
    same_user_core_features: bool | None
    evidence_ids: list[Nonempty]

    @model_validator(mode="after")
    def counted_identities(self) -> Self:
        if self.independent_sources != len(set(self.provenance_groups)):
            raise ValueError("independent_sources must equal distinct provenance groups")
        if self.platform_count != len(set(self.platforms)):
            raise ValueError("platform_count must equal distinct platforms")
        return self


class GateResult(WireModel):
    status: Literal["PASS", "FAIL", "UNKNOWN", "NOT_EVALUATED"]
    reason: Nonempty
    evidence_ids: list[Nonempty]


class Thresholds(WireModel):
    T_go: Annotated[float, Field(ge=0, le=100)]
    T_no: Annotated[float, Field(ge=0, le=100)]
    floor: Score

    @model_validator(mode="after")
    def ordered(self) -> Self:
        if self.T_no >= self.T_go:
            raise ValueError("T_no must be below T_go")
        return self


class Config(Record):
    version: Nonempty
    goal: Goal
    weights: dict[Dimension, Annotated[float, Field(ge=0, le=100)]]
    thresholds: Thresholds
    confidence_threshold: Confidence
    sensitivity_version: Nonempty
    whatif_search_version: Nonempty

    @field_validator("weights")
    @classmethod
    def complete_weights(cls, value: dict[str, float]) -> dict[str, float]:
        if set(value) != set(DIMENSIONS) or abs(sum(value.values()) - 100) > 1e-8:
            raise ValueError("all six weights required and must sum to 100")
        return value


class SensitivityScenario(WireModel):
    id: Nonempty
    change: Nonempty
    verdict: VerdictLabel
    score: Annotated[float, Field(ge=0, le=100)] | None
    flipped: bool
    reason: Nonempty


class WhatIfSuggestion(WireModel):
    change: Nonempty
    kind: Literal["provisional_score", "profile", "scope", "evidence"]
    cost: Nonnegative
    new_score: Annotated[float, Field(ge=0, le=100)] | None
    new_verdict: VerdictLabel
    requires_rescoring: Literal[True]


class Verdict(Record):
    idea_id: Nonempty
    version: PositiveInt
    run_id: Nonempty
    verdict: VerdictLabel
    stability: Literal["STABLE", "BORDERLINE"]
    score: Annotated[float, Field(ge=0, le=100)] | None
    confidence: Confidence | None
    gates: dict[Literal["evidence", "feasibility", "risk", "duplicate"], GateResult]
    weights: dict[Dimension, float]
    thresholds: Thresholds
    scores: list[DimensionScore | Abstention]
    weakest_dimension: Dimension | None
    what_would_make_go: list[WhatIfSuggestion]
    sensitivity: dict[str, object]
    versions: Versions

    @field_validator("scores")
    @classmethod
    def six_distinct_dimensions(cls, value: list[DimensionScore | Abstention]):
        names = [item.dimension for item in value]
        if len(names) != 6 or set(names) != set(DIMENSIONS):
            raise ValueError("six unique dimensions required, with explicit abstentions")
        return value


class Usage(WireModel):
    requests: Count
    tokens: Count
    pages: Count
    steps: Count
    cost_usd: Nonnegative


class Budget(WireModel):
    caps: Usage
    spent: Usage
    reserved: Usage
    version: PositiveInt


class Reservation(Record):
    reservation_id: Nonempty
    run_id: Nonempty
    owner_id: Nonempty
    operation_id: Nonempty
    allowance: Usage
    actual: Usage | None
    state: Literal["RESERVED", "CLAIMED", "SETTLED", "RELEASED", "RECONCILING"]
    budget_version: PositiveInt
    expires_at: datetime
    idempotency_key: Nonempty


class Approval(Record):
    approval_id: Nonempty
    run_id: Nonempty
    owner_id: Nonempty
    run_version: PositiveInt
    estimate: Usage
    proposed_caps: Usage
    expires_at: datetime
    decision: Literal["PENDING", "APPROVED", "DECLINED", "EXPIRED"]
    operation_id: Nonempty


class Error(Record):
    request_id: Nonempty
    run_id: Nonempty | None
    code: ErrorCode
    message: Nonempty
    retryable: bool
    details: list[str]


class Run(Record):
    run_id: Nonempty
    owner_id: Nonempty
    idea_id: Nonempty | None
    state: RunState
    version: PositiveInt
    budget: Budget
    approval_id: Nonempty | None
    question_id: Nonempty | None
    last_sequence: Count
    created_at: datetime
    updated_at: datetime
    result: Verdict | None
    error: Error | None
    versions: Versions


class Event(Record):
    run_id: Nonempty
    sequence: PositiveInt
    type: Literal["state", "agent_started", "tool_call", "usage", "approval_required", "clarification_required", "result", "error", "heartbeat"]
    state: RunState
    timestamp: datetime
    payload: dict[str, object]


class Trace(Record):
    run_id: Nonempty
    step_id: PositiveInt
    parent_step: PositiveInt | None
    agent: Nonempty
    kind: Literal["tool_call", "llm_call", "decision"]
    tool: Nonempty | None
    input: str
    output: str
    tokens_in: Count
    tokens_out: Count
    cost_usd: Nonnegative | None
    pricing_version: Nonempty
    cost_kind: Literal["estimate", "measured", "unknown"]
    latency_ms: Nonnegative
    retries: Count
    model: Nonempty | None
    cache_hit: bool
    error: Nonempty | None
    timestamp: datetime
    replay: bool


class ThinRequest(Record):
    """Development-only request; deliberately not the future authenticated API."""
    profile: Profile
    idea: Annotated[str, Field(min_length=5, max_length=2000)]


class ThinResult(Record):
    fixture: Literal[True] = True
    phase: Literal[1] = 1
    profile_id: str
    available_hours: Nonnegative
    verdict: Literal["INSUFFICIENT_EVIDENCE"] = "INSUFFICIENT_EVIDENCE"
    reason: str
    request_id: str
