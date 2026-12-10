"""Graph wiring.

START -> supervisor -> (blocked -> END)
                    -> [flight | hotel | weather]  (selected ones, in PARALLEL)
                    -> budget (fan-in) -> itinerary -> human_approval
human_approval -> final -> END            (approved, or revision limit reached)
               -> itinerary (loop)        (rejected with feedback)
"""
from langgraph.graph import END, START, StateGraph

from .agents.itinerary import final_agent, human_approval, itinerary_agent
from .agents.specialists import budget_agent, flight_agent, hotel_agent, weather_agent
from .agents.supervisor import supervisor
from .state import TravelState

PARALLEL = ["flight_agent", "hotel_agent", "weather_agent"]
MAX_REVISIONS = 2


def route_after_supervisor(state: dict) -> list[str] | str:
    """Blocked -> END. Else fan out to the selected parallel agents (or straight to budget)."""
    if not state.get("guardrail_allowed", True):
        return END
    chosen = [a for a in PARALLEL if a in state.get("selected_agents", [])]
    return chosen or "budget_agent"


def route_after_review(state: dict) -> str:
    """Approved (or too many revisions) -> final answer; otherwise redraft."""
    if state.get("approved") or state.get("revision_count", 0) > MAX_REVISIONS:
        return "final_agent"
    return "itinerary_agent"


def build_graph() -> StateGraph:
    g = StateGraph(TravelState)
    g.add_node("supervisor", supervisor)
    for name, fn in [("flight_agent", flight_agent), ("hotel_agent", hotel_agent),
                     ("weather_agent", weather_agent), ("budget_agent", budget_agent),
                     ("itinerary_agent", itinerary_agent), ("human_approval", human_approval),
                     ("final_agent", final_agent)]:
        g.add_node(name, fn)

    g.add_edge(START, "supervisor")
    g.add_conditional_edges("supervisor", route_after_supervisor,
                            [*PARALLEL, "budget_agent", END])
    for name in PARALLEL:  # all selected ones finish in the same step, then budget runs once
        g.add_edge(name, "budget_agent")
    g.add_edge("budget_agent", "itinerary_agent")
    g.add_edge("itinerary_agent", "human_approval")
    g.add_conditional_edges("human_approval", route_after_review,
                            ["final_agent", "itinerary_agent"])
    g.add_edge("final_agent", END)
    return g


def workflow_mermaid() -> str:
    """Mermaid diagram generated from the real graph, so docs can never drift from the code."""
    return build_graph().compile().get_graph().draw_mermaid()
