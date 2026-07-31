from __future__ import annotations

import os

from app.providers.base import AIProvider
from app.providers.huggingface_provider import HuggingFaceProvider
from app.providers.openai_provider import OpenAIProvider


def get_requested_provider() -> str:
    return os.getenv("AI_PROVIDER", "local").strip().lower()


def get_text_provider() -> AIProvider | None:
    requested = get_requested_provider()

    if requested == "openai":
        provider = OpenAIProvider()
        return provider if provider.is_configured() else None

    if requested in {"huggingface", "hf"}:
        provider = HuggingFaceProvider()
        return provider if provider.is_configured() else None

    return None


def provider_status() -> dict[str, object]:
    openai = OpenAIProvider()
    huggingface = HuggingFaceProvider()

    return {
        "requested_provider": get_requested_provider(),
        "fallback_enabled": True,
        "providers": {
            "openai": {
                "configured": openai.is_configured(),
                "model": openai.model_name,
            },
            "huggingface": {
                "configured": huggingface.is_configured(),
                "model": huggingface.model_name,
            },
            "local": {
                "configured": True,
                "model": "MediAssist deterministic baselines",
            },
        },
    }
