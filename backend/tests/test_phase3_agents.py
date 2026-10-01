import pytest
from pydantic import ValidationError

from app.agents.coordinator import CoordinatorAgent
from app.agents.llm.provider import (
    LLMProvider,
    LLMProviderError,
    LLMResponseError,
)
from app.agents.medical import MedicalAgent
from app.agents.rescue import RescueAgent
from app.schemas.agent_schemas import (
    AgentPriority,
    AgentResult,
    AgentStatus,
    CoordinatorResult,
    IncidentContext,
    IncidentLocation,
    MedicalAgentResult,
    RescueAgentResult,
)


class FakeProvider(LLMProvider):
    """Fake provider for deterministic unit tests."""

    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = []

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema,
    ):
        self.calls.append(
            {
                "system_prompt": system_prompt,
                "user_prompt": user_prompt,
                "response_schema": response_schema,
            }
        )

        if self.error is not None:
            raise self.error

        if isinstance(self.response, BaseException):
            raise self.response

        if isinstance(self.response, dict):
            return response_schema.model_validate(self.response)

        if isinstance(self.response, response_schema):
            return self.response

        raise AssertionError(
            "FakeProvider was not given a response compatible "
            "with the requested schema."
        )


@pytest.fixture
def incident_context() -> IncidentContext:
    return IncidentContext(
        incident_id=101,
        incident_type="FLOOD",
        title="School flooding",
        severity="CRITICAL",
        description="Twenty people are trapped inside a school.",
        location=IncidentLocation(
            location_text="Government School",
            latitude=22.7196,
            longitude=75.8577,
        ),
        status="ACTIVE",
    )


def coordinator_response() -> dict:
    return {
        "incident_id": 101,
        "required_agents": ["rescue", "medical"],
        "priority": "CRITICAL",
        "status": "SUCCESS",
        "error": None,
    }


def rescue_response() -> dict:
    return {
        "incident_id": 101,
        "agent": "rescue",
        "status": "SUCCESS",
        "priority": "CRITICAL",
        "recommendation": "Deploy rescue personnel immediately.",
        "required_resources": [
            "rescue_team",
            "life_jackets",
        ],
        "confidence": 0.90,
    }


def medical_response() -> dict:
    return {
        "incident_id": 101,
        "agent": "medical",
        "status": "SUCCESS",
        "priority": "HIGH",
        "recommendation": (
            "Prepare emergency medical response and triage support."
        ),
        "required_resources": [
            "ambulance",
            "first_aid",
            "medical_team",
        ],
        "confidence": 0.90,
    }


# ---------------------------------------------------------------------------
# IncidentContext
# ---------------------------------------------------------------------------


def test_incident_context_preserves_normalized_incident_data(
    incident_context,
):
    assert incident_context.incident_id == 101
    assert incident_context.incident_type.value == "FLOOD"
    assert incident_context.title == "School flooding"
    assert incident_context.severity.value == "CRITICAL"
    assert incident_context.description.startswith("Twenty people")
    assert incident_context.location is not None
    assert incident_context.location.location_text == "Government School"
    assert incident_context.location.latitude == 22.7196
    assert incident_context.location.longitude == 75.8577
    assert incident_context.status.value == "ACTIVE"


def test_incident_context_rejects_invalid_severity():
    with pytest.raises(ValidationError):
        IncidentContext(
            incident_id=101,
            incident_type="FLOOD",
            title="School flooding",
            severity="URGENT",
            description="People are trapped.",
            location=None,
            status="ACTIVE",
        )


# ---------------------------------------------------------------------------
# Coordinator
# ---------------------------------------------------------------------------


def test_coordinator_valid_incident_produces_structured_output(
    incident_context,
):
    provider = FakeProvider(response=coordinator_response())

    agent = CoordinatorAgent(provider)
    result = agent.run(incident_context)

    assert isinstance(result, CoordinatorResult)
    assert result.incident_id == 101
    assert result.required_agents == ["rescue", "medical"]
    assert result.priority == AgentPriority.CRITICAL
    assert result.status == AgentStatus.SUCCESS


def test_coordinator_accepts_only_supported_agents():
    response = coordinator_response()
    response["required_agents"] = ["rescue", "medical", "route", "weather"]

    result = CoordinatorResult.model_validate(response)

    assert result.required_agents == [
        "rescue",
        "medical",
        "route",
        "weather",
    ]


def test_coordinator_rejects_unsupported_agent():
    response = coordinator_response()
    response["required_agents"] = ["rescue", "drone"]

    with pytest.raises(ValidationError):
        CoordinatorResult.model_validate(response)


def test_coordinator_rejects_empty_agent_selection():
    response = coordinator_response()
    response["required_agents"] = []

    with pytest.raises(ValidationError):
        CoordinatorResult.model_validate(response)


def test_coordinator_requires_priority():
    response = coordinator_response()
    response["priority"] = None

    with pytest.raises(ValidationError):
        CoordinatorResult.model_validate(response)


