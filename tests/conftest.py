import json

import pytest


@pytest.fixture
def python_project(tmp_path):
    """A tiny fake Python project to scan."""
    root = tmp_path / "demo-app"
    root.mkdir()
    (root / "main.py").write_text("def main():\n    print('hello')\n")
    (root / "requirements.txt").write_text("requests>=2.0\n# a comment\nflask==3.0\n")
    (root / "LICENSE").write_text("MIT")
    (root / "tests").mkdir()
    (root / "tests" / "test_main.py").write_text("def test_ok():\n    assert True\n")
    (root / "node_modules").mkdir()
    (root / "node_modules" / "junk.js").write_text("ignored")
    return root


@pytest.fixture
def node_project(tmp_path):
    root = tmp_path / "web"
    root.mkdir()
    (root / "index.js").write_text("console.log('hi')\n")
    (root / "package.json").write_text(json.dumps({"dependencies": {"express": "^4"}}))
    return root
