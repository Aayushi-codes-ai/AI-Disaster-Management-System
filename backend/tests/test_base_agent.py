from pydantic import BaseModel

from app.agents.base import BaseAgent
from app.agents.llm.provider import LLMProvider
from app.schemas.agent_schemas import AgentResult


class FakeProvider(LLMProvider):
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, type[BaseModel]]] = []

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[BaseModel],
    ) -> BaseModel:
        self.calls.append((system_prompt, user_prompt, response_schema))
        return AgentResult(
            incident_id=1,
            agent="test",
            status="SUCCESS",
            priority="LOW",
            recommendation="Test recommendation",
            required_resources=[],
            confidence=0.8,
        )


class TestAgent(BaseAgent):
    agent_name = "test"
    response_schema = AgentResult

    def build_system_prompt(self) -> str:
        return "Test system prompt."

    def build_user_prompt(self, input_data: dict) -> str:
        return f"Incident: {input_data['incident_id']}"


def test_base_agent_uses_provider_and_schema() -> None:
    provider = FakeProvider()
    agent = TestAgent(provider)

    result = agent.run({"incident_id": 1})

    assert isinstance(result, AgentResult)
    assert result.incident_id == 1
    assert provider.calls == [
        ("Test system prompt.", "Incident: 1", AgentResult)
    ]
