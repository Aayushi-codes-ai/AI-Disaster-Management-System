from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.db.models.incident import (
    IncidentSeverity,
    IncidentStatus,
    IncidentType,
)


class AgentStatus(str, Enum):
    SUCCESS = "SUCCESS"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"


class AgentPriority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class AgentResult(BaseModel):
    """Common structured result returned by specialized agents."""

    model_config = ConfigDict(extra="forbid")

    incident_id: int
    agent: str = Field(min_length=1)
    status: AgentStatus
    priority: AgentPriority
    recommendation: str = Field(min_length=1)
    required_resources: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)


SupportedAgent = Literal[
    "rescue",
    "medical",
    "route",
    "weather",
]


class IncidentLocation(BaseModel):
    """Normalized location information passed to agents."""

    model_config = ConfigDict(extra="forbid")

    location_text: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)


class IncidentContext(BaseModel):
    """
    Normalized incident context passed to Phase 3 agents.

    This adapts the existing Phase 1 Incident model into a stable
    agent-facing structure without creating another Incident model.
    """

    model_config = ConfigDict(extra="forbid")

    incident_id: int
    incident_type: IncidentType
    title: str = Field(min_length=1)
    severity: IncidentSeverity
    description: str = Field(min_length=1)
    location: IncidentLocation | None = None
    status: IncidentStatus


class CoordinatorResult(BaseModel):
    """Structured coordinator decision produced from an incident context."""

    model_config = ConfigDict(extra="forbid")

    incident_id: int

    # A successful coordination decision must identify at least
    # one relevant specialized agent.
    required_agents: list[SupportedAgent] = Field(min_length=1)

    # A successful coordinator response must provide a priority.
    priority: AgentPriority

    status: AgentStatus = AgentStatus.SUCCESS
    error: str | None = None


class RescueAgentResult(AgentResult):
    """
    Structured result specifically for the Rescue Agent.

    The literal constraint prevents the LLM from returning another
    agent name such as 'medical' or 'weather'.
    """

    agent: Literal["rescue"] = "rescue"


class MedicalAgentResult(AgentResult):
    """
    Structured result specifically for the Medical Agent.

    The literal constraint prevents the LLM from returning another
    agent name such as 'rescue' or 'weather'.
    """

    agent: Literal["medical"] = "medical"

class WeatherAgentResult(AgentResult):
    """Structured result specifically for the Weather Agent."""

    agent: Literal["weather"] = "weather"


class RouteAgentResult(AgentResult):
    """Structured result specifically for the Route Agent."""

    agent: Literal["route"] = "route"