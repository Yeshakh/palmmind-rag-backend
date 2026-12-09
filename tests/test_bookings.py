
from fastapi.testclient import TestClient

from app.main import app
import app.api.booking_routes as booking_routes


client = TestClient(app)


def test_booking_endpoint_success(monkeypatch):
    def mock_process_booking(session_id: str, message: str) -> dict:
        return {
            "status": "confirmed",
            "message": "Your interview booking has been confirmed!",
            "missing_fields": [],
            "booking_id": "test-booking-001",
            "booking": {
                "name": "Alex Sharma",
                "email": "alex@example.com",
                "interview_date": "2026-12-15",
                "interview_time": "10:30",
            },
        }

    monkeypatch.setattr(
        booking_routes,
        "process_booking",
        mock_process_booking,
    )

    response = client.post(
        "/api/v1/bookings/",
        json={
            "session_id": "booking-test-001",
            "message": "Book my interview.",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "confirmed"
    assert response.json()["booking"]["name"] == "Alex Sharma"
    assert response.json()["booking_id"] == "test-booking-001"


def test_booking_endpoint_needs_information(monkeypatch):
    def mock_process_booking(session_id: str, message: str) -> dict:
        return {
            "status": "needs_information",
            "message": "Please provide your email address.",
            "missing_fields": ["email"],
            "booking_id": None,
            "booking": None,
        }

    monkeypatch.setattr(
        booking_routes,
        "process_booking",
        mock_process_booking,
    )

    response = client.post(
        "/api/v1/bookings/",
        json={
            "session_id": "booking-test-002",
            "message": "I want to book an interview.",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "needs_information"
    assert "email" in response.json()["missing_fields"]


def test_booking_endpoint_rejects_empty_message():
    response = client.post(
        "/api/v1/bookings/",
        json={
            "session_id": "booking-test-003",
            "message": "",
        },
    )

    assert response.status_code == 422


def test_booking_endpoint_handles_service_error(monkeypatch):
    def mock_process_booking(session_id: str, message: str) -> dict:
        raise ValueError("Invalid booking request.")

    monkeypatch.setattr(
        booking_routes,
        "process_booking",
        mock_process_booking,
    )

    response = client.post(
        "/api/v1/bookings/",
        json={
            "session_id": "booking-test-004",
            "message": "Book an interview.",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid booking request."
