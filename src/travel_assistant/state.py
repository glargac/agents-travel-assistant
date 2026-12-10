"""Shared graph state. Every node reads from it and returns a partial update."""
import operator
from typing import Annotated, Any, TypedDict

from langchain_core.messages import AnyMessage


class TravelState(TypedDict, total=False):
    messages: Annotated[list[AnyMessage], operator.add]  # reducer: updates are appended
    user_query: str

    # supervisor + guardrail
    guardrail_allowed: bool
    guardrail_reason: str
    selected_agents: list[str]
    trip_constraints: dict[str, Any]
    supervisor_reasoning: str

    # specialists
    flight_results: str
    hotel_results: str
    weather_results: str
    budget_results: str

    # itinerary + HITL
    itinerary: str
    approved: bool
    human_feedback: str
    revision_count: int
    final_response: str

    llm_calls: Annotated[int, operator.add]  # parallel nodes each add their own calls
