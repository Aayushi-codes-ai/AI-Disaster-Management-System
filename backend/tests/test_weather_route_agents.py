import pytest
from app.agents.llm.provider import MockLLMProvider
from app.agents.weather import WeatherAgent
from app.agents.route import RouteAgent
from app.services.weather_service import MockWeatherService
from app.services.route_service import MockRouteService
from app.schemas.agent_schemas import IncidentContext, IncidentLocation
from app.db.models.incident import IncidentSeverity, IncidentStatus, IncidentType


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
    provider = MockLLMProvider()
    agent = WeatherAgent(llm_provider=provider)
    result = agent.run(sample_incident_context)

    assert agent.agent_name == "weather"
    assert result.agent == "weather"
    assert result.incident_id == sample_incident_context.incident_id


def test_route_agent_execution(sample_incident_context):
    provider = MockLLMProvider()
    agent = RouteAgent(llm_provider=provider)
    result = agent.run(sample_incident_context)

    assert agent.agent_name == "route"
    assert result.agent == "route"
    assert result.incident_id == sample_incident_context.incident_id