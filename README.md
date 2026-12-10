# Travel Planning Assistant

Multi-agent travel planner: **LangGraph + MCP + Supervisor + Guardrails + Human-in-the-Loop**.
Gemini is the primary LLM, Ollama the automatic fallback; checkpoints live in a local Postgres (Docker).
Weather (Open-Meteo), hotels (DuckDuckGo) and airports (`airportsdata`) need **no API keys**.

## Run it
```bash
uv venv && uv pip install -e ".[dev]"
cp .env.example .env            # fill GOOGLE_API_KEY and DATABASE_URL (password stays local)
# Postgres: use your existing container, or `POSTGRES_PASSWORD=... docker compose up -d`
# Create the DB once:  CREATE DATABASE travel_assistant;
uvicorn travel_assistant.api.main:app --reload     # http://127.0.0.1:8000
pytest && ruff check .
```
Offline/dev without Gemini: set `LLM_PRIMARY=ollama` (and `ollama pull llama3.1:8b`).

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the design walkthrough and interview talking points.

## Observability
`docker-compose up -d phoenix` then set `TRACING=on` in `.env`; open http://localhost:6006 (project `travel-assistant`).
The workflow diagram is shown on the app's home page.
