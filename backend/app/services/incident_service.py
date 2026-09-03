from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.models.incident import Incident
from app.schemas.incident_schemas import IncidentCreate, IncidentUpdate


def create_incident(
    db: Session,
    incident_data: IncidentCreate,
) -> Incident:
    """Create and persist a new incident."""

    incident = Incident(
        incident_type=incident_data.incident_type,
        title=incident_data.title,
        description=incident_data.description,
        severity=incident_data.severity,
        location_text=incident_data.location_text,
        latitude=incident_data.latitude,
        longitude=incident_data.longitude,
    )

    try:
        db.add(incident)
        db.commit()
        db.refresh(incident)
        return incident
    except SQLAlchemyError:
        db.rollback()
        raise


def get_all_incidents(db: Session) -> list[Incident]:
    """Return all incidents, newest first."""

    statement = select(Incident).order_by(Incident.created_at.desc(),Incident.id.desc(),)

    return list(db.scalars(statement).all())


def get_incident(
    db: Session,
    incident_id: int,
) -> Incident | None:
    """Return an incident by ID, or None if it does not exist."""

    return db.get(Incident, incident_id)


def update_incident(
    db: Session,
    incident: Incident,
    incident_data: IncidentUpdate,
) -> Incident:
    """Update only the fields allowed by IncidentUpdate."""

    update_data = incident_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(incident, field, value)

    try:
        db.commit()
        db.refresh(incident)
        return incident
    except SQLAlchemyError:
        db.rollback()
        raise


def delete_incident(
    db: Session,
    incident_id: int,
) -> bool:
    """Delete an incident by ID.

    Returns True when an incident was deleted and False when
    no incident with the given ID exists.
    """

    incident = db.get(Incident, incident_id)

    if incident is None:
        return False

    try:
        db.delete(incident)
        db.commit()
        return True
    except SQLAlchemyError:
        db.rollback()
        raise