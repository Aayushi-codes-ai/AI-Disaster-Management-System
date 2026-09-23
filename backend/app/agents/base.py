from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel

from app.agents.llm.provider import LLMProvider


class BaseAgent(ABC):
    """Provider-independent base class for future disaster-management agents."""

    agent_name: str
    response_schema: type[BaseModel]

    def __init__(self, llm_provider: LLMProvider) -> None:
        self.llm_provider = llm_provider

    @abstractmethod
    def build_system_prompt(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def build_user_prompt(self, input_data: Any) -> str:
        raise NotImplementedError

    def run(self, input_data: Any) -> BaseModel:
        return self.llm_provider.generate(
            system_prompt=self.build_system_prompt(),
            user_prompt=self.build_user_prompt(input_data),
            response_schema=self.response_schema,
        )
