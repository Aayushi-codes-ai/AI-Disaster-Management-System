from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.incident_schemas import (
    IncidentCreate,
    IncidentResponse,
    IncidentUpdate,
)
from app.services.incident_service import (
    create_incident,
    delete_incident,
    get_all_incidents,
    get_incident,
    update_incident,
)

router = APIRouter(
    prefix="/api/incidents",
    tags=["incidents"],
)


@router.post(
    "",
    response_model=IncidentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_incident_endpoint(
    incident_data: IncidentCreate,
    db: Session = Depends(get_db),
) -> IncidentResponse:
    """Create a new incident."""

    try:
        incident = create_incident(db, incident_data)
        return IncidentResponse.model_validate(incident)
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create incident",
        )


@router.get(
    "",
    response_model=list[IncidentResponse],
    status_code=status.HTTP_200_OK,
)
def list_incidents(
    db: Session = Depends(get_db),
) -> list[IncidentResponse]:
    """Return all incidents, newest first."""

    try:
        incidents = get_all_incidents(db)
        return [
            IncidentResponse.model_validate(incident)
            for incident in incidents
        ]
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve incidents",
        )


@router.get(
    "/{incident_id}",
    response_model=IncidentResponse,
    status_code=status.HTTP_200_OK,
)
def get_incident_endpoint(
    incident_id: int,
    db: Session = Depends(get_db),
) -> IncidentResponse:
    """Return one incident by ID."""

    try:
        incident = get_incident(db, incident_id)
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve incident",
        )

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found",
        )

    return IncidentResponse.model_validate(incident)


@router.patch(
    "/{incident_id}",
    response_model=IncidentResponse,
    status_code=status.HTTP_200_OK,
)
def update_incident_endpoint(
    incident_id: int,
    incident_data: IncidentUpdate,
    db: Session = Depends(get_db),
) -> IncidentResponse:
    """Update an existing incident."""

    try:
        incident = get_incident(db, incident_id)

        if incident is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Incident not found",
            )

        incident = update_incident(
            db,
            incident,
            incident_data,
        )

        return IncidentResponse.model_validate(incident)

    except HTTPException:
        raise
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to update incident",
        )


@router.delete(
    "/{incident_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_incident_endpoint(
    incident_id: int,
    db: Session = Depends(get_db),
) -> Response:
    """Delete an existing incident."""

    try:
        deleted = delete_incident(db, incident_id)
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to delete incident",
        )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)