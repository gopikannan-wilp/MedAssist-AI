from fastapi import APIRouter

from app.providers.provider_factory import provider_status
from app.schemas.provider_status import ProviderStatusResponse

router = APIRouter(
    prefix="/api/v1/providers",
    tags=["AI Providers"],
)


@router.get(
    "/status",
    response_model=ProviderStatusResponse,
    summary="Show configured AI providers and models",
)
def get_provider_status() -> ProviderStatusResponse:
    return ProviderStatusResponse(**provider_status())
