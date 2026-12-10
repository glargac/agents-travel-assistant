# CLAUDE.md — Travel Planning Assistant

## Purpose
Interview-ready portfolio project: a multi-agent travel planner built with
**LangGraph + MCP + Supervisor + Guardrails + Human-in-the-Loop (HITL)**.
Based on `entbappy/Multi-Agent-System-using-LangGraph-MCP-Supervisor-Guardrails-HITL`,
re-architected for a local stack. The owner must be able to **explain every line** —
favor clarity over cleverness.

## Stack
- Python 3.11+, managed with `uv` (`.venv/`), config in `pyproject.toml`
- LLM: **Gemini (primary)** via `langchain-google-genai`, **Ollama (fallback)** via `langchain-ollama`
- Orchestration: LangGraph (async), checkpoints in **PostgreSQL running in local Docker**
- Tools: MCP servers (stdio) loaded with `langchain-mcp-adapters`; keyless data sources
  (Open-Meteo, DuckDuckGo, `airportsdata`)
- API/UI: FastAPI + Jinja2

## Layout
```
src/travel_assistant/
  config.py        settings from .env (pydantic-settings)
  llm.py           Gemini -> Ollama fallback factory
  state.py         TravelState (graph state)
  schemas.py       Pydantic models for structured LLM output
  prompts.py       all prompt text
  guardrails.py    input guardrail (rules + LLM) and output guardrail
  agents/          one file per graph node
  graph.py         graph wiring + routing functions
  persistence.py   async Postgres checkpointer
  service.py       start / resume use-cases (called by the API)
  mcp_servers/     our own MCP servers (weather, flights, hotels)
  mcp_client.py    MultiServerMCPClient config
  api/             FastAPI app, templates, static
tests/             pytest (no network, no real LLM)
docs/ARCHITECTURE.md
```

## Rules
- **Language:** all code, comments, docs, commits and UI text in **English**.
  Chat replies to the owner may be in Spanish if they write in Spanish.
- **Secrets:** never read, print, commit or hard-code `.env` values. Use `.env.example` with placeholders.
- **Async everywhere** in graph nodes (`async def`, `ainvoke`). No `asyncio.run` or `nest_asyncio`.
- **Structured output** (Pydantic + `with_structured_output`) instead of hand-parsing JSON.
- **Prompts** live in `prompts.py`, not inline in agents.
- **Fail safe, not silent:** tool/LLM failures are logged (`logging`, not `print`) and surfaced in state.
  Guardrail errors fail **closed** for the output guardrail and **open** only with a logged warning for the input one.
- Keep functions small, typed, with a one-line docstring on every node explaining *why* it exists.
- Add or update a test for every behavior change; run `pytest` and `ruff check` before declaring done.
- Don't add dependencies without saying why. Don't commit or push unless asked.
- **Docker runtime is Colima** (start with `colima start`); Postgres runs in Docker on host port **5433**.
  Stop with `docker compose down` and **never `-v`** (the volume holds checkpoints/data).
- Ask before destructive actions (dropping tables, deleting volumes, `docker compose down -v`).

## Commands
```
uv pip install -e ".[dev]"
uvicorn travel_assistant.api.main:app --reload
pytest
ruff check .
```
