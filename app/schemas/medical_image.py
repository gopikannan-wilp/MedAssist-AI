from pydantic import BaseModel, Field


class MedicalImageAnalysisResponse(BaseModel):
    filename: str
    content_type: str
    size_bytes: int = Field(ge=1)
    image_width: int = Field(ge=1)
    image_height: int = Field(ge=1)
    image_mode: str
    predicted_label: str
    confidence: float = Field(ge=0.0, le=1.0)
    provider: str
    model_name: str
    disclaimer: str