def test_coordinator_rejects_wrong_incident_id(
    incident_context,
):
    response = coordinator_response()
    response["incident_id"] = 999

    provider = FakeProvider(response=response)
    agent = CoordinatorAgent(provider)

    with pytest.raises(ValueError, match="incident_id"):
        agent.run(incident_context)


def test_coordinator_provider_failure_is_handled(
    incident_context,
):
    provider = FakeProvider(
        error=LLMProviderError("provider unavailable")
    )

    agent = CoordinatorAgent(provider)

    with pytest.raises(LLMProviderError):
        agent.run(incident_context)


def test_coordinator_malformed_response_is_handled(
    incident_context,
):
    provider = FakeProvider(
        error=LLMResponseError("malformed model response")
    )

    agent = CoordinatorAgent(provider)

    with pytest.raises(LLMResponseError):
        agent.run(incident_context)


def test_coordinator_uses_provider_and_correct_schema(
    incident_context,
):
    provider = FakeProvider(response=coordinator_response())

    agent = CoordinatorAgent(provider)
    agent.run(incident_context)

    assert len(provider.calls) == 1
    assert provider.calls[0]["response_schema"] is CoordinatorResult
    assert "Coordinator Agent" in provider.calls[0]["system_prompt"]


# ---------------------------------------------------------------------------
# Rescue
# ---------------------------------------------------------------------------


def test_rescue_valid_incident_produces_structured_output(
    incident_context,
):
    provider = FakeProvider(response=rescue_response())

    agent = RescueAgent(provider)
    result = agent.run(incident_context)

    assert isinstance(result, RescueAgentResult)
    assert result.agent == "rescue"
    assert result.incident_id == 101
    assert result.priority == AgentPriority.CRITICAL
    assert result.status == AgentStatus.SUCCESS
    assert result.required_resources


def test_rescue_schema_requires_rescue_agent():
    response = rescue_response()
    response["agent"] = "medical"

    with pytest.raises(ValidationError):
        RescueAgentResult.model_validate(response)


def test_rescue_rejects_wrong_incident_id(
    incident_context,
):
    response = rescue_response()
    response["incident_id"] = 999

    provider = FakeProvider(response=response)
    agent = RescueAgent(provider)

    with pytest.raises(ValueError, match="incident_id"):
        agent.run(incident_context)


def test_rescue_provider_failure_is_handled(
    incident_context,
):
    provider = FakeProvider(
        error=LLMProviderError("provider unavailable")
    )

    agent = RescueAgent(provider)

    with pytest.raises(LLMProviderError):
        agent.run(incident_context)


def test_rescue_malformed_response_is_handled(
    incident_context,
):
    provider = FakeProvider(
        error=LLMResponseError("malformed model response")
    )

    agent = RescueAgent(provider)

    with pytest.raises(LLMResponseError):
        agent.run(incident_context)


def test_rescue_uses_provider_and_correct_schema(
    incident_context,
):
    provider = FakeProvider(response=rescue_response())

    agent = RescueAgent(provider)
    agent.run(incident_context)

    assert len(provider.calls) == 1
    assert provider.calls[0]["response_schema"] is RescueAgentResult
    assert "Rescue Agent" in provider.calls[0]["system_prompt"]


# ---------------------------------------------------------------------------
# Medical
# ---------------------------------------------------------------------------


def test_medical_valid_incident_produces_structured_output(
    incident_context,
):
    provider = FakeProvider(response=medical_response())

    agent = MedicalAgent(provider)
    result = agent.run(incident_context)

    assert isinstance(result, MedicalAgentResult)
    assert result.agent == "medical"
    assert result.incident_id == 101
    assert result.priority == AgentPriority.HIGH
    assert result.status == AgentStatus.SUCCESS
    assert result.required_resources


def test_medical_schema_requires_medical_agent():
    response = medical_response()
    response["agent"] = "rescue"

    with pytest.raises(ValidationError):
        MedicalAgentResult.model_validate(response)


def test_medical_rejects_wrong_incident_id(
    incident_context,
):
    response = medical_response()
    response["incident_id"] = 999

    provider = FakeProvider(response=response)
    agent = MedicalAgent(provider)

    with pytest.raises(ValueError, match="incident_id"):
        agent.run(incident_context)


def test_medical_provider_failure_is_handled(
    incident_context,
):
    provider = FakeProvider(
        error=LLMProviderError("provider unavailable")
    )

    agent = MedicalAgent(provider)

    with pytest.raises(LLMProviderError):
        agent.run(incident_context)


def test_medical_malformed_response_is_handled(
    incident_context,
):
    provider = FakeProvider(
        error=LLMResponseError("malformed model response")
    )

    agent = MedicalAgent(provider)

    with pytest.raises(LLMResponseError):
        agent.run(incident_context)


def test_medical_uses_provider_and_correct_schema(
    incident_context,
):
    provider = FakeProvider(response=medical_response())

    agent = MedicalAgent(provider)
    agent.run(incident_context)

    assert len(provider.calls) == 1
    assert provider.calls[0]["response_schema"] is MedicalAgentResult
    assert "Medical Agent" in provider.calls[0]["system_prompt"]