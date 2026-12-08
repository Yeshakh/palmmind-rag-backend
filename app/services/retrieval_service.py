
from qdrant_client.models import Filter, FieldCondition, MatchValue

from app.db.qdrant import client
from app.core.config import settings
from app.services.embedding_service import generate_embedding


def retrieve_relevant_chunks(
    query: str,
    top_k: int = 5,
    document_id: str | None = None,
) -> list[dict]:
    """
    Convert a user query into an embedding and retrieve
    the most relevant document chunks from Qdrant.
    """

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    # Step 1: Generate embedding for the user's question.
    query_vector = generate_embedding(
        query,
        task_type="RETRIEVAL_QUERY",
        )

    # Step 2: Build an optional document filter.
    query_filter = None

    if document_id:
        query_filter = Filter(
            must=[
                FieldCondition(
                    key="document_id",
                    match=MatchValue(value=document_id),
                )
            ]
        )

    # Step 3: Search Qdrant.
    results = client.query_points(
        collection_name=settings.COLLECTION_NAME,
        query=query_vector,
        query_filter=query_filter,
        limit=top_k,
        with_payload=True,
    ).points

    # Step 4: Return relevant chunks and metadata.
    retrieved_chunks = []

    for result in results:
        payload = result.payload or {}

        retrieved_chunks.append({
            "document_id": payload.get("document_id"),
            "filename": payload.get("filename"),
            "chunk_index": payload.get("chunk_index"),
            "text": payload.get("text"),
            "score": result.score,
        })

    return retrieved_chunks
