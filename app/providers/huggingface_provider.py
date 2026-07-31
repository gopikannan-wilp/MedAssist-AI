from __future__ import annotations

import os
import time

from app.providers.base import AIProvider, ProviderResponse


class HuggingFaceProvider(AIProvider):
    @property
    def name(self) -> str:
        return "huggingface"

    @property
    def model_name(self) -> str:
        return os.getenv(
            "HF_TEXT_MODEL",
            "mistralai/Mistral-7B-Instruct-v0.3",
        )

    def is_configured(self) -> bool:
        return bool(os.getenv("HF_TOKEN", "").strip())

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
            raise RuntimeError("HF_TOKEN is not configured.")

        from huggingface_hub import InferenceClient

        client = InferenceClient(
            model=self.model_name,
            token=os.environ["HF_TOKEN"],
        )

        started = time.perf_counter()

        response = client.chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )

        latency_ms = (time.perf_counter() - started) * 1000
        text = response.choices[0].message.content or ""
        usage = getattr(response, "usage", None)

        return ProviderResponse(
            text=text.strip(),
            provider=self.name,
            model_name=self.model_name,
            prompt_version=prompt_version,
            latency_ms=round(latency_ms, 3),
            input_tokens=getattr(usage, "prompt_tokens", None),
            output_tokens=getattr(usage, "completion_tokens", None),
        )
