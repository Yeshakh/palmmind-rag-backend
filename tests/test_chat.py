
from fastapi.testclient import TestClient

from app.main import app
import app.api.chat_routes as chat_routes


client = TestClient(app)


def test_chat_endpoint_success(monkeypatch):
    def mock_chat(session_id: str, message: str) -> dict:
        return {
            "session_id": session_id,
            "question": message,
            "answer": "Palmmind is an AI-powered document question-answering system.",
            "sources": [
                {
                    "document_id": "test-document-001",
                    "filename": "sample.txt",
                    "chunk_index": 0,
                    "score": 0.95,
                }
            ],
        }

    monkeypatch.setattr(chat_routes, "chat", mock_chat)

    response = client.post(
        "/api/v1/chat/",
        json={
            "session_id": "test-chat-001",
            "message": "What is Palmmind?",
        },
    )

    assert response.status_code == 200
    assert response.json()["session_id"] == "test-chat-001"
    assert response.json()["answer"].startswith("Palmmind")
    assert len(response.json()["sources"]) == 1


def test_chat_endpoint_rejects_empty_message():
    response = client.post(
        "/api/v1/chat/",
        json={
            "session_id": "test-chat-002",
            "message": "",
        },
    )

    assert response.status_code == 422


def test_chat_endpoint_handles_service_error(monkeypatch):
    def mock_chat(session_id: str, message: str) -> dict:
        raise ValueError("Invalid chat request.")

    monkeypatch.setattr(chat_routes, "chat", mock_chat)

    response = client.post(
        "/api/v1/chat/",
        json={
            "session_id": "test-chat-003",
            "message": "Hello",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid chat request."
