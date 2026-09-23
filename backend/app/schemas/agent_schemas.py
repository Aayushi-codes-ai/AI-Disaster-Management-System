from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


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
    model_config = ConfigDict(extra="forbid")

    incident_id: int
    agent: str = Field(min_length=1)
    status: AgentStatus
    priority: AgentPriority
    recommendation: str = Field(min_length=1)
    required_resources: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
