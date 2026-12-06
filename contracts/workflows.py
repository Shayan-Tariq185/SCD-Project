"""Versioned workflow boundary; replay is never represented as live inference."""

from typing import Annotated, Literal, Self

from pydantic import Field, SecretStr, model_validator

from .models import (
    Abstention,
    Dimension,
    DimensionScore,
    Evidence,
    Nonempty,
    Profile,
    Usage,
    WireModel,
)
from .verdict import ChallengeAssessment

Agent = Literal["demand", "competition", "feasibility", "risk"]
Mode = Literal["live", "replay"]


def usage(**updates) -> Usage:
    return Usage.model_validate(
        {"requests": 0, "tokens": 0, "pages": 0, "steps": 0, "cost_usd": 0, **updates}
    )


class Caps(WireModel):
    requests: Annotated[int, Field(ge=0, le=100, strict=True)] = 24
    tokens: Annotated[int, Field(ge=0, le=100000, strict=True)] = 20000
    pages: Annotated[int, Field(ge=0, le=100, strict=True)] = 20
    steps: Annotated[int, Field(ge=0, le=100, strict=True)] = 60
    cost_usd: Literal[0] = 0


class WorkflowStart(WireModel):
    profile_version: Annotated[int, Field(ge=1, strict=True)]
    idea_id: Annotated[str, Field(min_length=1, max_length=64)] | None = None
    idea_version: Annotated[int, Field(ge=1, strict=True)] | None = None
    title: Annotated[str, Field(min_length=3, max_length=200)] | None = None
    description: Annotated[str, Field(min_length=10, max_length=10000)] | None = None
    query: Annotated[str, Field(min_length=3, max_length=2000)] | None = None
    customer: Annotated[str, Field(min_length=2, max_length=500)] | None = None
    caps: Caps = Field(default_factory=Caps)
    seed_run_id: Annotated[str, Field(min_length=1, max_length=64)] | None = None
    debate_rounds: Annotated[int, Field(ge=1, le=3, strict=True)] = 1


class WorkflowAnswer(WireModel):
    expected_version: Annotated[int, Field(ge=1, strict=True)]
    question_id: str
    answer: Annotated[str, Field(min_length=2, max_length=2000)]


class WorkflowApproval(WireModel):
    expected_version: Annotated[int, Field(ge=1, strict=True)]
    approval_id: str
    decision: Literal["approved", "declined"]


class WorkflowCancel(WireModel):
    expected_version: Annotated[int, Field(ge=1, strict=True)]


class WorkflowRevision(WireModel):
    expected_version: Annotated[int, Field(ge=1, strict=True)]
    source_run_id: Annotated[str, Field(min_length=1, max_length=64)]
    text: Annotated[str, Field(min_length=5, max_length=2000)]
    caps: Caps = Field(default_factory=Caps)


class AgentReply(WireModel):
    agent: Agent
    scores: Annotated[list[DimensionScore | Abstention], Field(min_length=1, max_length=2)]
    estimated_effort_hours: Annotated[float, Field(ge=0)] | None = None
    risk_blocker: str | None = None
    same_user_core_features: bool | None = None
    duplicate_product_id: str | None = None
    duplicate_product_name: str | None = None

    @model_validator(mode="after")
    def dimensions_match(self) -> Self:
        expected = {
            "demand": {"demand_pain"},
            "competition": {"competition", "differentiation"},
            "feasibility": {"feasibility", "learning"},
            "risk": {"risk"},
        }[self.agent]
        if {s.dimension for s in self.scores} != expected or len(self.scores) != len(expected):
            raise ValueError(
                "Agent must return its exact mapped dimensions or explicit abstentions"
            )
        return self


class PartnerCapabilities(WireModel):
    protocol: Literal["m1-workflow-v1"] = "m1-workflow-v1"
    mode: Mode
    snapshot: str
    rubric: str
    prompt: str
    model: str
    fine_tuned: bool
    artifact_sha256: Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")] | None
    hosted_model: str | None
    reservation_protocol: Literal["claim-before-spend-v1"]


class SearchReply(WireModel):
    snapshot: str
    evidence: Annotated[list[Evidence], Field(max_length=50)]


class Gap(WireModel):
    id: str
    problem: Annotated[str, Field(min_length=3, max_length=2000)]
    evidence_ids: Annotated[list[str], Field(min_length=1, max_length=50)]


class Proposal(WireModel):
    id: str
    title: Annotated[str, Field(min_length=3, max_length=200)]
    description: Annotated[str, Field(min_length=10, max_length=5000)]
    gap_id: str
    evidence_ids: Annotated[list[str], Field(min_length=1, max_length=50)]


class ProposalBatch(WireModel):
    items: Annotated[list[Proposal], Field(max_length=3)]


class DebateObjection(WireModel):
    proposal_id: Nonempty
    supported: bool
    evidence_ids: Annotated[list[Nonempty], Field(max_length=50)]
    reason: Annotated[str, Field(min_length=1, max_length=2000)]


class DebateObjections(WireModel):
    objections: Annotated[list[DebateObjection], Field(max_length=10)]


class IdeationInput(WireModel):
    query: str
    profile: Profile
    gaps: Annotated[list[Gap], Field(max_length=10)]
    evidence: Annotated[list[Evidence], Field(max_length=50)]
    rounds: Annotated[int, Field(ge=1, le=3, strict=True)] = 1


class ReservationCredential(WireModel):
    run_id: str
    owner_id: str
    operation_id: str
    reservation_id: str
    token: SecretStr


class ReservationSettlement(ReservationCredential):
    actual: Usage


class ReservationCall(ReservationCredential):
    call_id: Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")]
    allowance: Usage


class ReservationCallSettlement(ReservationCredential):
    call_id: Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")]
    actual: Usage


class RejectedScore(WireModel):
    candidate_id: Nonempty
    dimension: Dimension
    reason: Nonempty


class WorkflowCriticReply(ChallengeAssessment):
    rejected_scores: Annotated[list[RejectedScore], Field(max_length=100)] = Field(default_factory=list)
    feedback: Nonempty | None = None
