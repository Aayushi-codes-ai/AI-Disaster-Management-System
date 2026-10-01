import pytest
from pydantic import BaseModel

from app.agents.llm.provider import LLMProvider
from app.agents.route import RouteAgent
from app.agents.weather import WeatherAgent
from app.db.models.incident import IncidentSeverity, IncidentStatus, IncidentType
from app.schemas.agent_schemas import (
    AgentPriority,
    AgentStatus,
    IncidentContext,
    IncidentLocation,
    RouteAgentResult,
    WeatherAgentResult,
)
from app.services.route_service import MockRouteService
from app.services.weather_service import MockWeatherService


class DummyLLMProvider(LLMProvider):
    """Mock LLM provider satisfying the LLMProvider abstract interface."""

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[BaseModel],
    ) -> BaseModel:
        if response_schema == WeatherAgentResult:
            return WeatherAgentResult(
                agent="weather",
                incident_id=101,
                priority=AgentPriority.HIGH,
                status=AgentStatus.SUCCESS,
                recommendation="Deploy flood barriers and monitor coastal water levels continuously.",
                required_resources=["Rain gear", "High-capacity pumps"],
                confidence=0.9,
            )
        elif response_schema == RouteAgentResult:
            return RouteAgentResult(
                agent="route",
                incident_id=101,
                priority=AgentPriority.HIGH,
                status=AgentStatus.SUCCESS,
                recommendation="Take Highway 12 detour and clear underpass debris immediately.",
                required_resources=["Heavy clearance machinery", "Road closure signs"],
                confidence=0.85,
            )
        raise ValueError(f"Unsupported schema: {response_schema}")


@pytest.fixture
def sample_incident_context():
    return IncidentContext(
        incident_id=101,
        incident_type=IncidentType.FLOOD,
        title="Severe Flood Warning",
        severity=IncidentSeverity.HIGH,
        description="Heavy flooding near coastal riverbanks.",
        location=IncidentLocation(
            location_text="Sector 5 Riverbank",
            latitude=35.0,
            longitude=75.0,
        ),
        status=IncidentStatus.REPORTED,
    )


def test_weather_service_deterministic():
    service = MockWeatherService()
    w1 = service.get_weather(35.0, 75.0)
    w2 = service.get_weather(35.0, 75.0)
    assert w1.condition == "heavy_rain"
    assert w1.rainfall_mm == w2.rainfall_mm


def test_route_service_deterministic():
    service = MockRouteService()
    r1 = service.get_route(22.0, 75.0, 24.0, 77.0)
    assert r1.route_status == "BLOCKED"
    assert len(r1.blocked_roads) > 0


def test_weather_agent_execution(sample_incident_context):
    provider = DummyLLMProvider()
    agent = WeatherAgent(llm_provider=provider)
    result = agent.run(sample_incident_context)

    assert agent.agent_name == "weather"
    assert result.agent == "weather"
    assert result.incident_id == sample_incident_context.incident_id


def test_route_agent_execution(sample_incident_context):
    provider = DummyLLMProvider()
    agent = RouteAgent(llm_provider=provider)
    result = agent.run(sample_incident_context)

    assert agent.agent_name == "route"
    assert result.agent == "route"
    assert result.incident_id == sample_incident_context.incident_id