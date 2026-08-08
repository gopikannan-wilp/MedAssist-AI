from __future__ import annotations

from pathlib import Path

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from app.schemas.medical_classification import (
    MedicalClassificationRequest,
    MedicalClassificationResponse,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    PROJECT_ROOT
    / "artifacts"
    / "models"
    / "medical-intent-distilbert"
)


class MedicalClassificationService:
    def __init__(self) -> None:
        self.tokenizer = AutoTokenizer.from_pretrained(
            MODEL_PATH,
            local_files_only=True,
        )

        self.model = AutoModelForSequenceClassification.from_pretrained(
            MODEL_PATH,
            local_files_only=True,
        )

        self.model.eval()

    def classify(
        self,
        request: MedicalClassificationRequest,
    ) -> MedicalClassificationResponse:

        inputs = self.tokenizer(
            request.text,
            return_tensors="pt",
            truncation=True,
            padding=True,
            max_length=128,
        )

        with torch.no_grad():
            outputs = self.model(**inputs)

        probabilities = torch.softmax(
            outputs.logits,
            dim=-1,
        )

        prediction_id = probabilities.argmax(dim=-1).item()

        confidence = probabilities[
            0,
            prediction_id,
        ].item()

        category = self.model.config.id2label[
            prediction_id
        ]

        return MedicalClassificationResponse(
            category=category,
            confidence=round(confidence, 4),
            matched_terms=[],
            provider="local-finetuned",
            model_name="medical-intent-distilbert",
            explanation=(
                "The category was predicted using the "
                "fine-tuned DistilBERT medical intent "
                "classification model."
            ),
        )


medical_classification_service = MedicalClassificationService()
