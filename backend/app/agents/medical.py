from typing import Any

from pydantic import ValidationError

from app.agents.base import BaseAgent
from app.agents.llm.provider import LLMProvider
from app.agents.prompts import MEDICAL_SYSTEM_PROMPT
from app.schemas.agent_schemas import (
    AgentResult,
    IncidentContext,
    MedicalAgentResult,
)


class MedicalAgent(BaseAgent):
    """LLM-powered emergency medical coordination agent."""

    agent_name = "medical"
    response_schema = MedicalAgentResult

    def build_system_prompt(self) -> str:
        return MEDICAL_SYSTEM_PROMPT

    def build_user_prompt(self, input_data: Any) -> str:
        context = self._validate_input(input_data)

        return (
            "Analyze the following disaster incident and provide "
            "structured emergency medical coordination decision support.\n\n"
            f"{context.model_dump_json(indent=2)}"
        )

    def run(self, input_data: Any) -> AgentResult:
        """
        Execute the Medical Agent and validate the returned result.

        The provider performs the primary Pydantic validation using
        MedicalAgentResult. These additional checks provide defense in
        depth for the agent identity and incident identity.
        """
        context = self._validate_input(input_data)

        result = super().run(context)

        if not isinstance(result, MedicalAgentResult):
            raise ValueError(
                "Medical Agent returned an unexpected response type."
            )

        if result.agent != self.agent_name:
            raise ValueError(
                "Medical response agent must be 'medical'."
            )

        if result.incident_id != context.incident_id:
            raise ValueError(
                "Medical response incident_id does not match "
                "the input incident."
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
                "Invalid incident context supplied to Medical Agent."
            ) from exc