
from fastapi.testclient import TestClient

from app.main import app
import app.api.document_routes as document_routes


client = TestClient(app)


def test_document_upload_success(monkeypatch):
    def mock_ingest_document(
        file_path: str,
        filename: str,
        chunking_strategy: str,
        db,
    ) -> dict:
        return {
            "document_id": "test-document-001",
            "filename": filename,
            "chunking_strategy": chunking_strategy,
            "total_chunks": 2,
        }

    monkeypatch.setattr(
        document_routes,
        "ingest_document",
        mock_ingest_document,
    )

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "sample.txt",
                b"Palmmind is a RAG application.",
                "text/plain",
            )
        },
        data={"chunking_strategy": "recursive"},
    )

    assert response.status_code == 200
    assert response.json()["filename"] == "sample.txt"
    assert response.json()["total_chunks"] == 2
    assert response.json()["chunking_strategy"] == "recursive"


def test_document_upload_rejects_unsupported_file():
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "sample.docx",
                b"Unsupported document",
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF and TXT files are supported."


def test_document_upload_rejects_empty_file():
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded file is empty."


def test_document_upload_rejects_invalid_chunking_strategy():
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "sample.txt",
                b"Some sample text.",
                "text/plain",
            )
        },
        data={"chunking_strategy": "invalid"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Strategy must be fixed or recursive."
