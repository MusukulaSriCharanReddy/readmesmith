"""All the LLM providers readmesmith knows about.

Adding a provider? Import it here and add it to PROVIDERS.
"""

from __future__ import annotations

from readmesmith.providers.anthropic import AnthropicProvider
from readmesmith.providers.base import Provider, ProviderError
from readmesmith.providers.offline import OfflineProvider
from readmesmith.providers.ollama import OllamaProvider
from readmesmith.providers.openai import OpenAIProvider

PROVIDERS: dict[str, type[Provider]] = {
    p.name: p for p in (OfflineProvider, OpenAIProvider, AnthropicProvider, OllamaProvider)
}


def get_provider(name: str, model: str | None = None) -> Provider:
    try:
        return PROVIDERS[name](model=model)
    except KeyError:
        available = ", ".join(PROVIDERS)
        raise ValueError(f"Unknown provider '{name}'. Available: {available}") from None


__all__ = ["PROVIDERS", "Provider", "ProviderError", "get_provider"]
