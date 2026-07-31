from typing import Literal

from pydantic import BaseModel, Field

MedicalCategory = Literal[
    "symptoms",
    "medication",
    "appointment",
    "test_result",
    "general",
]


class MedicalClassificationRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=5,
        max_length=5000,
        description="Healthcare-related text to classify.",
        examples=["I need to reschedule my clinic appointment."],
    )


class MedicalClassificationResponse(BaseModel):
    category: MedicalCategory
    confidence: float = Field(ge=0.0, le=1.0)
    matched_terms: list[str]
    provider: str
    model_name: str
    explanation: str
