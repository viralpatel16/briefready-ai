
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator
)


RequirementStatus = Literal[
    "Confirmed", "Unclear", "Missing"
]

RequirementCategory = Literal[
    "Deliverable",
    "Feature",
    "Design",
    "Budget",
    "Timeline",
    "Technology",
    "Content",
    "Responsibility",
    "Constraint",
    "Acceptance Criteria",
    "Other"
]

Priority = Literal["High", "Medium", "Low"]


class AnalyzeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    request_text: str = Field(
        min_length=1,
        max_length=10000,
        description="Original project request from the client"
    )

    @field_validator("request_text")
    @classmethod
    def validate_request(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Project request cannot be empty")

        return value


class Requirement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: RequirementCategory

    title: str = Field(min_length=1, max_length=200)

    description: str = Field(
        min_length=1,
        max_length=1000
    )

    status: RequirementStatus

    evidence: str | None = None

    reason: str = Field(min_length=1)

    priority: Priority

    clarification_question: str | None = None

    @model_validator(mode="after")
    def validate_requirement(self):

        if self.status in ("Confirmed", "Unclear"):
            if not self.evidence or not self.evidence.strip():
                raise ValueError(
                    "Confirmed and Unclear requirements "
                    "must contain original evidence"
                )

        if self.status == "Missing":
            if self.evidence is not None:
                raise ValueError(
                    "Missing requirements cannot have "
                    "original source evidence"
                )

        if self.status in ("Unclear", "Missing"):
            if (
                not self.clarification_question
                or not self.clarification_question.strip()
            ):
                raise ValueError(
                    "Unresolved requirements must have "
                    "a clarification question"
                )

        return self


class ExtractionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    requirements: list[Requirement]


class ClarificationQuestion(BaseModel):
    question: str
    priority: Priority
    category: RequirementCategory


class RequirementSummary(BaseModel):
    total: int = Field(ge=0)
    confirmed: int = Field(ge=0)
    unclear: int = Field(ge=0)
    missing: int = Field(ge=0)


class AnalysisResponse(BaseModel):
    success: bool = True

    original_request: str

    requirements: list[Requirement]

    summary: RequirementSummary

    project_brief: str

    deliverables_checklist: list[str]

    client_questions: list[ClarificationQuestion]

    warnings: list[str] = Field(default_factory=list)
