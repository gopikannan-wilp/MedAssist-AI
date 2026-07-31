from pydantic import BaseModel, Field


class PrescriptionExplanationRequest(BaseModel):
    medication_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Name of the prescribed medication.",
        examples=["Amoxicillin"],
    )
    instructions: str = Field(
        ...,
        min_length=5,
        max_length=1000,
        description="Prescription directions to explain in plain language.",
        examples=["Take one capsule three times daily for seven days."],
    )
    additional_notes: str | None = Field(
        default=None,
        max_length=1000,
        description="Optional non-identifying notes from the prescription.",
        examples=["Take with food if stomach upset occurs."],
    )


class PrescriptionExplanationResponse(BaseModel):
    medication_name: str
    plain_language_explanation: str
    important_points: list[str]
    provider: str
    model_name: str
    confidence: float = Field(ge=0.0, le=1.0)
    disclaimer: str
