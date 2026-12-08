
from app.db.qdrant import client, create_collection
from app.core.config import settings


def test_create_qdrant_collection():
    create_collection()

    collections = [
        collection.name
        for collection in client.get_collections().collections
    ]

    assert settings.COLLECTION_NAME in collections

    collection_info = client.get_collection(
        settings.COLLECTION_NAME
    )

    assert collection_info.config.params.vectors.size == 768
