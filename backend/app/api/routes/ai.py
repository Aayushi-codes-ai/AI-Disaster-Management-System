from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.agents.llm.factory import create_llm_provider
from app.agents.orchestrator import DisasterOrchestrator
from app.db.database import get_db
from app.db.models.incident import Incident
from app.schemas.agent_schemas import IncidentContext
from app.services.incident_service import get_incident


router = APIRouter(
    prefix="/api/incidents",
    tags=["AI analysis"],
)


@router.post(
    "/{incident_id}/analyze",
    status_code=status.HTTP_200_OK,
)
def analyze_incident(
    incident_id: int,
    db: Session = Depends(get_db),
) -> dict:
    """Run multi-agent AI analysis for an existing incident."""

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

    context = IncidentContext(
        incident_id=incident.id,
        incident_type=incident.incident_type,
        title=incident.title,
        severity=incident.severity,
        description=incident.description,
        location={
            "location_text": incident.location_text,
            "latitude": incident.latitude,
            "longitude": incident.longitude,
        },
        status=incident.status,
    )

    try:
        llm = create_llm_provider()
        orchestrator = DisasterOrchestrator(llm)

        result = orchestrator.run(context)

        return {
            "incident": {
                "id": incident.id,
                "title": incident.title,
            },
            "analysis": result,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI analysis failed: {exc}",
        )