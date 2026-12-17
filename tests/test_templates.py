import pytest

from readmesmith.scanner import scan
from readmesmith.templates import get_template, list_templates


def test_builtin_templates_have_descriptions():
    templates = list_templates()
    assert {"default", "minimal"} <= {t.name for t in templates}
    assert all(t.description for t in templates)


def test_render_fills_placeholders(python_project):
    prompt = get_template("default").render(scan(python_project))
    assert "demo-app" in prompt
    assert "requests, flask" in prompt
    assert "print('hello')" in prompt  # snippet from main.py
    assert "$name" not in prompt


def test_custom_template_from_path(tmp_path, python_project):
    custom = tmp_path / "mine.md"
    custom.write_text("<!-- description: mine -->\nHello $name, cost is $5")
    tpl = get_template(str(custom))
    assert tpl.description == "mine"
    assert tpl.render(scan(python_project)).strip() == "Hello demo-app, cost is $5"


def test_unknown_template():
    with pytest.raises(ValueError, match="Unknown template"):
        get_template("nope")
