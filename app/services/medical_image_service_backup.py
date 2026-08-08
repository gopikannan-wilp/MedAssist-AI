from __future__ import annotations

from io import BytesIO

from PIL import Image, ImageStat, UnidentifiedImageError

from app.schemas.medical_image import MedicalImageAnalysisResponse

DISCLAIMER = (
    "This image result is an educational prototype and is not a diagnosis. "
    "Medical images must be reviewed by a qualified healthcare professional."
)


class MedicalImageAnalysisService:
    def analyze(
        self,
        *,
        filename: str,
        content_type: str,
        image_bytes: bytes,
    ) -> MedicalImageAnalysisResponse:
        try:
            image = Image.open(BytesIO(image_bytes))
            image.verify()
            image = Image.open(BytesIO(image_bytes)).convert("RGB")
        except UnidentifiedImageError as exc:
            raise ValueError(
                "The uploaded file is not a valid JPEG or PNG image."
            ) from exc

        width, height = image.size
        mean_brightness = sum(ImageStat.Stat(image).mean) / 3

        if mean_brightness < 85:
            predicted_label = "low-brightness medical image"
            confidence = 0.62
        elif mean_brightness > 170:
            predicted_label = "high-brightness medical image"
            confidence = 0.62
        else:
            predicted_label = "normal-brightness medical image"
            confidence = 0.58

        return MedicalImageAnalysisResponse(
            filename=filename,
            content_type=content_type,
            size_bytes=len(image_bytes),
            image_width=width,
            image_height=height,
            image_mode=image.mode,
            predicted_label=predicted_label,
            confidence=confidence,
            provider="local-baseline",
            model_name="mediassist-image-baseline-v1",
            disclaimer=DISCLAIMER,
        )


medical_image_analysis_service = MedicalImageAnalysisService()
