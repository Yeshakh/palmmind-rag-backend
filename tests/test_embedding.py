from app.services.embedding_service import generate_embedding


def test_generate_embedding():
    text = "Palmmind is an AI-powered document question-answering system."

    vector = generate_embedding(
        text,
        task_type="RETRIEVAL_DOCUMENT",
    )

    assert len(vector) == 768
    assert all(isinstance(value, float) for value in vector)