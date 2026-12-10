"""Use-cases called by the API: start a plan, resume after human review."""
import uuid
from contextlib import asynccontextmanager

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.types import Command

from .config import get_settings
from .graph import build_graph


@asynccontextmanager
async def open_planner():
    """Open the Postgres connection pool + checkpointer, yield the compiled graph."""
    async with AsyncPostgresSaver.from_conn_string(get_settings().database_url) as saver:
        await saver.setup()  # creates checkpoint tables if missing
        yield build_graph().compile(checkpointer=saver)


def _serialize(result: dict, thread_id: str) -> dict:
    pending = result.get("__interrupt__")
    draft = pending[0].value.get("draft_itinerary", "") if pending else ""
    return {
        "thread_id": thread_id,
        "requires_approval": bool(pending),
        "answer": draft or result.get("final_response", ""),
        "guardrail_allowed": result.get("guardrail_allowed", True),
        "selected_agents": result.get("selected_agents", []),
        "trip_constraints": result.get("trip_constraints", {}),
        "supervisor_reasoning": result.get("supervisor_reasoning", ""),
        "flight_results": result.get("flight_results", ""),
        "hotel_results": result.get("hotel_results", ""),
        "weather_results": result.get("weather_results", ""),
        "budget_results": result.get("budget_results", ""),
        "llm_calls": result.get("llm_calls", 0),
    }


async def start_plan(planner, message: str, thread_id: str | None = None) -> dict:
    thread_id = thread_id or f"trip_{uuid.uuid4().hex}"
    result = await planner.ainvoke(
        {"messages": [HumanMessage(content=message)], "user_query": message},
        config={"configurable": {"thread_id": thread_id}},
    )
    return _serialize(result, thread_id)


async def resume_plan(planner, thread_id: str, approved: bool, feedback: str = "") -> dict:
    result = await planner.ainvoke(
        Command(resume={"approved": approved, "feedback": feedback}),
        config={"configurable": {"thread_id": thread_id}},
    )
    return _serialize(result, thread_id)
