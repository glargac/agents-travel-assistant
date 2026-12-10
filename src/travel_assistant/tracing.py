"""Optional observability backends. Both are off by default and can run at the same time.

- Phoenix (local):  TRACING=on            -> OpenInference spans over OpenTelemetry.
- LangSmith (cloud): LANGSMITH_TRACING=on -> LangChain's built-in tracer, enabled by env vars.
  NOTE: LangSmith uploads prompts and responses to LangSmith's servers.
Observability must never break the app, so every setup function swallows and logs errors.
"""
import logging
import os

from .config import get_settings

log = logging.getLogger(__name__)


def setup_phoenix() -> bool:
    s = get_settings()
    if s.tracing != "on":
        return False
    try:
        from openinference.instrumentation.langchain import LangChainInstrumentor
        from phoenix.otel import register

        provider = register(project_name=s.phoenix_project, endpoint=s.phoenix_endpoint, batch=True)
        LangChainInstrumentor().instrument(tracer_provider=provider)
        log.info("Phoenix tracing on -> %s (project %s)", s.phoenix_endpoint, s.phoenix_project)
        return True
    except Exception:
        log.exception("Phoenix setup failed; continuing without it")
        return False


def setup_langsmith() -> bool:
    """LangChain reads LANGSMITH_* from os.environ (not from our Settings), so export them."""
    s = get_settings()
    if s.langsmith_tracing != "on":
        return False
    if not s.langsmith_api_key:
        log.warning("LANGSMITH_TRACING=on but LANGSMITH_API_KEY is empty; LangSmith disabled")
        return False
    os.environ["LANGSMITH_TRACING"] = "true"
    os.environ["LANGSMITH_API_KEY"] = s.langsmith_api_key
    os.environ["LANGSMITH_PROJECT"] = s.langsmith_project
    os.environ["LANGSMITH_ENDPOINT"] = s.langsmith_endpoint
    log.info("LangSmith tracing on (project %s)", s.langsmith_project)
    return True


def setup_tracing() -> dict[str, bool]:
    """Enable every configured backend; returns which ones are active."""
    return {"phoenix": setup_phoenix(), "langsmith": setup_langsmith()}
