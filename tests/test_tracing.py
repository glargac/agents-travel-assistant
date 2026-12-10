from travel_assistant import tracing
from travel_assistant.config import Settings


def _use(monkeypatch, **kw):
    monkeypatch.setattr(tracing, "get_settings", lambda: Settings(_env_file=None, **kw))


def test_langsmith_off_by_default(monkeypatch):
    _use(monkeypatch)
    assert tracing.setup_langsmith() is False


def test_langsmith_needs_key(monkeypatch):
    _use(monkeypatch, langsmith_tracing="on", langsmith_api_key="")
    assert tracing.setup_langsmith() is False


def test_langsmith_exports_env(monkeypatch):
    _use(monkeypatch, langsmith_tracing="on", langsmith_api_key="k", langsmith_project="p")
    monkeypatch.delenv("LANGSMITH_TRACING", raising=False)
    assert tracing.setup_langsmith() is True
    import os
    assert os.environ["LANGSMITH_TRACING"] == "true" and os.environ["LANGSMITH_PROJECT"] == "p"
    monkeypatch.delenv("LANGSMITH_TRACING"); monkeypatch.delenv("LANGSMITH_API_KEY")
    monkeypatch.delenv("LANGSMITH_PROJECT"); monkeypatch.delenv("LANGSMITH_ENDPOINT")
