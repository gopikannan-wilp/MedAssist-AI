from __future__ import annotations

import os
import time

from app.providers.base import AIProvider, ProviderResponse


class OpenAIProvider(AIProvider):
    @property
    def name(self) -> str:
        return "openai"

    @property
    def model_name(self) -> str:
        return os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    def is_configured(self) -> bool:
        return bool(os.getenv("OPENAI_API_KEY", "").strip())

    def generate(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        prompt_version: str,
        temperature: float = 0.2,
        max_tokens: int = 500,
    ) -> ProviderResponse:
        if not self.is_configured():
            raise RuntimeError("OPENAI_API_KEY is not configured.")

        from openai import OpenAI

        client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        started = time.perf_counter()

        response = client.responses.create(
            model=self.model_name,
            instructions=system_prompt,
            input=user_prompt,
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

        latency_ms = (time.perf_counter() - started) * 1000
        usage = getattr(response, "usage", None)

        return ProviderResponse(
            text=response.output_text.strip(),
            provider=self.name,
            model_name=self.model_name,
            prompt_version=prompt_version,
            latency_ms=round(latency_ms, 3),
            input_tokens=getattr(usage, "input_tokens", None),
            output_tokens=getattr(usage, "output_tokens", None),
        )
