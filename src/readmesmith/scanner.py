"""Scan a project folder and collect facts about it.

The scanner never calls an LLM. It only looks at files on disk and returns a
`ProjectInfo` object. Everything else (templates, providers) works from that.

Want to teach readmesmith about a new language or package manager? Add it to
the dictionaries below. That's it!
"""

from __future__ import annotations

import json
import os
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path

# Folders we never look inside.
IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    "venv",
    ".venv",
    "env",
    "__pycache__",
    "dist",
    "build",
    ".idea",
    ".vscode",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "target",
    ".next",
    ".tox",
    "vendor",
    "coverage",
    ".gradle",
}

# File extension -> language name.
LANGUAGES = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".kt": "Kotlin",
    ".rb": "Ruby",
    ".php": "PHP",
    ".cs": "C#",
    ".c": "C",
    ".h": "C",
    ".cpp": "C++",
    ".hpp": "C++",
    ".swift": "Swift",
    ".dart": "Dart",
    ".scala": "Scala",
    ".sh": "Shell",
    ".lua": "Lua",
    ".r": "R",
    ".jl": "Julia",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "CSS",
    ".vue": "Vue",
    ".svelte": "Svelte",
}

# Dependency / build files -> the tool they belong to.
DEPENDENCY_FILES = {
    "requirements.txt": "pip",
    "pyproject.toml": "Python (pyproject)",
    "setup.py": "setuptools",
    "Pipfile": "pipenv",
    "package.json": "npm",
    "Cargo.toml": "Cargo",
    "go.mod": "Go modules",
    "Gemfile": "Bundler",
    "pom.xml": "Maven",
    "build.gradle": "Gradle",
    "composer.json": "Composer",
    "pubspec.yaml": "Dart pub",
    "Dockerfile": "Docker",
}

# Common names for the file a project starts from.
ENTRY_POINT_NAMES = {
    "main.py",
    "app.py",
    "__main__.py",
    "manage.py",
    "cli.py",
    "index.js",
    "server.js",
    "app.js",
    "main.js",
    "main.go",
    "main.rs",
    "Main.java",
    "index.php",
    "main.c",
    "main.cpp",
    "Program.cs",
}

LICENSE_NAMES = {"LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "COPYING"}

MAX_FILES = 5000  # stop scanning huge repos after this many files


def _read_gitignore(root: Path) -> tuple[set[str], set[str]]:
    """Read simple name and directory entries from the root .gitignore file."""
    ignored_names: set[str] = set()
    ignored_dirs: set[str] = set()
    try:
        lines = (root / ".gitignore").read_text(errors="ignore").splitlines()
    except OSError:
        return ignored_names, ignored_dirs

    for line in lines:
        pattern = line.strip()
        if not pattern or pattern.startswith(("#", "!")):
            continue

        directory_only = pattern.endswith("/")
        if directory_only:
            pattern = pattern[:-1]
        if pattern.startswith("/") or "/" in pattern or any(char in pattern for char in "*?[\\"):
            continue
        if directory_only:
            ignored_dirs.add(pattern)
        else:
            ignored_names.add(pattern)

    return ignored_names, ignored_dirs


def _is_gitignored(
    name: str, is_dir: bool, ignored_names: set[str], ignored_dirs: set[str]
) -> bool:
    return name in ignored_names or (is_dir and name in ignored_dirs)


@dataclass
class ProjectInfo:
    """Everything readmesmith learned about a project."""

    name: str
    root: str
    languages: dict[str, int] = field(default_factory=dict)  # language -> file count
    dependency_files: dict[str, str] = field(default_factory=dict)  # file -> tool
    dependencies: list[str] = field(default_factory=list)
    entry_points: list[str] = field(default_factory=list)
    has_tests: bool = False
    license_file: str | None = None
    file_count: int = 0
    tree: str = ""

    @property
    def main_language(self) -> str | None:
        if not self.languages:
            return None
        return max(self.languages, key=self.languages.get)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["main_language"] = self.main_language
        return data


def scan(path: str | os.PathLike) -> ProjectInfo:
    """Scan the folder at `path` and return a `ProjectInfo`."""
    root = Path(path).resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"{root} is not a folder")

    info = ProjectInfo(name=root.name, root=str(root))
    languages: Counter[str] = Counter()
    ignored_names, ignored_dirs = _read_gitignore(root)

    for dirpath, dirnames, filenames in os.walk(root):
        # Edit dirnames in place so os.walk skips ignored folders.
        dirnames[:] = sorted(
            d
            for d in dirnames
            if d not in IGNORED_DIRS
            and not d.startswith(".")
            and not _is_gitignored(d, True, ignored_names, ignored_dirs)
        )
        rel_dir = Path(dirpath).relative_to(root)

        if any(part in {"test", "tests", "spec", "__tests__"} for part in rel_dir.parts):
            info.has_tests = True

        for filename in sorted(filenames):
            if _is_gitignored(filename, False, ignored_names, ignored_dirs):
                continue
            info.file_count += 1
            rel = (rel_dir / filename).as_posix()
            suffix = Path(filename).suffix.lower()

            if suffix in LANGUAGES:
                languages[LANGUAGES[suffix]] += 1
            if filename in DEPENDENCY_FILES and rel_dir == Path("."):
                info.dependency_files[filename] = DEPENDENCY_FILES[filename]
            if filename in ENTRY_POINT_NAMES:
                info.entry_points.append(rel)
            if filename in LICENSE_NAMES and rel_dir == Path("."):
                info.license_file = filename
            if filename.startswith("test_") or filename.endswith(("_test.py", ".test.js")):
                info.has_tests = True

        if info.file_count >= MAX_FILES:
            break

    info.languages = dict(languages.most_common())
    info.dependencies = read_dependencies(root, info.dependency_files)
    info.tree = build_tree(root)
    return info


