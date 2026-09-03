from datetime import datetime, timezone

import pytest
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.db.models.incident import (
    IncidentSeverity,
    IncidentStatus,
    IncidentType,
)
from app.schemas.incident_schemas import IncidentCreate, IncidentUpdate
from app.services.incident_service import (
    create_incident,
    delete_incident,
    get_all_incidents,
    get_incident,
    update_incident,
)


@pytest.fixture
def db() -> Session:
    session = SessionLocal()

    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def incident_data() -> IncidentCreate:
    return IncidentCreate(
        incident_type=IncidentType.FLOOD,
        title="Test Flood Incident",
        description="Test incident created by the service test suite.",
        severity=IncidentSeverity.MEDIUM,
        location_text="Test Location",
        latitude=24.0000,
        longitude=80.0000,
    )


@pytest.fixture
def created_incident(
    db: Session,
    incident_data: IncidentCreate,
):
    incident = create_incident(db, incident_data)

    try:
        yield incident
    finally:
        delete_incident(db, incident.id)


def test_create_incident(
    db: Session,
    incident_data: IncidentCreate,
):
    incident = create_incident(db, incident_data)

    try:
        assert incident.id is not None
        assert incident.incident_type == IncidentType.FLOOD
        assert incident.title == "Test Flood Incident"
        assert incident.description == (
            "Test incident created by the service test suite."
        )
        assert incident.severity == IncidentSeverity.MEDIUM
        assert incident.location_text == "Test Location"
        assert incident.latitude == 24.0000
        assert incident.longitude == 80.0000
    finally:
        delete_incident(db, incident.id)


def test_created_incident_defaults_to_reported(
    db: Session,
    incident_data: IncidentCreate,
):
    incident = create_incident(db, incident_data)

    try:
        assert incident.status == IncidentStatus.REPORTED
    finally:
        delete_incident(db, incident.id)


def test_get_all_incidents(
    db: Session,
    incident_data: IncidentCreate,
):
    first = create_incident(db, incident_data)

    second_data = incident_data.model_copy(
        update={
            "title": "Second Test Incident",
        }
    )
    second = create_incident(db, second_data)

    try:
        incidents = get_all_incidents(db)

        incident_ids = [incident.id for incident in incidents]

        assert first.id in incident_ids
        assert second.id in incident_ids

        first_index = incident_ids.index(first.id)
        second_index = incident_ids.index(second.id)

        assert second_index < first_index
    finally:
        delete_incident(db, first.id)
        delete_incident(db, second.id)


def test_get_incident_by_id(
    db: Session,
    created_incident,
):
    incident = get_incident(db, created_incident.id)

    assert incident is not None
    assert incident.id == created_incident.id
    assert incident.title == created_incident.title


def test_missing_incident_returns_none(
    db: Session,
):
    incident = get_incident(db, 999999999)

    assert incident is None


def test_update_severity(
    db: Session,
    created_incident,
):
    update_data = IncidentUpdate(
        severity=IncidentSeverity.CRITICAL,
    )

    updated = update_incident(
        db,
        created_incident,
        update_data,
    )

    assert updated.severity == IncidentSeverity.CRITICAL


def test_update_status(
    db: Session,
    created_incident,
):
    update_data = IncidentUpdate(
        status=IncidentStatus.ACTIVE,
    )

    updated = update_incident(
        db,
        created_incident,
        update_data,
    )

    assert updated.status == IncidentStatus.ACTIVE


def test_update_description(
    db: Session,
    created_incident,
):
    new_description = "Updated incident description."

    update_data = IncidentUpdate(
        description=new_description,
    )

    updated = update_incident(
        db,
        created_incident,
        update_data,
    )

    assert updated.description == new_description


def test_partial_update_preserves_omitted_fields(
    db: Session,
    created_incident,
):
    original_description = created_incident.description
    original_status = created_incident.status

    update_data = IncidentUpdate(
        severity=IncidentSeverity.HIGH,
    )

    updated = update_incident(
        db,
        created_incident,
        update_data,
    )

    assert updated.severity == IncidentSeverity.HIGH
    assert updated.description == original_description
    assert updated.status == original_status


def test_updated_at_changes_on_update(
    db: Session,
    created_incident,
):
    original_updated_at = created_incident.updated_at

    update_data = IncidentUpdate(
        description="Timestamp update test.",
    )

    updated = update_incident(
        db,
        created_incident,
        update_data,
    )

    assert updated.updated_at is not None
    assert updated.updated_at >= original_updated_at


def test_delete_existing_incident(
    db: Session,
    incident_data: IncidentCreate,
):
    incident = create_incident(db, incident_data)
    incident_id = incident.id

    result = delete_incident(db, incident_id)

    assert result is True
    assert get_incident(db, incident_id) is None


def test_delete_missing_incident(
    db: Session,
):
    result = delete_incident(db, 999999999)

    assert result is False