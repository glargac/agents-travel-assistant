"""LLM factory: Gemini first, Ollama as automatic fallback."""
import logging

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama

from .config import get_settings

log = logging.getLogger(__name__)


def _gemini() -> BaseChatModel:
    s = get_settings()
    return ChatGoogleGenerativeAI(
        model=s.gemini_model, google_api_key=s.google_api_key, temperature=0.3, max_retries=1
    )


def _ollama() -> BaseChatModel:
    s = get_settings()
    return ChatOllama(model=s.ollama_model, base_url=s.ollama_base_url, temperature=0.3)


def get_llm() -> BaseChatModel:
    """Return the primary model; on any error LangChain retries the call on the fallback.

    `with_fallbacks` wraps the Runnable, so it also works after `with_structured_output`
    is applied on each side (see `structured`).
    """
    s = get_settings()
    if s.llm_primary == "ollama" or not s.google_api_key:
        if s.llm_primary == "gemini":
            log.warning("GOOGLE_API_KEY not set; using Ollama only.")
        return _ollama()
    return _gemini().with_fallbacks([_ollama()])  # type: ignore[return-value]


def structured(schema: type):
    """LLM that returns an instance of a Pydantic `schema`, with fallback per provider."""
    s = get_settings()
    if s.llm_primary == "ollama" or not s.google_api_key:
        return _ollama().with_structured_output(schema)
    return _gemini().with_structured_output(schema).with_fallbacks(
        [_ollama().with_structured_output(schema)]
    )
