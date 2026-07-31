from fastapi import APIRouter

from app.schemas.prescription import (
    PrescriptionExplanationRequest,
    PrescriptionExplanationResponse,
)
from app.services.prescription_service import prescription_explanation_service

router = APIRouter(
    prefix="/api/v1",
    tags=["Prescription Explanation"],
)


@router.post(
    "/prescription-explanation",
    response_model=PrescriptionExplanationResponse,
    summary="Explain prescription directions in plain language",
)
def explain_prescription(
    request: PrescriptionExplanationRequest,
) -> PrescriptionExplanationResponse:
    return prescription_explanation_service.explain(request)
