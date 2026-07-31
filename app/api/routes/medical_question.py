from fastapi import APIRouter

from app.schemas.medical_question import (
    MedicalQuestionRequest,
    MedicalQuestionResponse,
)
from app.services.medical_question_service import medical_question_service

router = APIRouter(
    prefix="/api/v1",
    tags=["Medical Question Answering"],
)


@router.post(
    "/medical-question",
    response_model=MedicalQuestionResponse,
    summary="Answer a healthcare-related question",
)
def answer_medical_question(
    request: MedicalQuestionRequest,
) -> MedicalQuestionResponse:
    return medical_question_service.answer(request)
