"""Pydantic schemas for candidate screening and job match ranking."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

Recommendation = Literal["strong_fit", "potential", "weak_fit"]


class CamelModel(BaseModel):
    """Base schema configured for camelCase JSON serialization and validation."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        str_strip_whitespace=True,
    )


class CandidateInput(CamelModel):
    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    resume_text: str = Field(min_length=20)


class ScreeningRankRequest(CamelModel):
    job_title: str = Field(min_length=2)
    required_skills: list[Annotated[str, Field(min_length=1)]] = Field(min_length=1)
    candidates: list[CandidateInput] = Field(min_length=1, max_length=20)


class RankedCandidate(CamelModel):
    id: str
    name: str
    match_score: float = Field(ge=0, le=100)
    matched_skills: list[str]
    missing_skills: list[str]
    recommendation: Recommendation
    rationale: str


class ScreeningRankResponse(CamelModel):
    job_title: str
    rankings: list[RankedCandidate]
    model: str
    prompt_version: str
