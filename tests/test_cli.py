from typer.testing import CliRunner

from readmesmith.cli import app
from readmesmith.generator import clean_output

runner = CliRunner()


def test_generate_writes_readme(python_project):
    result = runner.invoke(app, ["generate", str(python_project)])
    assert result.exit_code == 0, result.output
    assert (python_project / "README.md").read_text().startswith("# demo-app")


def test_generate_refuses_to_overwrite(python_project):
    (python_project / "README.md").write_text("keep me")
    result = runner.invoke(app, ["generate", str(python_project)])
    assert result.exit_code == 1
    assert (python_project / "README.md").read_text() == "keep me"


def test_generate_force_overwrites(python_project):
    (python_project / "README.md").write_text("old")
    result = runner.invoke(app, ["generate", str(python_project), "--force"])
    assert result.exit_code == 0
    assert "demo-app" in (python_project / "README.md").read_text()


def test_generate_stdout(python_project):
    result = runner.invoke(app, ["generate", str(python_project), "--stdout"])
    assert result.exit_code == 0
    assert "# demo-app" in result.stdout
    assert not (python_project / "README.md").exists()


def test_generate_show_prompt(python_project, monkeypatch):
    readme = python_project / "README.md"
    readme.write_text("keep me", encoding="utf-8")
    template = python_project / "custom.md"
    template.write_text("Write docs for $name.\n", encoding="utf-8")

    def unexpected_provider(*args, **kwargs):
        raise AssertionError("preview must not call a provider")

    monkeypatch.setattr("readmesmith.generator.get_provider", unexpected_provider)
    args = ["generate", str(python_project), "--show-prompt", "-t", str(template)]
    result = runner.invoke(app, args)

    assert result.exit_code == 0, result.output
    assert result.stdout == "Write docs for demo-app.\n"
    assert readme.read_text(encoding="utf-8") == "keep me"


def test_generate_bad_provider(python_project):
    result = runner.invoke(app, ["generate", str(python_project), "-p", "nope", "--stdout"])
    assert result.exit_code == 1


def test_scan_json(python_project):
    result = runner.invoke(app, ["scan", str(python_project), "--json"])
    assert result.exit_code == 0
    assert '"main_language": "Python"' in result.stdout


def test_list_commands():
    assert "default" in runner.invoke(app, ["templates"]).stdout
    assert "openai" in runner.invoke(app, ["providers"]).stdout


def test_clean_output_strips_fences():
    assert clean_output("```markdown\n# Title\n```") == "# Title\n"
    assert clean_output("# Title") == "# Title\n"
