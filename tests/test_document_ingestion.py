
from app.db.database import SessionLocal
from app.db.models import Document
from app.db.qdrant import client
from app.core.config import settings
from app.services.document_ingestion_service import ingest_document


def test_ingest_document(tmp_path):
    # Create a temporary sample document.
    file_path = tmp_path / "sample.txt"

    file_path.write_text(
        """
        Palmmind is an AI-powered document question-answering system.

        It uses Retrieval-Augmented Generation to answer questions
        using information from uploaded documents.

        Gemini generates embeddings, Qdrant stores document vectors,
        and SQLite stores document metadata.
        """,
        encoding="utf-8",
    )

    db = SessionLocal()
    document_id = None

    try:
        result = ingest_document(
            file_path=str(file_path),
            filename="sample.txt",
            chunking_strategy="recursive",
            db=db,
        )

        document_id = result["document_id"]

        # Verify ingestion response.
        assert result["filename"] == "sample.txt"
        assert result["total_chunks"] > 0

        # Verify SQLite metadata.
        saved_document = db.get(Document, document_id)

        assert saved_document is not None
        assert saved_document.filename == "sample.txt"

        # Verify Qdrant vectors and payloads.
        from qdrant_client.models import Filter, FieldCondition, MatchValue

        points, _ = client.scroll(
            collection_name=settings.COLLECTION_NAME,
            scroll_filter=Filter(
                must=[
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(value=document_id),
                    )
                ]
            ),
            with_payload=True,
            limit=100,
        )

        assert len(points) == result["total_chunks"]

        for point in points:
            assert point.payload["document_id"] == document_id
            assert point.payload["text"]

    finally:
        # Clean up test data.
        if document_id:
            db.query(Document).filter(
                Document.id == document_id
            ).delete()
            db.commit()

            from qdrant_client.models import Filter, FieldCondition, MatchValue

            points, _ = client.scroll(
                collection_name=settings.COLLECTION_NAME,
                scroll_filter=Filter(
                    must=[
                        FieldCondition(
                            key="document_id",
                            match=MatchValue(value=document_id),
                        )
                    ]
                ),
                limit=100,
            )

            if points:
                client.delete(
                    collection_name=settings.COLLECTION_NAME,
                    points_selector=[point.id for point in points],
                    wait=True,
                )

        db.close()
