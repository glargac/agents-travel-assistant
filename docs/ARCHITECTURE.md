# Architecture walkthrough

## Flow
```
START → supervisor ─ blocked ─────────────────────────────→ END
            │
            └ selected ⇒ [flight ∥ hotel ∥ weather]  (parallel fan-out)
                              ↓ fan-in
                           budget → itinerary → human_approval (interrupt)
                                        ↑              │ approved ─→ final (+ output guardrail) → END
                                        └─ feedback ───┘ rejected (max 2 revisions)
```

## Concepts, mapped to code
| Concept | Where | Why it matters |
|---|---|---|
| **State + reducers** | `state.py` | Nodes return *partial updates*. `messages` and `llm_calls` use `operator.add` so parallel nodes can write the same key without conflict. |
| **Supervisor pattern** | `agents/supervisor.py`, `graph.py:route_after_supervisor` | One LLM call picks specialists and extracts constraints (structured output, `schemas.py`). Conditional edge returns a *list* of nodes → parallel execution. |
| **Guardrails** | `guardrails.py` | Layered: regex rules (free, deterministic) → LLM verdict. Input fails *open* (logged), output fails *closed*. |
| **MCP** | `mcp_servers/*`, `mcp_client.py` | Tools are separate stdio processes speaking the Model Context Protocol; the agent code only knows tool names. Swap a server without touching agents. |
| **HITL** | `agents/itinerary.py:human_approval` | `interrupt()` pauses the graph and persists state in Postgres; `Command(resume=...)` continues it, even after a server restart. |
| **Checkpointer** | `service.py` | `AsyncPostgresSaver` keyed by `thread_id`. |
| **LLM fallback** | `llm.py` | `.with_fallbacks()` retries on Ollama if Gemini errors (quota, outage). |

## Changes vs. the original repo (good interview material)
1. Async end-to-end (no `asyncio.run` + `nest_asyncio` hack).
2. Parallel specialists instead of a sequential chain.
3. Pydantic structured output instead of parsing JSON by hand.
4. Output guardrail + injection rules (original had only an input check).
5. Supervisor-extracted destination replaces a regex; revision loop is bounded.
6. Package layout, prompts in one file, tests with fake LLM/tools, keyless data sources.

## Known limits / next steps
- Not yet run against real Gemini and Postgres in CI; unit tests use fakes.
- No streaming of node progress to the UI (use `astream(stream_mode="updates")` + SSE).
- Trip history table and auth are not implemented.

## Observability
- `tracing.py` turns on OpenInference instrumentation for LangChain/LangGraph and exports spans to a **local Arize Phoenix** (`TRACING=on`, UI at http://localhost:6006). Each request is one trace: supervisor → parallel specialists → itinerary → approval, with prompts, outputs, latency and tokens per span.
- `GET /api/graph` returns a Mermaid diagram built from the compiled graph; the home page renders it. A static copy is in `docs/workflow.md`.
- **LangSmith** (cloud) is optional and independent of Phoenix: set `LANGSMITH_TRACING=on` + `LANGSMITH_API_KEY` in `.env`. Both can run together. It uploads prompts/responses to LangSmith's servers.
