"""Helpers shared by agent nodes."""
import logging

from langchain_core.messages import HumanMessage, SystemMessage

from ..llm import get_llm

log = logging.getLogger(__name__)


async def ask(system: str, user: str) -> str:
    """One LLM call with a system + user prompt; returns plain text."""
    resp = await get_llm().ainvoke([SystemMessage(content=system), HumanMessage(content=user)])
    content = resp.content
    if isinstance(content, list):  # Gemini can return content blocks
        content = "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return str(content)


def destination_of(state: dict) -> str:
    return (state.get("trip_constraints") or {}).get("destination") or state["user_query"]
