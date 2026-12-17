"""Anthropic's Claude models."""

from __future__ import annotations

from readmesmith.providers.base import Provider, ProviderError, post_json
from readmesmith.scanner import ProjectInfo


class AnthropicProvider(Provider):
    name = "anthropic"
    default_model = "claude-sonnet-5-5"
    api_key_env = "ANTHROPIC_API_KEY"

    def generate(self, prompt: str, info: ProjectInfo) -> str:
        data = post_json(
            "https://api.anthropic.com/v1/messages",
            {
                "model": self.model,
                "max_tokens": 4096,
                "messages": [{"role": "user", "content": prompt}],
            },
            {"x-api-key": self.api_key(), "anthropic-version": "2023-06-01"},
        )
        try:
            return "".join(block["text"] for block in data["content"] if block["type"] == "text")
        except (KeyError, TypeError) as err:
            raise ProviderError(f"Unexpected response from Anthropic: {data}") from err
