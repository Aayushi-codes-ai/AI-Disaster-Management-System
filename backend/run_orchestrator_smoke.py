from app.agents.orchestrator import DisasterOrchestrator
from app.agents.llm.factory import create_llm_provider


incident = {
    "incident_id": 101,
    "incident_type": "FLOOD",
    "title": "School flooding",
    "severity": "CRITICAL",
    "description": "Twenty people are trapped inside a school.",
    "location": {
        "location_text": "Government School",
        "latitude": 22.7196,
        "longitude": 75.8577,
    },
    "status": "ACTIVE",
}


llm = create_llm_provider()
orchestrator = DisasterOrchestrator(llm)

result = orchestrator.run(incident)

print("\n=== COORDINATOR DECISION ===")
print(result["coordinator"].model_dump())

print("\n=== SELECTED AGENT RESULTS ===")

for agent_result in result["agent_results"]:
    print(f"\n--- {agent_result.agent.upper()} ---")
    print(agent_result.model_dump())

print("\n=== ORCHESTRATION PASSED ===")
print(
    "Agents executed:",
    [agent.agent for agent in result["agent_results"]]
)