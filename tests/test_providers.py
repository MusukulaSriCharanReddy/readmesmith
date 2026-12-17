import pytest

from readmesmith.providers import PROVIDERS, ProviderError, get_provider
from readmesmith.providers import anthropic as anthropic_module
from readmesmith.providers import openai as openai_module
from readmesmith.scanner import scan


def test_offline_provider_builds_readme(python_project):
    text = get_provider("offline").generate("ignored", scan(python_project))
    assert text.startswith("# demo-app")
    assert "pip install -r requirements.txt" in text
    assert "python main.py" in text
    assert "## License" in text


def test_unknown_provider():
    with pytest.raises(ValueError, match="Unknown provider"):
        get_provider("nope")


def test_missing_api_key(monkeypatch, python_project):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(ProviderError, match="OPENAI_API_KEY"):
        get_provider("openai").generate("hi", scan(python_project))


def test_openai_provider_parses_response(monkeypatch, python_project):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    calls = {}

    def fake_post(url, payload, headers, timeout=120):
        calls.update(url=url, payload=payload, headers=headers)
        return {"choices": [{"message": {"content": "# Hi"}}]}

    monkeypatch.setattr(openai_module, "post_json", fake_post)
    text = get_provider("openai", model="my-model").generate("prompt", scan(python_project))
    assert text == "# Hi"
    assert calls["payload"]["model"] == "my-model"
    assert calls["headers"]["Authorization"] == "Bearer test-key"


def test_anthropic_provider_parses_response(monkeypatch, python_project):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr(
        anthropic_module,
        "post_json",
        lambda *a, **k: {"content": [{"type": "text", "text": "# Hello"}]},
    )
    assert get_provider("anthropic").generate("p", scan(python_project)) == "# Hello"


def test_every_provider_has_a_default_model():
    for cls in PROVIDERS.values():
        assert cls.name and cls.default_model
