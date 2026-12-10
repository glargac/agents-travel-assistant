"""Supervisor node: input guardrail, then decide which specialists run."""
import logging

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from .. import guardrails, prompts
from ..llm import structured
from ..schemas import SupervisorPlan

log = logging.getLogger(__name__)
ALL_SPECIALISTS = ["flight_agent", "hotel_agent", "weather_agent", "budget_agent"]


async def supervisor(state: dict) -> dict:
    """Block unsafe requests; otherwise plan which specialist agents to run."""
    query = state["user_query"]
    verdict, calls = await guardrails.check_input(query)
    if not verdict.allowed:
        reason = verdict.reason or "TripMate can only help with travel planning."
        return {
            "guardrail_allowed": False, "guardrail_reason": reason, "selected_agents": [],
            "final_response": reason, "llm_calls": calls,
            "messages": [AIMessage(content=f"Blocked: {reason}")],
        }
    try:
        plan = await structured(SupervisorPlan).ainvoke(
            [SystemMessage(content=prompts.SUPERVISOR_SYSTEM), HumanMessage(content=query)]
        )
        selected, constraints, reasoning = (
            list(dict.fromkeys(plan.selected_agents)), plan.trip_constraints.model_dump(),
            plan.reasoning,
        )
        calls += 1
    except Exception:
        log.warning("Supervisor failed; running every specialist", exc_info=True)
        selected, constraints, reasoning = ALL_SPECIALISTS.copy(), {}, "fallback: all agents"
    return {
        "guardrail_allowed": True, "guardrail_reason": verdict.reason,
        "selected_agents": selected, "trip_constraints": constraints,
        "supervisor_reasoning": reasoning, "llm_calls": calls,
        "messages": [AIMessage(content="Supervisor created the plan.")],
    }
