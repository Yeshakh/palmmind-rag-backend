from app.services.chunking_service import (
    fixed_chunking,
    recursive_chunking,
)


def test_fixed_chunking():
    text = "A" * 2500

    chunks = fixed_chunking(text, 1000, 200)

    assert len(chunks) == 4
    assert all(len(chunk) <= 1000 for chunk in chunks)


def test_recursive_chunking():
    text = (
        "First paragraph contains some information.\n\n"
        "Second paragraph contains more information.\n\n"
        "Third paragraph contains additional information."
    )

    chunks = recursive_chunking(text, 60, 10)

    assert len(chunks) >= 2