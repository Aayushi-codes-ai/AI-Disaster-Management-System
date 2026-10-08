
from app.agents.coordinator import CoordinatorAgent
from app.agents.medical import MedicalAgent
from app.agents.rescue import RescueAgent
from app.agents.route import RouteAgent
from app.agents.weather import WeatherAgent
from app.agents.llm.provider import LLMProvider
from app.schemas.agent_schemas import AgentResult, IncidentContext


class DisasterOrchestrator:
    """Coordinates the execution of specialized disaster-response agents."""

    def __init__(self, llm_provider: LLMProvider) -> None:
        self.coordinator = CoordinatorAgent(llm_provider)

        self.agents = {
            "rescue": RescueAgent(llm_provider),
            "medical": MedicalAgent(llm_provider),
            "route": RouteAgent(llm_provider),
            "weather": WeatherAgent(llm_provider),
        }

    def run(self, incident: IncidentContext | dict) -> dict:
        """Run the coordinator and only the agents it selects."""

        # Normalize dictionary input into a validated incident context.
        context = (
            incident
            if isinstance(incident, IncidentContext)
            else IncidentContext.model_validate(incident)
        )

        # Step 1: Ask the coordinator to select the required agents.
        coordinator_result = self.coordinator.run(context)

        # Step 2: Stop if the coordinator reports failure.
        if coordinator_result.status.value != "SUCCESS":
            return {
                "incident_id": context.incident_id,
                "coordinator": coordinator_result,
                "agent_results": [],
            }

        # Step 3: Execute only the selected agents.
        agent_results: list[AgentResult] = []

        for agent_name in coordinator_result.required_agents:
            agent = self.agents[agent_name]
            result = agent.run(context)
            agent_results.append(result)

        # Step 4: Return the aggregated results.
        return {
            "incident_id": context.incident_id,
            "coordinator": coordinator_result,
            "agent_results": agent_results,
        }