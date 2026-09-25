from typing import Any

from pydantic import ValidationError

from app.agents.base import BaseAgent
from app.agents.llm.provider import LLMProvider
from app.agents.prompts import COORDINATOR_SYSTEM_PROMPT
from app.schemas.agent_schemas import (
    AgentPriority,
    AgentStatus,
    CoordinatorResult,
    IncidentContext,
    SupportedAgent,
)


SUPPORTED_AGENTS: frozenset[str] = frozenset(
    {
        "rescue",
        "medical",
        "route",
        "weather",
    }
)


class CoordinatorAgent(BaseAgent):
    """LLM-powered coordinator for specialized disaster agents."""

    agent_name = "coordinator"
    response_schema = CoordinatorResult

    def build_system_prompt(self) -> str:
        return COORDINATOR_SYSTEM_PROMPT

    def build_user_prompt(self, input_data: Any) -> str:
        context = self._validate_input(input_data)

        return (
            "Analyze the following normalized disaster incident.\n"
            "Determine which specialized response agents are relevant "
            "and determine the overall priority.\n\n"
            f"{context.model_dump_json(indent=2)}"
        )

    def run(self, input_data: Any) -> CoordinatorResult:
        """
        Execute the Coordinator Agent and validate its decision.

        The Pydantic response schema ensures:
        - at least one selected agent
        - supported agent names only
        - a valid priority

        Additional runtime checks provide defense in depth.
        """
        context = self._validate_input(input_data)

        result = super().run(context)

        if not isinstance(result, CoordinatorResult):
            raise ValueError(
                "Coordinator returned an unexpected response type."
            )

        if result.incident_id != context.incident_id:
            raise ValueError(
                "Coordinator response incident_id does not match "
                "the input incident."
            )

        if result.status == AgentStatus.SUCCESS:
            if not result.required_agents:
                raise ValueError(
                    "Coordinator must select at least one supported "
                    "agent for a successful response."
                )

            if result.priority is None:
                raise ValueError(
                    "Coordinator must provide a priority for a "
                    "successful response."
                )

        self._validate_supported_agents(result.required_agents)

        return result

    @staticmethod
    def _validate_input(input_data: Any) -> IncidentContext:
        if isinstance(input_data, IncidentContext):
            return input_data

        try:
            return IncidentContext.model_validate(input_data)
        except ValidationError as exc:
            raise ValueError(
                "Invalid incident context supplied to Coordinator Agent."
            ) from exc

    @staticmethod
    def _validate_supported_agents(
        agents: list[SupportedAgent],
    ) -> None:
        unsupported = [
            agent
            for agent in agents
            if agent not in SUPPORTED_AGENTS
        ]

        if unsupported:
            raise ValueError(
                "Coordinator returned unsupported agent(s): "
                + ", ".join(unsupported)
            )