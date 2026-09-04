

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.db.database import SessionLocal
from app.db.models.incident import Incident
from app.main import app


client = TestClient(app)


@pytest.fixture(autouse=True)
def cleanup_incidents():
    yield

    db = SessionLocal()

    try:
        db.execute(delete(Incident))
        db.commit()
    finally:
        db.close()


def incident_payload() -> dict:
    return {
        "incident_type": "FLOOD",
        "title": "Test Flood",
        "description": "Heavy flooding in the test area.",
        "severity": "HIGH",
        "location_text": "Test Location",
        "latitude": 24.1234,
        "longitude": 80.5678,
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_incident():
    response = client.post(
        "/api/incidents",
        json=incident_payload(),
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["incident_type"] == "FLOOD"
    assert data["title"] == "Test Flood"
    assert data["severity"] == "HIGH"
    assert data["status"] == "REPORTED"
    assert data["latitude"] == 24.1234
    assert data["longitude"] == 80.5678
    assert "created_at" in data
    assert "updated_at" in data


def test_create_incident_rejects_invalid_data():
    payload = incident_payload()
    payload["incident_type"] = "INVALID"
    payload["latitude"] = 100

    response = client.post(
        "/api/incidents",
        json=payload,
    )

    assert response.status_code == 422


def test_get_incidents():
    client.post(
        "/api/incidents",
        json=incident_payload(),
    )

    response = client.get("/api/incidents")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Test Flood"


def test_get_incident_by_id():
    create_response = client.post(
        "/api/incidents",
        json=incident_payload(),
    )

    incident_id = create_response.json()["id"]

    response = client.get(
        f"/api/incidents/{incident_id}",
    )

    assert response.status_code == 200
    assert response.json()["id"] == incident_id


def test_get_nonexistent_incident():
    response = client.get("/api/incidents/999999999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Incident not found"}


def test_update_severity():
    create_response = client.post(
        "/api/incidents",
        json=incident_payload(),
    )

    incident_id = create_response.json()["id"]

    response = client.patch(
        f"/api/incidents/{incident_id}",
        json={"severity": "CRITICAL"},
    )

    assert response.status_code == 200
    assert response.json()["severity"] == "CRITICAL"


def test_update_status():
    create_response = client.post(
        "/api/incidents",
        json=incident_payload(),
    )

    incident_id = create_response.json()["id"]

    response = client.patch(
        f"/api/incidents/{incident_id}",
        json={"status": "ACTIVE"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "ACTIVE"


def test_update_description():
    create_response = client.post(
        "/api/incidents",
        json=incident_payload(),
    )

    incident_id = create_response.json()["id"]

    response = client.patch(
        f"/api/incidents/{incident_id}",
        json={"description": "Updated description."},
    )

    assert response.status_code == 200
    assert response.json()["description"] == "Updated description."


def test_partial_update_preserves_omitted_fields():
    create_response = client.post(
        "/api/incidents",
        json=incident_payload(),
    )

    created = create_response.json()
    incident_id = created["id"]

    response = client.patch(
        f"/api/incidents/{incident_id}",
        json={"severity": "CRITICAL"},
    )

    assert response.status_code == 200

    updated = response.json()

    assert updated["severity"] == "CRITICAL"
    assert updated["status"] == "REPORTED"
    assert updated["description"] == created["description"]
    assert updated["title"] == created["title"]
    assert updated["location_text"] == created["location_text"]


def test_update_rejects_invalid_status():
    create_response = client.post(
        "/api/incidents",
        json=incident_payload(),
    )

    incident_id = create_response.json()["id"]

    response = client.patch(
        f"/api/incidents/{incident_id}",
        json={"status": "INVALID"},
    )

    assert response.status_code == 422


def test_update_rejects_disallowed_fields():
    create_response = client.post(
        "/api/incidents",
        json=incident_payload(),
    )

    incident_id = create_response.json()["id"]

    response = client.patch(
        f"/api/incidents/{incident_id}",
        json={
            "title": "Should Not Change",
            "incident_type": "EARTHQUAKE",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "Test Flood"
    assert data["incident_type"] == "FLOOD"


def test_update_nonexistent_incident():
    response = client.patch(
        "/api/incidents/999999999",
        json={"severity": "HIGH"},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Incident not found"}


def test_delete_incident():
    create_response = client.post(
        "/api/incidents",
        json=incident_payload(),
    )

    incident_id = create_response.json()["id"]

    response = client.delete(
        f"/api/incidents/{incident_id}",
    )

    assert response.status_code == 204
    assert response.content == b""

    get_response = client.get(
        f"/api/incidents/{incident_id}",
    )

    assert get_response.status_code == 404


def test_delete_nonexistent_incident():
    response = client.delete("/api/incidents/999999999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Incident not found"}


def test_create_incident_rejects_invalid_coordinates():
    payload = incident_payload()
    payload["latitude"] = 91

    response = client.post(
        "/api/incidents",
        json=payload,
    )

    assert response.status_code == 422


def test_cors_preflight():
    response = client.options(
        "/api/incidents",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert (
        response.headers.get("access-control-allow-origin")
        == "http://localhost:5173"
    )


def test_openapi_contains_expected_routes():
    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    assert "/health" in paths
    assert "/api/incidents" in paths
    assert "/api/incidents/{incident_id}" in paths

    assert "post" in paths["/api/incidents"]
    assert "get" in paths["/api/incidents"]

    assert "get" in paths["/api/incidents/{incident_id}"]
    assert "patch" in paths["/api/incidents/{incident_id}"]
    assert "delete" in paths["/api/incidents/{incident_id}"]