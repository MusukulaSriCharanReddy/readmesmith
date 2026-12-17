"""Templates are plain Markdown files that tell the LLM what README to write.

Each template lives in `src/readmesmith/templates/<name>.md`. The first line is a
comment with a short description, for example:

    <!-- description: A short README with just the essentials -->

The rest of the file is the prompt. You can use these placeholders, and
readmesmith fills them in from the scan:

    $name             project folder name
    $description      the project's own one-line description, if it has one
    $main_language    most used language, e.g. "Python"
    $languages        all languages with file counts
    $dependency_files files like requirements.txt, package.json
    $dependencies     dependency names found in those files
    $entry_points     files the project probably starts from
    $commands         commands the project declares, e.g. "npm start"
    $has_tests        "yes" or "no"
    $test_command     how to run the tests, e.g. "pytest"
    $license          license file name, or "none found"
    $tree             a small folder tree
    $snippets         the first lines of the entry point files

To add a template, drop a new `.md` file in the templates folder. Done!
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from string import Template

from readmesmith.scanner import ProjectInfo

TEMPLATES_DIR = Path(__file__).parent / "templates"
SNIPPET_LINES = 40
MAX_SNIPPET_FILES = 3


@dataclass
class ReadmeTemplate:
    name: str
    description: str
    body: str

    def render(self, info: ProjectInfo) -> str:
        """Fill the placeholders with facts from the scan."""
        return Template(self.body).safe_substitute(template_values(info))


def template_values(info: ProjectInfo) -> dict[str, str]:
    return {
        "name": info.name,
        "description": info.description or "none given",
        "main_language": info.main_language or "unknown",
        "languages": ", ".join(f"{lang} ({n} files)" for lang, n in info.languages.items())
        or "none detected",
        "dependency_files": ", ".join(info.dependency_files) or "none found",
        "dependencies": ", ".join(info.dependencies) or "none found",
        "entry_points": ", ".join(info.entry_points) or "none found",
        "commands": ", ".join(info.commands) or "none found",
        "has_tests": "yes" if info.has_tests else "no",
        "test_command": info.test_command or "unknown",
        "license": info.license_file or "none found",
        "tree": info.tree,
        "snippets": read_snippets(info),
    }


def read_snippets(info: ProjectInfo) -> str:
    """Return the first few lines of each entry point, so the LLM sees real code."""
    parts = []
    for rel in info.entry_points[:MAX_SNIPPET_FILES]:
        path = Path(info.root) / rel
        try:
            lines = path.read_text(errors="ignore").splitlines()[:SNIPPET_LINES]
        except OSError:
            continue
        parts.append(f"--- {rel} ---\n" + "\n".join(lines))
    return "\n\n".join(parts) or "(no entry point files found)"


def _parse(path: Path) -> ReadmeTemplate:
    text = path.read_text(encoding="utf-8")
    description = ""
    first, _, rest = text.partition("\n")
    if first.startswith("<!--") and "description:" in first:
        description = first.split("description:", 1)[1].replace("-->", "").strip()
        text = rest
    return ReadmeTemplate(name=path.stem, description=description, body=text.strip() + "\n")


def list_templates() -> list[ReadmeTemplate]:
    return [_parse(p) for p in sorted(TEMPLATES_DIR.glob("*.md"))]


def get_template(name_or_path: str) -> ReadmeTemplate:
    """Load a built-in template by name, or any `.md` file by path."""
    candidate = Path(name_or_path)
    if candidate.suffix == ".md" and candidate.is_file():
        return _parse(candidate)
    path = TEMPLATES_DIR / f"{name_or_path}.md"
    if not path.is_file():
        available = ", ".join(t.name for t in list_templates())
        raise ValueError(f"Unknown template '{name_or_path}'. Available: {available}")
    return _parse(path)
