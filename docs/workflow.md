# Workflow (generated from the code)

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	supervisor(supervisor)
	flight_agent(flight_agent)
	hotel_agent(hotel_agent)
	weather_agent(weather_agent)
	budget_agent(budget_agent)
	itinerary_agent(itinerary_agent)
	human_approval(human_approval)
	final_agent(final_agent)
	__end__([<p>__end__</p>]):::last
	__start__ --> supervisor;
	budget_agent --> itinerary_agent;
	flight_agent --> budget_agent;
	hotel_agent --> budget_agent;
	human_approval -.-> final_agent;
	human_approval -.-> itinerary_agent;
	itinerary_agent --> human_approval;
	supervisor -.-> __end__;
	supervisor -.-> budget_agent;
	supervisor -.-> flight_agent;
	supervisor -.-> hotel_agent;
	supervisor -.-> weather_agent;
	weather_agent --> budget_agent;
	final_agent --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc

```
