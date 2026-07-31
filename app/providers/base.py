from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class ProviderResponse:
    text: str
    provider: str
    model_name: str
    prompt_version: str
    latency_ms: float
    input_tokens: int | None = None
    output_tokens: int | None = None


class AIProvider(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Return the provider name."""

    @abstractmethod
    def is_configured(self) -> bool:
        """Return whether credentials and required settings are available."""

    @abstractmethod
    def generate(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        prompt_version: str,
        temperature: float = 0.2,
        max_tokens: int = 500,
    ) -> ProviderResponse:
        """Generate a text response."""
