
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance

from app.core.config import settings


client = QdrantClient(url=settings.QDRANT_URL)


def create_collection() -> None:
    """
    Create the Qdrant collection if it does not already exist.
    """

    collection_name = settings.COLLECTION_NAME

    existing_collections = [
        collection.name
        for collection in client.get_collections().collections
    ]

    if collection_name not in existing_collections:
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=settings.EMBEDDING_DIMENSION,
                distance=Distance.COSINE,
            ),
        )

        print(f"Collection '{collection_name}' created successfully.")

    else:
        print(f"Collection '{collection_name}' already exists.")
