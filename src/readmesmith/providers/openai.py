"""OpenAI, and any service with an OpenAI-compatible API (Groq, OpenRouter, LM Studio...)."""

from __future__ import annotations

import os

from readmesmith.providers.base import Provider, ProviderError, post_json
from readmesmith.scanner import ProjectInfo


class OpenAIProvider(Provider):
    name = "openai"
    default_model = "gpt-4o-mini"
    api_key_env = "OPENAI_API_KEY"

    def generate(self, prompt: str, info: ProjectInfo) -> str:
        # Set OPENAI_BASE_URL to use another OpenAI-compatible service.
        base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        data = post_json(
            f"{base_url}/chat/completions",
            {"model": self.model, "messages": [{"role": "user", "content": prompt}]},
            {"Authorization": f"Bearer {self.api_key()}"},
        )
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as err:
            raise ProviderError(f"Unexpected response from OpenAI: {data}") from err
