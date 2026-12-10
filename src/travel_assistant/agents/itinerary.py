"""Itinerary draft, human approval (HITL interrupt) and final answer nodes."""
from langchain_core.messages import AIMessage
from langgraph.types import interrupt

from .. import guardrails, prompts
from ._common import ask


def _context(state: dict) -> dict:
    return {
        "query": state["user_query"], "constraints": state.get("trip_constraints", {}),
        "flights": state.get("flight_results", ""), "hotels": state.get("hotel_results", ""),
        "weather": state.get("weather_results", ""), "budget": state.get("budget_results", ""),
    }


async def itinerary_agent(state: dict) -> dict:
    """Write the draft; if a human asked for changes, include their feedback."""
    feedback = state.get("human_feedback", "")
    block = f"The reviewer asked for these changes, apply them:\n{feedback}\n" if feedback else ""
    text = await ask(prompts.ITINERARY_SYSTEM, prompts.ITINERARY_USER.format(feedback_block=block, **_context(state)))
    return {"itinerary": text, "messages": [AIMessage(content="Draft ready for review.")], "llm_calls": 1}


def human_approval(state: dict) -> dict:
    """Pause the graph. `interrupt` returns the value passed to Command(resume=...)."""
    review = interrupt({"question": "Approve this itinerary?", "draft_itinerary": state.get("itinerary", "")})
    return {
        "approved": bool(review.get("approved", False)),
        "human_feedback": str(review.get("feedback", "")).strip(),
        "revision_count": state.get("revision_count", 0) + (0 if review.get("approved") else 1),
    }


async def final_agent(state: dict) -> dict:
    """Polish the approved draft, then run the output guardrail before returning it."""
    text = await ask(prompts.FINAL_SYSTEM, prompts.FINAL_USER.format(itinerary=state.get("itinerary", ""), **_context(state)))
    verdict, calls = await guardrails.check_output(text)
    if not verdict.allowed:
        text = f"The answer was withheld by the safety check: {verdict.reason}"
    return {"final_response": text, "messages": [AIMessage(content=text)], "llm_calls": 1 + calls}
