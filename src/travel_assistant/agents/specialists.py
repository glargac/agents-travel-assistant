"""Specialist nodes. flight/hotel/weather are independent, so they run in parallel."""
import logging

from langchain_core.messages import AIMessage

from .. import prompts
from ..mcp_client import call_tool
from ._common import ask, destination_of

log = logging.getLogger(__name__)


async def flight_agent(state: dict) -> dict:
    """Look up airports via MCP, then let the LLM reason about routes and fares."""
    query = state["user_query"]
    try:
        c = state.get("trip_constraints") or {}
        airports = "\n".join(
            [await call_tool("find_airports", city=city) for city in (c.get("origin"), c.get("destination")) if city]
        ) or "No airport data."
        text = await ask(prompts.FLIGHT_SYSTEM, prompts.FLIGHT_USER.format(query=query, airports=airports))
    except Exception as exc:
        log.exception("flight_agent failed")
        text = f"Flight information unavailable: {exc}"
    return {"flight_results": text, "messages": [AIMessage(content="Flights done.")], "llm_calls": 1}


async def hotel_agent(state: dict) -> dict:
    """Search the web via MCP, then summarize hotel options."""
    try:
        results = await call_tool("search_hotels", destination=destination_of(state))
        text = await ask(prompts.HOTEL_SYSTEM, prompts.HOTEL_USER.format(query=state["user_query"], results=results))
    except Exception as exc:
        log.exception("hotel_agent failed")
        text = f"Live hotel search unavailable ({exc}). Give general, clearly non-live advice."
    return {"hotel_results": text, "messages": [AIMessage(content="Hotels done.")], "llm_calls": 1}


async def weather_agent(state: dict) -> dict:
    """Fetch a forecast via MCP (no LLM call needed)."""
    city = destination_of(state)
    try:
        text = await call_tool("get_forecast", city=city)
    except Exception as exc:
        log.exception("weather_agent failed")
        text = f"Live weather for {city} unavailable ({exc}); verify the forecast before departure."
    return {"weather_results": text, "messages": [AIMessage(content="Weather done.")]}


async def budget_agent(state: dict) -> dict:
    """Runs after the parallel specialists (fan-in). Skips itself if not selected."""
    if "budget_agent" not in state.get("selected_agents", []):
        return {}
    text = await ask(
        prompts.BUDGET_SYSTEM,
        prompts.BUDGET_USER.format(
            query=state["user_query"], constraints=state.get("trip_constraints", {}),
            flights=state.get("flight_results", ""), hotels=state.get("hotel_results", ""),
            weather=state.get("weather_results", ""),
        ),
    )
    return {"budget_results": text, "messages": [AIMessage(content="Budget done.")], "llm_calls": 1}
