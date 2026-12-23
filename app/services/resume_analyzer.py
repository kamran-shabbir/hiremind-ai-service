"""Resume analysis service using versioned prompts and the configured LLM provider."""

import json
import logging
import re

from pydantic import ValidationError

from app.core.config import Settings
from app.core.errors import ProviderError
from app.prompts import load_prompt
from app.providers import LLMRequest, get_provider
from app.schemas.resume import ResumeAnalyzeRequest, ResumeAnalyzeResponse

logger = logging.getLogger(__name__)

_SKILL_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("TypeScript", re.compile(r"\btypescript\b", re.IGNORECASE)),
    ("JavaScript", re.compile(r"\bjavascript\b", re.IGNORECASE)),
    ("React", re.compile(r"\breact(?:\.js|js)?\b", re.IGNORECASE)),
    ("Next.js", re.compile(r"\bnext(?:\.js|js)\b", re.IGNORECASE)),
    ("Node.js", re.compile(r"\bnode(?:\.js|js)?\b", re.IGNORECASE)),
    ("NestJS", re.compile(r"\bnest(?:\.js|js)\b", re.IGNORECASE)),
    ("Python", re.compile(r"\bpython\b", re.IGNORECASE)),
    ("FastAPI", re.compile(r"\bfastapi\b", re.IGNORECASE)),
    ("PostgreSQL", re.compile(r"\bpostgre(?:sql|s)\b", re.IGNORECASE)),
    ("Redis", re.compile(r"\bredis\b", re.IGNORECASE)),
    ("Docker", re.compile(r"\bdocker\b", re.IGNORECASE)),
    ("AWS", re.compile(r"\baws\b|\bamazon web services\b", re.IGNORECASE)),
    ("Tailwind", re.compile(r"\btailwind(?:\s*css)?\b", re.IGNORECASE)),
    ("Prisma", re.compile(r"\bprisma\b", re.IGNORECASE)),
    ("GraphQL", re.compile(r"\bgraphql\b", re.IGNORECASE)),
    ("Kubernetes", re.compile(r"\bkubernetes\b|\bk8s\b", re.IGNORECASE)),
)

_EXPERIENCE_PATTERN = re.compile(
    r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:[a-z-]+\s+){0,3}experience",
    re.IGNORECASE,
)
_FALLBACK_YEARS_PATTERN = re.compile(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\b", re.IGNORECASE)


def _extract_skills(resume_text: str) -> list[str]:
    return [name for name, pattern in _SKILL_PATTERNS if pattern.search(resume_text)]


def _extract_experience_years(resume_text: str) -> int | float | None:
    matches = _EXPERIENCE_PATTERN.findall(resume_text)
    if not matches:
        matches = _FALLBACK_YEARS_PATTERN.findall(resume_text)
    if not matches:
        return None

    candidates = [float(raw) for raw in matches if 0 <= float(raw) <= 50]
    if not candidates:
        return None

    best = max(candidates)
    return int(best) if best.is_integer() else round(best, 1)


def _compute_fit_score(
    target_role: str,
    resume_text: str,
    skills: list[str],
    experience_years: int | float | None,
) -> int:
    role_tokens = {token for token in re.findall(r"[a-z0-9]{3,}", target_role.lower())}
    resume_lower = resume_text.lower()
    role_hits = sum(
        1 for token in role_tokens if re.search(rf"\b{re.escape(token)}\b", resume_lower)
    )

    score = 42
    score += min(len(skills) * 5, 35)
    score += min(role_hits * 3, 9)
    if experience_years is not None:
        score += min(int(experience_years) * 2, 10)
    if len(resume_text) >= 160:
        score += 2
    return max(40, min(98, score))


def _build_deterministic_analysis(
    payload: ResumeAnalyzeRequest,
    model: str,
    prompt_version: str,
) -> ResumeAnalyzeResponse:
    skills = _extract_skills(payload.resume_text)
    experience_years = _extract_experience_years(payload.resume_text)
    fit_score = _compute_fit_score(
        payload.target_role, payload.resume_text, skills, experience_years
    )

    subject = payload.candidate_name or "The candidate"
    exp_clause = (
        f"with approximately {experience_years} years of experience"
        if experience_years is not None
        else "with relevant practical background"
    )
    if skills:
        skill_preview = ", ".join(skills[:5])
        summary = (
            f"{subject} is a {payload.target_role} candidate {exp_clause} "
            f"and demonstrated hands-on skills in {skill_preview}."
        )
    else:
        summary = (
            f"{subject} is evaluated for the {payload.target_role} role {exp_clause}; "
            "no standard stack keywords from the core catalog were explicitly detected."
        )

    highlights: list[str] = []
    if skills:
        highlights.append(f"Matched technical stack: {', '.join(skills)}.")
    else:
        highlights.append("Resume contains limited explicit stack keywords; manual review advised.")

    if experience_years is not None:
        highlights.append(f"Estimated {experience_years} years of experience from resume text.")
    else:
        highlights.append("Total years of experience were not explicitly stated in the resume.")

    highlights.append(f"Alignment check for {payload.target_role} scored {fit_score}/100.")

    return ResumeAnalyzeResponse(
        candidate_name=payload.candidate_name,
        target_role=payload.target_role,
        summary=summary,
        skills=skills,
        experience_years=experience_years,
        fit_score=fit_score,
        highlights=highlights,
        model=model,
        prompt_version=prompt_version,
    )


async def analyze_resume(
    payload: ResumeAnalyzeRequest,
    settings: Settings,
) -> ResumeAnalyzeResponse:
    """Analyze a resume via the configured LLM provider with versioned prompting."""
    prompt = load_prompt("resume_analyze", "v1")
    prompt_version = f"{prompt.name}@{prompt.version}"
    rendered = prompt.render(
        candidate_name=payload.candidate_name or "Not provided",
        target_role=payload.target_role,
        resume_text=payload.resume_text,
    )

    provider = get_provider(settings)
    llm_response = await provider.generate(
        LLMRequest(
            prompt_name=prompt.name,
            prompt_version=prompt.version,
            user=rendered,
            json_mode=True,
        )
    )

    logger.info(
        "Resume analysis completed",
        extra={
            "provider": llm_response.provider,
            "model": llm_response.model,
            "prompt_version": prompt_version,
            "input_tokens": llm_response.usage.input_tokens,
            "output_tokens": llm_response.usage.output_tokens,
            "total_tokens": llm_response.usage.total_tokens,
            "latency_ms": round(llm_response.latency_ms, 2),
            "cost_usd": llm_response.cost_usd,
        },
    )

    if provider.name == "fake":
        return _build_deterministic_analysis(
            payload=payload,
            model=llm_response.model,
            prompt_version=prompt_version,
        )

    try:
        raw = json.loads(llm_response.text)
        return ResumeAnalyzeResponse.model_validate(
            {
                **raw,
                "model": llm_response.model,
                "prompt_version": prompt_version,
            }
        )
    except (json.JSONDecodeError, ValidationError, TypeError) as exc:
        raise ProviderError("AI provider returned an invalid resume analysis payload") from exc
