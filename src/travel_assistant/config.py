"""Application settings, loaded from environment variables / .env."""
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    google_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1:8b"
    llm_primary: Literal["gemini", "ollama"] = "gemini"
    tracing: Literal["on", "off"] = "off"
    phoenix_endpoint: str = "http://localhost:6006/v1/traces"
    phoenix_project: str = "travel-assistant"
    langsmith_tracing: Literal["on", "off"] = "off"
    langsmith_api_key: str = ""
    langsmith_project: str = "travel-assistant"
    langsmith_endpoint: str = "https://api.smith.langchain.com"
    database_url: str = "postgresql://postgres:postgres@localhost:5433/travel_assistant"


@lru_cache
def get_settings() -> Settings:
    """Cached so .env is parsed once per process."""
    return Settings()
