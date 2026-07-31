from pydantic import BaseModel, Field


class MedicalQuestionRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=5,
        max_length=1000,
        description="Healthcare-related question submitted by the user.",
        examples=["What are common causes of fever?"],
    )
    patient_context: str | None = Field(
        default=None,
        max_length=3000,
        description=(
            "Optional non-identifying context supplied for a more relevant response."
        ),
        examples=["Adult with fever for two days."],
    )


class MedicalQuestionResponse(BaseModel):
    answer: str
    model_name: str
    provider: str
    confidence: float = Field(ge=0.0, le=1.0)
    disclaimer: str
