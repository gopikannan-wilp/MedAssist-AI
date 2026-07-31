from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.schemas.medical_image import MedicalImageAnalysisResponse
from app.services.medical_image_service import (
    medical_image_analysis_service,
)

router = APIRouter(
    prefix="/api/v1",
    tags=["Medical Image Analysis"],
)

_ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
}

_MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024


@router.post(
    "/analyze-medical-image",
    response_model=MedicalImageAnalysisResponse,
    summary="Analyze an uploaded medical image",
)
async def analyze_medical_image(
    image: Annotated[UploadFile, File(...)],
) -> MedicalImageAnalysisResponse:
    if image.content_type not in _ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only JPEG and PNG images are supported.",
        )

    image_bytes = await image.read()

    if not image_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded image is empty.",
        )

    if len(image_bytes) > _MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="The image must not exceed 5 MB.",
        )

    try:
        return medical_image_analysis_service.analyze(
            filename=image.filename or "uploaded-image",
            content_type=image.content_type,
            image_bytes=image_bytes,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
