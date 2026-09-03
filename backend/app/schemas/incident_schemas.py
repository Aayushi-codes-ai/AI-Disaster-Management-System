from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.db.models.incident import (
    IncidentSeverity,
    IncidentStatus,
    IncidentType,
)


class IncidentCreate(BaseModel):
    incident_type: IncidentType
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1, max_length=5000)
    location_text: str = Field(min_length=1, max_length=500)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    severity: IncidentSeverity

    @field_validator("title", "description", "location_text")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("must not be empty")

        return value


class IncidentUpdate(BaseModel):
    severity: IncidentSeverity | None = None
    status: IncidentStatus | None = None
    description: str | None = Field(
        default=None,
        min_length=1,
        max_length=5000,
    )

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not value:
            raise ValueError("description must not be empty")

        return value


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    incident_type: IncidentType
    title: str
    description: str
    severity: IncidentSeverity
    location_text: str
    latitude: float | None
    longitude: float | None
    status: IncidentStatus
    created_at: datetime
    updated_at: datetime