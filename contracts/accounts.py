"""Additive Phase 2 API records. Workflow execution remains a later phase."""
from typing import Annotated, Literal

from pydantic import Field, SecretStr, field_validator

from contracts.models import Profile, WireModel


class Credentials(WireModel):
    username: Annotated[str, Field(pattern=r"^[a-zA-Z0-9_.-]{3,64}$")]
    password: SecretStr

    @field_validator("username")
    @classmethod
    def normalized(cls, value: str) -> str:
        return value.lower()

    @field_validator("password")
    @classmethod
    def bounded(cls, value: SecretStr) -> SecretStr:
        if not 12 <= len(value.get_secret_value()) <= 128:
            raise ValueError("Password must contain 12 to 128 characters")
        return value


class ProfileEdit(WireModel):
    expected_version: Annotated[int, Field(ge=0, strict=True)]
    skills: Annotated[list[Annotated[str, Field(min_length=1, max_length=100)]], Field(max_length=50)]
    hours_per_week: Annotated[float, Field(ge=0, le=168)]
    weeks_available: Annotated[int, Field(ge=1, le=520, strict=True)]
    team_size: Annotated[int, Field(ge=1, le=100, strict=True)]
    compute: Literal["laptop", "free_gpu", "paid"]
    goal: Literal["startup", "portfolio", "course_project"]
    interests: Annotated[list[Annotated[str, Field(min_length=1, max_length=100)]], Field(max_length=50)]

    def profile(self, user_id: str) -> Profile:
        values = self.model_dump(exclude={"expected_version"})
        return Profile(user_id=user_id, version=self.expected_version + 1, **values)


class IdeaEdit(WireModel):
    expected_version: Annotated[int, Field(ge=0, strict=True)] = 0
    title: Annotated[str, Field(min_length=3, max_length=200)]
    description: Annotated[str, Field(min_length=10, max_length=10000)]


class RunDraft(WireModel):
    idea_id: Annotated[str, Field(min_length=1, max_length=64)]
    mode: Literal["discover", "validate"]


class ConversationEdit(WireModel):
    expected_version: Annotated[int, Field(ge=1, strict=True)]
    message: Annotated[str, Field(min_length=1, max_length=2000)]


class ApprovalDecision(WireModel):
    expected_version: Annotated[int, Field(ge=1, strict=True)]
    decision: Literal["approved", "declined"]
