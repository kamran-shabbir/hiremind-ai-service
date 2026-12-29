"""Candidate screening HTTP endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.schemas.screening import ScreeningRankRequest, ScreeningRankResponse
from app.services.candidate_screener import rank_candidates

router = APIRouter(prefix="/screening", tags=["screening"])


@router.post("/rank", response_model=ScreeningRankResponse)
async def rank_candidates_endpoint(
    payload: ScreeningRankRequest,
    settings: Annotated[Settings, Depends(get_settings)],
) -> ScreeningRankResponse:
    return await rank_candidates(payload, settings)
