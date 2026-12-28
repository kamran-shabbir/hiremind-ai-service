"""Candidate screening and job match ranking service."""

import json
import logging

from pydantic import ValidationError

from app.core.config import Settings
from app.core.errors import ProviderError
from app.prompts import load_prompt
from app.providers import LLMRequest, get_provider
from app.schemas.screening import (
    CandidateInput,
    RankedCandidate,
    Recommendation,
    ScreeningRankRequest,
    ScreeningRankResponse,
)

logger = logging.getLogger(__name__)

PROMPT_NAME = "candidate_rank"
PROMPT_VERSION = "v1"


def _classify_recommendation(score: float) -> Recommendation:
    if score >= 75:
        return "strong_fit"
    if score >= 45:
        return "potential"
    return "weak_fit"


def _build_rationale(matched: list[str], missing: list[str], total: int) -> str:
    if not missing:
        return f"Matched all {total} required skills ({', '.join(matched)})."
    if not matched:
        return f"Matched 0 of {total} required skills; missing {', '.join(missing)}."
    return (
        f"Matched {len(matched)} of {total} required skills ({', '.join(matched)}); "
        f"missing {', '.join(missing)}."
    )


def _score_candidate_deterministic(
    candidate: CandidateInput, required_skills: list[str]
) -> RankedCandidate:
    resume_lower = candidate.resume_text.lower()
    matched: list[str] = []
    missing: list[str] = []
    for skill in required_skills:
        if skill.lower() in resume_lower:
            matched.append(skill)
        else:
            missing.append(skill)

    score = round((len(matched) / len(required_skills)) * 100)
    return RankedCandidate(
        id=candidate.id,
        name=candidate.name,
        match_score=score,
        matched_skills=matched,
        missing_skills=missing,
        recommendation=_classify_recommendation(score),
        rationale=_build_rationale(matched, missing, len(required_skills)),
    )


async def rank_candidates(
    payload: ScreeningRankRequest, settings: Settings
) -> ScreeningRankResponse:
    """Rank candidates against required skills using the configured LLM provider."""
    prompt = load_prompt(PROMPT_NAME, PROMPT_VERSION)
    provider = get_provider(settings)
    prompt_tag = f"{PROMPT_NAME}@{PROMPT_VERSION}"

    rendered = prompt.render(
        job_title=payload.job_title,
        required_skills=", ".join(payload.required_skills),
        candidates_json=json.dumps(
            [candidate.model_dump(by_alias=True) for candidate in payload.candidates]
        ),
    )

    llm_response = await provider.generate(
        LLMRequest(
            prompt_name=PROMPT_NAME,
            prompt_version=PROMPT_VERSION,
            user=rendered,
            json_mode=True,
        )
    )

    logger.info(
        "Candidate screening completed",
        extra={
            "model": llm_response.model,
            "prompt_version": prompt_tag,
            "input_tokens": llm_response.usage.input_tokens,
            "output_tokens": llm_response.usage.output_tokens,
            "total_tokens": llm_response.usage.total_tokens,
            "latency_ms": round(llm_response.latency_ms, 2),
            "cost_usd": llm_response.cost_usd,
            "candidate_count": len(payload.candidates),
        },
    )

    if provider.name == "fake":
        rankings = [
            _score_candidate_deterministic(candidate, payload.required_skills)
            for candidate in payload.candidates
        ]
        rankings.sort(key=lambda item: item.match_score, reverse=True)
        return ScreeningRankResponse(
            job_title=payload.job_title,
            rankings=rankings,
            model=llm_response.model,
            prompt_version=prompt_tag,
        )

    try:
        parsed = ScreeningRankResponse.model_validate_json(llm_response.text)
    except ValidationError as exc:
        raise ProviderError("LLM provider returned invalid screening response") from exc

    sorted_rankings = sorted(parsed.rankings, key=lambda item: item.match_score, reverse=True)
    return ScreeningRankResponse(
        job_title=payload.job_title,
        rankings=sorted_rankings,
        model=llm_response.model,
        prompt_version=prompt_tag,
    )
