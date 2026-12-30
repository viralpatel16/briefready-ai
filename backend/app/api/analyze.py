
from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    AnalyzeRequest,
    AnalysisResponse
)

from app.services.analysis_service import AnalysisService
from app.services.ai_service import AIServiceError


router = APIRouter(
    prefix="/api",
    tags=["Project Analysis"]
)


@router.post(
    "/analyze",
    response_model=AnalysisResponse
)
def analyze_project(payload: AnalyzeRequest):

    try:

        service = AnalysisService()

        return service.analyze(
            payload.request_text
        )

    except AIServiceError:

        raise HTTPException(
            status_code=503,
            detail=(
                "The AI analysis service is unavailable "
                "or returned an invalid response. "
                "Please try again later."
            )
        )
