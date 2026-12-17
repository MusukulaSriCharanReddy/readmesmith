"""The base class every LLM provider extends."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from abc import ABC, abstractmethod

from readmesmith.scanner import ProjectInfo


class ProviderError(RuntimeError):
    """Raised when a provider can't produce a README (missing key, HTTP error...)."""


class Provider(ABC):
    """An LLM provider turns a prompt into README text.

    To add a provider:
      1. Create a new file in this folder with a class that extends `Provider`.
      2. Give it a `name`, a `default_model`, and a `generate` method.
      3. Register it in `providers/__init__.py`.
    """

    name: str = ""
    default_model: str = ""
    api_key_env: str | None = None  # environment variable holding the API key, if any

    def __init__(self, model: str | None = None):
        self.model = model or self.default_model

    @abstractmethod
    def generate(self, prompt: str, info: ProjectInfo) -> str:
        """Return the README Markdown for this prompt."""

    def api_key(self) -> str:
        if not self.api_key_env:
            return ""
        key = os.environ.get(self.api_key_env, "")
        if not key:
            raise ProviderError(
                f"The {self.name} provider needs an API key. "
                f"Set the {self.api_key_env} environment variable and try again."
            )
        return key


def post_json(url: str, payload: dict, headers: dict[str, str], timeout: int = 120) -> dict:
    """Send a JSON POST request and return the JSON response.

    Uses only the standard library, so readmesmith has no SDK dependencies.
    """
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="ignore")[:500]
        raise ProviderError(f"HTTP {err.code} from {url}: {body}") from err
    except urllib.error.URLError as err:
        raise ProviderError(f"Could not reach {url}: {err.reason}") from err
