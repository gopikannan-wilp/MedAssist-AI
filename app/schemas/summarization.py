from pydantic import BaseModel, Field


class SummarizationRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=20,
        max_length=10000,
        description="Clinical or healthcare-related text to summarize.",
        examples=[
            (
                "The patient reported fever and cough for three days. "
                "The examination showed mild dehydration. "
                "The clinician advised oral fluids, rest, and follow-up."
            )
        ],
    )
    max_sentences: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Maximum number of sentences in the generated summary.",
        examples=[2],
    )


class SummarizationResponse(BaseModel):
    summary: str
    original_word_count: int
    summary_word_count: int
    compression_ratio: float = Field(ge=0.0)
    model_name: str
    provider: str
    disclaimer: str