def read_dependencies(root: Path, dependency_files: dict[str, str]) -> list[str]:
    """Pull dependency names out of the dependency files we know how to read."""
    deps: list[str] = []

    if "requirements.txt" in dependency_files:
        for line in (root / "requirements.txt").read_text(errors="ignore").splitlines():
            line = line.split("#")[0].strip()
            if line and not line.startswith("-"):
                for sep in ("==", ">=", "<=", "~=", ">", "<", "[", ";", " "):
                    line = line.split(sep)[0]
                deps.append(line.strip())

    if "package.json" in dependency_files:
        try:
            pkg = json.loads((root / "package.json").read_text(errors="ignore"))
            deps.extend(pkg.get("dependencies", {}).keys())
        except json.JSONDecodeError:
            pass

    if "pyproject.toml" in dependency_files:
        deps.extend(_pyproject_dependencies(root / "pyproject.toml"))

    # Keep order, drop duplicates.
    return list(dict.fromkeys(d for d in deps if d))


def _pyproject_dependencies(path: Path) -> list[str]:
    try:
        import tomllib  # Python 3.11+
    except ModuleNotFoundError:  # pragma: no cover - older Pythons
        return []
    try:
        data = tomllib.loads(path.read_text(errors="ignore"))
    except tomllib.TOMLDecodeError:
        return []
    names = []
    for spec in data.get("project", {}).get("dependencies", []):
        for sep in ("==", ">=", "<=", "~=", ">", "<", "[", ";", " "):
            spec = spec.split(sep)[0]
        names.append(spec.strip())
    return names


def build_tree(root: Path, max_depth: int = 2, max_entries: int = 40) -> str:
    """Return a small text tree of the project, like the `tree` command."""
    lines = [f"{root.name}/"]
    ignored_names, ignored_dirs = _read_gitignore(root)

    def walk(folder: Path, prefix: str, depth: int) -> None:
        if depth > max_depth or len(lines) >= max_entries:
            return
        visible = (
            p
            for p in folder.iterdir()
            if p.name not in IGNORED_DIRS
            and not p.name.startswith(".")
            and not _is_gitignored(p.name, p.is_dir(), ignored_names, ignored_dirs)
        )
        entries = sorted(
            visible,
            key=lambda p: (p.is_file(), p.name.lower()),
        )
        for i, entry in enumerate(entries):
            if len(lines) >= max_entries:
                lines.append(f"{prefix}...")
                return
            last = i == len(entries) - 1
            branch = "└── " if last else "├── "
            slash = "/" if entry.is_dir() else ""
            lines.append(f"{prefix}{branch}{entry.name}{slash}")
            if entry.is_dir():
                walk(entry, prefix + ("    " if last else "│   "), depth + 1)

    walk(root, "", 1)
    return "\n".join(lines)
