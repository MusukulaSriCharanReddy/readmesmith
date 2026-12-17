"""Read project metadata: a description, how to run it, and how to test it.

These facts make READMEs much better, with or without an LLM. Each helper
looks at the dependency files the scanner found and returns plain strings.

Know another place a project describes itself? Add it here, with a test in
`tests/test_metadata.py`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover - Python 3.10
    import tomli as tomllib


def load_toml(path: Path) -> dict:
    """Read a TOML file, returning {} if it's missing or broken."""
    try:
        return tomllib.loads(path.read_text(encoding="utf-8", errors="ignore"))
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def load_json(path: Path) -> dict:
    """Read a JSON file, returning {} if it's missing or broken."""
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def read_description(root: Path, dependency_files: dict[str, str]) -> str:
    """Return the project's own one-line description, if it has one."""
    if "pyproject.toml" in dependency_files:
        desc = load_toml(root / "pyproject.toml").get("project", {}).get("description")
        if desc:
            return str(desc).strip()
    if "package.json" in dependency_files:
        desc = load_json(root / "package.json").get("description")
        if desc:
            return str(desc).strip()
    if "Cargo.toml" in dependency_files:
        desc = load_toml(root / "Cargo.toml").get("package", {}).get("description")
        if desc:
            return str(desc).strip()
    return ""


def read_commands(root: Path, dependency_files: dict[str, str]) -> list[str]:
    """Return commands the project declares for running it."""
    commands: list[str] = []
    if "pyproject.toml" in dependency_files:
        scripts = load_toml(root / "pyproject.toml").get("project", {}).get("scripts", {})
        commands.extend(f"{name} --help" for name in scripts)
    if "package.json" in dependency_files:
        scripts = load_json(root / "package.json").get("scripts", {})
        for name in scripts:
            if name == "start":
                commands.append("npm start")
            elif name in ("dev", "build", "serve"):
                commands.append(f"npm run {name}")
    if "Cargo.toml" in dependency_files:
        commands.append("cargo run")
    return list(dict.fromkeys(commands))


def guess_test_command(
    root: Path, dependency_files: dict[str, str], dependencies: list[str], has_tests: bool
) -> str:
    """Return the command that probably runs the project's tests, or ""."""
    if "package.json" in dependency_files:
        if "test" in load_json(root / "package.json").get("scripts", {}):
            return "npm test"
    if "Cargo.toml" in dependency_files:
        return "cargo test"
    if "go.mod" in dependency_files:
        return "go test ./..."
    if not has_tests:
        return ""
    # pytest also runs unittest-style tests, so it's a safe default for Python.
    python_files = {"requirements.txt", "pyproject.toml", "setup.py", "Pipfile"}
    if python_files & dependency_files.keys() or "pytest" in dependencies:
        return "pytest"
    return ""
