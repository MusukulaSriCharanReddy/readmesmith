"""A provider that needs no AI at all. Great for trying readmesmith and for tests."""

from __future__ import annotations

from readmesmith.providers.base import Provider
from readmesmith.scanner import ProjectInfo

INSTALL_COMMANDS = {
    "requirements.txt": "pip install -r requirements.txt",
    "pyproject.toml": "pip install .",
    "package.json": "npm install",
    "Cargo.toml": "cargo build",
    "go.mod": "go mod download",
    "Gemfile": "bundle install",
    "composer.json": "composer install",
    "pom.xml": "mvn install",
}

RUN_COMMANDS = {
    ".py": "python {path}",
    ".js": "node {path}",
    ".go": "go run {path}",
    ".rs": "cargo run",
    ".rb": "ruby {path}",
    ".php": "php {path}",
}


class OfflineProvider(Provider):
    """Builds a basic README straight from the scan results. The prompt is ignored."""

    name = "offline"
    default_model = "none"

    def generate(self, prompt: str, info: ProjectInfo) -> str:
        lines = [f"# {info.name}", ""]
        lang = info.main_language
        if info.description:
            lines += [info.description, ""]
        else:
            lines += [f"A {lang} project." if lang else "A software project.", ""]

        if info.languages:
            lines += ["## Built with", ""]
            lines += [f"- {language}" for language in info.languages]
            lines.append("")

        installs = [cmd for f, cmd in INSTALL_COMMANDS.items() if f in info.dependency_files]
        if installs:
            lines += ["## Installation", "", "```bash", *installs, "```", ""]

        # Prefer commands the project declares; fall back to guessing from entry points.
        runs = list(info.commands)
        for entry in [] if runs else info.entry_points[:3]:
            suffix = "." + entry.rsplit(".", 1)[-1] if "." in entry else ""
            if suffix in RUN_COMMANDS:
                runs.append(RUN_COMMANDS[suffix].format(path=entry))
        if runs:
            lines += ["## Usage", "", "```bash", *dict.fromkeys(runs), "```", ""]

        lines += ["## Project structure", "", "```", info.tree, "```", ""]

        if info.has_tests:
            if info.test_command:
                lines += ["## Running tests", "", "```bash", info.test_command, "```", ""]
            else:
                lines += ["## Running tests", "", "See the tests folder for how to run them.", ""]

        lines += [
            "## Contributing",
            "",
            "Contributions are welcome! Open an issue or a pull request.",
            "",
        ]
        if info.license_file:
            lines += ["## License", "", f"See [{info.license_file}]({info.license_file}).", ""]

        return "\n".join(lines)
