"""Resume analysis routes (protected by internal API key)."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.schemas.resume import ResumeAnalyzeRequest, ResumeAnalyzeResponse
from app.services.resume_analyzer import analyze_resume

router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.post("/analyze", response_model=ResumeAnalyzeResponse)
async def analyze_resume_endpoint(
    payload: ResumeAnalyzeRequest,
    settings: Annotated[Settings, Depends(get_settings)],
) -> ResumeAnalyzeResponse:
    return await analyze_resume(payload, settings)
