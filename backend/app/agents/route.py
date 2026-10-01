from typing import Any
from pydantic import ValidationError

from app.agents.base import BaseAgent
from app.agents.prompts import ROUTE_SYSTEM_PROMPT
from app.schemas.agent_schemas import (
    AgentResult,
    IncidentContext,
    RouteAgentResult,
)


class RouteAgent(BaseAgent):
    """LLM-powered route navigation and accessibility agent."""

    agent_name = "route"
    response_schema = RouteAgentResult

    def build_system_prompt(self) -> str:
        return ROUTE_SYSTEM_PROMPT

    def build_user_prompt(self, input_data: Any) -> str:
        context = self._validate_input(input_data)

        return (
            "Analyze the following disaster incident and route context "
            "and provide structured route recommendation support.\n\n"
            f"{context.model_dump_json(indent=2)}"
        )

    def run(self, input_data: Any) -> AgentResult:
        context = self._validate_input(input_data)
        result = super().run(context)

        if not isinstance(result, RouteAgentResult):
            raise ValueError(
                "Route Agent returned an unexpected response type."
            )

        if result.agent != self.agent_name:
            raise ValueError(
                "Route response agent must be 'route'."
            )

        if result.incident_id != context.incident_id:
            raise ValueError(
                "Route response incident_id does not match the input incident."
            )

        return result

    @staticmethod
    def _validate_input(input_data: Any) -> IncidentContext:
        if isinstance(input_data, IncidentContext):
            return input_data

        try:
            return IncidentContext.model_validate(input_data)
        except ValidationError as exc:
            raise ValueError(
                "Invalid incident context supplied to Route Agent."
            ) from exc