from fastapi import APIRouter

from app.schemas.medical_classification import (
    MedicalClassificationRequest,
    MedicalClassificationResponse,
)
from app.services.medical_classification_service import (
    medical_classification_service,
)

router = APIRouter(
    prefix="/api/v1",
    tags=["Medical Text Classification"],
)


@router.post(
    "/classify-medical-text",
    response_model=MedicalClassificationResponse,
    summary="Classify healthcare-related text",
)
def classify_medical_text(
    request: MedicalClassificationRequest,
) -> MedicalClassificationResponse:
    return medical_classification_service.classify(request)
