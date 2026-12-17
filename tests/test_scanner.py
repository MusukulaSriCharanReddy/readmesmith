import pytest

from readmesmith.scanner import scan


def test_detects_python_project(python_project):
    info = scan(python_project)
    assert info.name == "demo-app"
    assert info.main_language == "Python"
    assert "requirements.txt" in info.dependency_files
    assert info.dependencies == ["requests", "flask"]
    assert "main.py" in info.entry_points
    assert info.has_tests
    assert info.license_file == "LICENSE"


def test_ignores_node_modules(python_project):
    info = scan(python_project)
    assert "JavaScript" not in info.languages
    assert "node_modules" not in info.tree


def test_ignores_gitignored_folder_and_file(tmp_path):
    root = tmp_path / "gitignored-app"
    root.mkdir()
    (root / ".gitignore").write_text("generated/\nsecrets.txt\n")
    (root / "main.py").write_text("print('hello')\n")
    generated = root / "generated"
    generated.mkdir()
    (generated / "code.py").write_text("print('generated')\n")
    (root / "secrets.txt").write_text("private\n")

    info = scan(root)

    assert info.languages == {"Python": 1}
    assert info.file_count == 2
    assert "generated/" not in info.tree
    assert "secrets.txt" not in info.tree


def test_detects_node_project(node_project):
    info = scan(node_project)
    assert info.main_language == "JavaScript"
    assert info.dependencies == ["express"]
    assert info.entry_points == ["index.js"]
    assert not info.has_tests


def test_tree_lists_files(python_project):
    tree = scan(python_project).tree
    assert tree.startswith("demo-app/")
    assert "main.py" in tree
    assert "tests/" in tree


def test_missing_folder_raises(tmp_path):
    with pytest.raises(NotADirectoryError):
        scan(tmp_path / "does-not-exist")


def test_to_dict_includes_main_language(python_project):
    assert scan(python_project).to_dict()["main_language"] == "Python"
