from app.middleware.request_logger import RequestLoggingMiddleware

from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.core.config import get_settings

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


@app.get("/", tags=["Root"])
def root() -> dict[str, str]:
    return {
        "message": "Welcome to MediAssist AI",
        "documentation": "/docs",
        "health": "/health",
    }
