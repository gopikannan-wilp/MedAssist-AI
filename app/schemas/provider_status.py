from pydantic import BaseModel


class ProviderConfiguration(BaseModel):
    configured: bool
    model: str


class ProviderStatusResponse(BaseModel):
    requested_provider: str
    fallback_enabled: bool
    providers: dict[str, ProviderConfiguration]
