import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_valid_event_returns_202(monkeypatch):
    def mock_publish(event_data):
        return True

    monkeypatch.setattr("app.publisher.publish_event", mock_publish)

    response = client.post("/api/events", json={
        "user_id": "550e8400-e29b-41d4-a716-446655440000",
        "event_type": "user_registered",
        "message": "Test message"
    })

    assert response.status_code == 202
    assert response.json()["status"] == "Event published"


def test_invalid_uuid_returns_422():
    response = client.post("/api/events", json={
        "user_id": "invalid-uuid",
        "event_type": "user_registered",
        "message": "Test message"
    })

    assert response.status_code == 422
