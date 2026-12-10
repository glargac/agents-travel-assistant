"""Pydantic models the LLM must fill in (structured output)."""
from typing import Literal

from pydantic import BaseModel, Field

AgentName = Literal["flight_agent", "hotel_agent", "weather_agent", "budget_agent"]


class GuardrailVerdict(BaseModel):
    allowed: bool = Field(description="True if the request is about travel planning.")
    reason: str = Field(default="", description="Short reason, shown to the user if blocked.")


class TripConstraints(BaseModel):
    destination: str = ""
    origin: str = ""
    duration: str = ""
    budget: str = ""
    travel_style: str = ""
    special_preferences: list[str] = Field(default_factory=list)


class SupervisorPlan(BaseModel):
    selected_agents: list[AgentName] = Field(
        description="Specialists needed. The itinerary agent always runs, don't list it."
    )
    trip_constraints: TripConstraints
    reasoning: str = ""
