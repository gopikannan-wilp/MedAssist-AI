from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.medical_classification import (
    router as medical_classification_router,
)
from app.api.routes.medical_image import router as medical_image_router
from app.api.routes.medical_question import router as medical_question_router
from app.api.routes.metrics import router as metrics_router
from app.api.routes.prescription import router as prescription_router
from app.api.routes.providers import router as providers_router
from app.api.routes.summarization import router as summarization_router
from app.core.config import get_settings
from app.middleware.request_logger import RequestLoggingMiddleware

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "API-driven healthcare AI platform created for the "
        "BITS Pilani API-driven Cloud Native Solutions Assignment II."
    ),
)

app.add_middleware(RequestLoggingMiddleware)

app.include_router(health_router)
app.include_router(metrics_router)
app.include_router(medical_question_router)
app.include_router(summarization_router)
app.include_router(prescription_router)
app.include_router(medical_classification_router)
app.include_router(medical_image_router)
app.include_router(providers_router)


@app.get("/", tags=["Root"])
def root() -> dict[str, str]:
    return {
        "message": "Welcome to MediAssist AI",
        "documentation": "/docs",
        "health": "/health",
        "metrics": "/metrics",
    }

