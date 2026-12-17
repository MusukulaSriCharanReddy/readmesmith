"""Ollama runs open models on your own computer. Free, and no API key needed."""

from __future__ import annotations

import os

from readmesmith.providers.base import Provider, ProviderError, post_json
from readmesmith.scanner import ProjectInfo


class OllamaProvider(Provider):
    name = "ollama"
    default_model = "llama3.2"

    def generate(self, prompt: str, info: ProjectInfo) -> str:
        host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
        data = post_json(
            f"{host}/api/generate",
            {"model": self.model, "prompt": prompt, "stream": False},
            {},
            timeout=600,
        )
        if "response" not in data:
            raise ProviderError(f"Unexpected response from Ollama: {data}")
        return data["response"]
