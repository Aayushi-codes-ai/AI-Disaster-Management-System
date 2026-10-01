from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class LLMProviderError(RuntimeError):
    """Base exception for LLM provider failures."""


class LLMResponseError(LLMProviderError):
    """Raised when an LLM response cannot be parsed or validated."""


class LLMProvider(ABC):
    """Provider-neutral interface used by agents to call a language model."""

    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[BaseModel],
    ) -> BaseModel:
        """Generate and validate a structured response."""
        raise NotImplementedError

    @staticmethod
    def schema_to_json_schema(response_schema: type[BaseModel]) -> dict[str, Any]:
        return response_schema.model_json_schema()
