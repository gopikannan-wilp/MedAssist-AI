from __future__ import annotations

import json
from io import BytesIO
from pathlib import Path

import torch
from PIL import Image, UnidentifiedImageError
from torch import nn
from torchvision import models, transforms

from app.schemas.medical_image import MedicalImageAnalysisResponse


DISCLAIMER = (
    "This image result is an educational prototype and is not a diagnosis. "
    "Medical images must be reviewed by a qualified healthcare professional."
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_DIR = (
    PROJECT_ROOT
    / "artifacts"
    / "models"
    / "medical-image-mobilenet"
)

MODEL_PATH = MODEL_DIR / "medical_image_mobilenet_v3_small.pt"
METADATA_PATH = MODEL_DIR / "metadata.json"


class MedicalImageAnalysisService:
    def __init__(self) -> None:
        with open(METADATA_PATH, "r", encoding="utf-8") as f:
            metadata = json.load(f)

        self.classes = metadata["classes"]

        self.device = torch.device("cpu")

        self.model = models.mobilenet_v3_small(weights=None)

        self.model.classifier[3] = nn.Linear(
            self.model.classifier[3].in_features,
            len(self.classes),
        )

        state_dict = torch.load(
            MODEL_PATH,
            map_location=self.device,
        )

        self.model.load_state_dict(state_dict)
        self.model.to(self.device)
        self.model.eval()

        self.transform = transforms.Compose(
            [
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406],
                    std=[0.229, 0.224, 0.225],
                ),
            ]
        )

    def analyze(
        self,
        *,
        filename: str,
        content_type: str,
        image_bytes: bytes,
    ) -> MedicalImageAnalysisResponse:

        try:
            image = Image.open(
                BytesIO(image_bytes)
            ).convert("RGB")

        except UnidentifiedImageError as exc:
            raise ValueError(
                "The uploaded file is not a valid JPEG or PNG image."
            ) from exc

        width, height = image.size

        image_tensor = (
            self.transform(image)
            .unsqueeze(0)
            .to(self.device)
        )

        with torch.no_grad():
            logits = self.model(image_tensor)

        probabilities = torch.softmax(
            logits,
            dim=1,
        )

        prediction_id = (
            probabilities.argmax(dim=1).item()
        )

        confidence = probabilities[
            0,
            prediction_id,
        ].item()

        predicted_label = self.classes[
            prediction_id
        ]

        return MedicalImageAnalysisResponse(
            filename=filename,
            content_type=content_type,
            size_bytes=len(image_bytes),
            image_width=width,
            image_height=height,
            image_mode=image.mode,
            predicted_label=predicted_label,
            confidence=round(confidence, 4),
            provider="local-finetuned",
            model_name="medical-image-mobilenet-v3-small",
            disclaimer=DISCLAIMER,
        )


medical_image_analysis_service = MedicalImageAnalysisService()
