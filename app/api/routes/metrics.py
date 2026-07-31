from fastapi import APIRouter

from app.core.metrics import metrics_registry

router = APIRouter(
    prefix="/metrics",
    tags=["Monitoring"],
)


@router.get("")
def get_metrics() -> dict:
    return metrics_registry.snapshot()

