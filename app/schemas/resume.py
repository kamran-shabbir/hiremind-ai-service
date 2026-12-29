"""Schemas for resume analysis."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator
from pydantic.alias_generators import to_camel

TrimmedTargetRole = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=200)
]
TrimmedResumeText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=20, max_length=20000)
]


class ResumeAnalyzeRequest(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    candidate_name: str | None = Field(default=None, max_length=120)
    target_role: TrimmedTargetRole
    resume_text: TrimmedResumeText

    @field_validator("candidate_name")
    @classmethod
    def normalize_candidate_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None


class ResumeAnalyzeResponse(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    candidate_name: str | None
    target_role: str
    summary: str
    skills: list[str]
    experience_years: int | float | None = Field(default=None, ge=0)
    fit_score: int = Field(ge=0, le=100)
    highlights: list[str]
    model: str
    prompt_version: str
