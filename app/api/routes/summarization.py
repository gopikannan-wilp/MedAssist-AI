from fastapi import APIRouter

from app.schemas.summarization import (
    SummarizationRequest,
    SummarizationResponse,
)
from app.services.summarization_service import summarization_service

router = APIRouter(
    prefix="/api/v1",
    tags=["Clinical Report Summarization"],
)


@router.post(
    "/summarize",
    response_model=SummarizationResponse,
    summary="Summarize clinical or healthcare-related text",
)
def summarize_clinical_text(
    request: SummarizationRequest,
) -> SummarizationResponse:
    return summarization_service.summarize(request)
