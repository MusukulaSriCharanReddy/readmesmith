"""Glue code: scan -> fill template -> ask provider -> clean up the answer."""

from __future__ import annotations

from readmesmith.providers import get_provider
from readmesmith.scanner import ProjectInfo, scan
from readmesmith.templates import get_template


def prepare_prompt(path: str, template: str) -> tuple[str, ProjectInfo]:
    """Render the prompt and return the project information used to fill it."""
    info = scan(path)
    return get_template(template).render(info), info


def generate_readme(
    path: str,
    provider: str = "offline",
    model: str | None = None,
    template: str = "default",
) -> tuple[str, ProjectInfo]:
    """Return the README text and the scan results for the project at `path`."""
    prompt, info = prepare_prompt(path, template)
    text = get_provider(provider, model).generate(prompt, info)
    return clean_output(text), info


def clean_output(text: str) -> str:
    """LLMs sometimes wrap the whole README in ```markdown fences. Remove them."""
    text = text.strip()
    lines = text.splitlines()
    if len(lines) >= 2 and lines[0].startswith("```") and lines[-1].strip() == "```":
        text = "\n".join(lines[1:-1]).strip()
    return text + "\n"
