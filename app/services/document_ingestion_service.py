
from pathlib import Path
from uuid import uuid4

from sqlalchemy.orm import Session
from qdrant_client.models import PointStruct, PointIdsList

from app.core.config import settings
from app.db.models import Document
from app.db.qdrant import client, create_collection
from app.services.document_service import extract_text
from app.services.chunking_service import (
    fixed_chunking,
    recursive_chunking,
)
from app.services.embedding_service import generate_embedding


def ingest_document(
    file_path: str,
    filename: str,
    chunking_strategy: str,
    db: Session,
) -> dict:
    """
    Extract, chunk, embed, and store a document in Qdrant
    while saving its metadata in SQLite.
    """

    if chunking_strategy not in {"fixed", "recursive"}:
        raise ValueError("Strategy must be fixed or recursive.")

    # 1. Extract document text.
    text = extract_text(file_path)

    # 2. Split text into chunks.
    if chunking_strategy == "fixed":
        chunks = fixed_chunking(text)
    else:
        chunks = recursive_chunking(text)

    if not chunks:
        raise ValueError("No text chunks were generated.")

    # 3. Ensure the Qdrant collection exists.
    create_collection()

    document_id = str(uuid4())
    points = []

    # 4. Generate embeddings and prepare Qdrant points.
    for index, chunk in enumerate(chunks):
        vector = generate_embedding(
            chunk,
            task_type="RETRIEVAL_DOCUMENT",
        )

        if len(vector) != settings.EMBEDDING_DIMENSION:
            raise ValueError(
                f"Expected {settings.EMBEDDING_DIMENSION} embedding "
                f"dimensions, received {len(vector)}."
            )

        point = PointStruct(
            id=str(uuid4()),
            vector=vector,
            payload={
                "document_id": document_id,
                "filename": filename,
                "chunk_index": index,
                "text": chunk,
            },
        )

        points.append(point)

    # 5. Store vectors in Qdrant.
    client.upsert(
        collection_name=settings.COLLECTION_NAME,
        points=points,
        wait=True,
    )

    # 6. Save document metadata in SQLite.
    document = Document(
        id=document_id,
        filename=filename,
        chunking_strategy=chunking_strategy,
        total_chunks=len(chunks),
    )

    try:
        db.add(document)
        db.commit()

    except Exception:
        db.rollback()

        # Remove Qdrant points if the database transaction fails.
        point_ids = [point.id for point in points]

        client.delete(
            collection_name=settings.COLLECTION_NAME,
            points_selector=PointIdsList(points=point_ids),
            wait=True,
        )

        raise

    # 7. Return ingestion information.
    return {
        "document_id": document_id,
        "filename": filename,
        "chunking_strategy": chunking_strategy,
        "total_chunks": len(chunks),
    }
