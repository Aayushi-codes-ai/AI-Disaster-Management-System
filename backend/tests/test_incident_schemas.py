import pytest
from pydantic import ValidationError

from app.db.models.incident import (
    IncidentSeverity,
    IncidentStatus,
    IncidentType,
)
from app.schemas.incident_schemas import (
    IncidentCreate,
    IncidentUpdate,
)


def valid_incident_create_data() -> dict:
    return {
        "incident_type": IncidentType.FLOOD,
        "title": "Flood reported near river",
        "description": "Water level has risen significantly.",
        "severity": IncidentSeverity.HIGH,
        "location_text": "Panna, Madhya Pradesh",
        "latitude": 24.718,
        "longitude": 80.181,
    }


def test_valid_incident_create_is_accepted():
    incident = IncidentCreate(**valid_incident_create_data())

    assert incident.incident_type == IncidentType.FLOOD
    assert incident.title == "Flood reported near river"
    assert incident.severity == IncidentSeverity.HIGH


def test_empty_title_is_rejected():
    data = valid_incident_create_data()
    data["title"] = ""

    with pytest.raises(ValidationError):
        IncidentCreate(**data)


def test_invalid_incident_type_is_rejected():
    data = valid_incident_create_data()
    data["incident_type"] = "TORNADO"

    with pytest.raises(ValidationError):
        IncidentCreate(**data)


def test_invalid_severity_is_rejected():
    data = valid_incident_create_data()
    data["severity"] = "URGENT"

    with pytest.raises(ValidationError):
        IncidentCreate(**data)


def test_invalid_latitude_is_rejected():
    data = valid_incident_create_data()
    data["latitude"] = 91

    with pytest.raises(ValidationError):
        IncidentCreate(**data)


def test_invalid_longitude_is_rejected():
    data = valid_incident_create_data()
    data["longitude"] = 181

    with pytest.raises(ValidationError):
        IncidentCreate(**data)


def test_empty_location_is_rejected():
    data = valid_incident_create_data()
    data["location_text"] = "   "

    with pytest.raises(ValidationError):
        IncidentCreate(**data)


def test_incident_update_accepts_allowed_fields():
    update = IncidentUpdate(
        severity=IncidentSeverity.CRITICAL,
        status=IncidentStatus.ACTIVE,
        description="Updated incident description.",
    )

    assert update.severity == IncidentSeverity.CRITICAL
    assert update.status == IncidentStatus.ACTIVE
    assert update.description == "Updated incident description."


def test_invalid_status_is_rejected():
    with pytest.raises(ValidationError):
        IncidentUpdate(status="INVALID_STATUS")


def test_incident_update_supports_partial_updates():
    update = IncidentUpdate(status=IncidentStatus.RESOLVED)

    assert update.status == IncidentStatus.RESOLVED
    assert update.severity is None
    assert update.description is None






def test_incident_create_does_not_accept_database_controlled_fields():
    data = valid_incident_create_data()
    data["id"] = 100
    data["status"] = "ACTIVE"
    data["created_at"] = "2026-09-03T10:00:00Z"
    data["updated_at"] = "2026-09-03T10:00:00Z"

    incident = IncidentCreate(**data)

    assert not hasattr(incident, "id")
    assert not hasattr(incident, "status")
    assert not hasattr(incident, "created_at")
    assert not hasattr(incident, "updated_at")




from datetime import datetime, timezone

from app.schemas.incident_schemas import IncidentResponse



def test_incident_response_supports_orm_objects():
    class FakeIncident:
        id = 1
        incident_type = IncidentType.FLOOD
        title = "Flood"
        description = "Flood reported."
        severity = IncidentSeverity.HIGH
        location_text = "Panna"
        latitude = 24.718
        longitude = 80.181
        status = IncidentStatus.REPORTED
        created_at = datetime.now(timezone.utc)
        updated_at = datetime.now(timezone.utc)

    response = IncidentResponse.model_validate(FakeIncident())

    assert response.id == 1
    assert response.incident_type == IncidentType.FLOOD
    assert response.status == IncidentStatus.REPORTED






