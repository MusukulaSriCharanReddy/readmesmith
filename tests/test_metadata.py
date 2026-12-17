import json

from readmesmith.providers import get_provider
from readmesmith.scanner import scan


def test_pyproject_description_commands_and_tests(tmp_path):
    root = tmp_path / "tool"
    root.mkdir()
    (root / "pyproject.toml").write_text(
        '[project]\nname = "tool"\ndescription = "Does a useful thing."\n'
        'dependencies = ["click>=8", "rich"]\n'
        '[project.scripts]\ntool = "tool.cli:main"\n'
    )
    (root / "tests").mkdir()
    (root / "tests" / "test_tool.py").write_text("def test_x():\n    pass\n")

    info = scan(root)
    assert info.description == "Does a useful thing."
    assert info.dependencies == ["click", "rich"]
    assert info.commands == ["tool --help"]
    assert info.test_command == "pytest"


def test_package_json_scripts(tmp_path):
    root = tmp_path / "site"
    root.mkdir()
    (root / "package.json").write_text(
        json.dumps(
            {
                "description": "A tiny website.",
                "scripts": {"start": "node index.js", "dev": "vite", "test": "jest", "lint": "x"},
            }
        )
    )
    info = scan(root)
    assert info.description == "A tiny website."
    assert info.commands == ["npm start", "npm run dev"]
    assert info.test_command == "npm test"


def test_cargo_and_go(tmp_path):
    rust = tmp_path / "rusty"
    rust.mkdir()
    (rust / "Cargo.toml").write_text('[package]\nname = "rusty"\ndescription = "Fast."\n')
    info = scan(rust)
    assert info.description == "Fast."
    assert info.commands == ["cargo run"]
    assert info.test_command == "cargo test"

    go = tmp_path / "gopher"
    go.mkdir()
    (go / "go.mod").write_text("module example.com/gopher\n")
    assert scan(go).test_command == "go test ./..."


def test_broken_files_are_ignored(tmp_path):
    root = tmp_path / "broken"
    root.mkdir()
    (root / "pyproject.toml").write_text("this is = = not toml")
    (root / "package.json").write_text("{not json")
    info = scan(root)
    assert info.description == ""
    assert info.commands == []
    assert info.test_command == ""


def test_no_test_command_without_tests(python_project):
    (python_project / "tests" / "test_main.py").unlink()
    (python_project / "tests").rmdir()
    assert scan(python_project).test_command == ""


def test_offline_readme_uses_metadata(tmp_path):
    root = tmp_path / "tool"
    root.mkdir()
    (root / "pyproject.toml").write_text(
        '[project]\nname = "tool"\ndescription = "Does a useful thing."\n'
        '[project.scripts]\ntool = "tool.cli:main"\n'
    )
    (root / "main.py").write_text("print('hi')\n")
    (root / "test_main.py").write_text("def test_x():\n    pass\n")

    text = get_provider("offline").generate("", scan(root))
    assert "Does a useful thing." in text
    assert "tool --help" in text
    assert "python main.py" not in text  # declared commands win over guesses
    assert "```bash\npytest\n```" in text
