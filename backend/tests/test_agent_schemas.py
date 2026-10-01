import pytest
from pydantic import ValidationError

from app.schemas.agent_schemas import AgentResult


def test_agent_result_accepts_valid_data() -> None:
    result = AgentResult(
        incident_id=1,
        agent="rescue",
        status="SUCCESS",
        priority="HIGH",
        recommendation="Dispatch rescue team.",
        required_resources=["ambulance"],
        confidence=0.95,
    )

    assert result.confidence == 0.95


def test_agent_result_rejects_invalid_confidence() -> None:
    with pytest.raises(ValidationError):
        AgentResult(
            incident_id=1,
            agent="rescue",
            status="SUCCESS",
            priority="HIGH",
            recommendation="Dispatch rescue team.",
            confidence=1.5,
        )


def test_agent_result_rejects_unexpected_fields() -> None:
    with pytest.raises(ValidationError):
        AgentResult(
            incident_id=1,
            agent="rescue",
            status="SUCCESS",
            priority="HIGH",
            recommendation="Dispatch rescue team.",
            confidence=0.8,
            unexpected="value",
        )
