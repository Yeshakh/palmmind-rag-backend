
from typing import Literal


def fixed_chunking(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200,
) -> list[str]:
    """Split text into fixed character-sized chunks."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size.")

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def recursive_chunking(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200,
) -> list[str]:
    """Split text using paragraph, sentence and word boundaries."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size.")

    separators = ["\n\n", "\n", ". ", " "]

    def split_recursively(content: str) -> list[str]:
        content = content.strip()

        if len(content) <= chunk_size:
            return [content] if content else []

        for separator in separators:
            parts = content.split(separator)

            if len(parts) == 1:
                continue

            result = []
            current = ""

            for part in parts:
                candidate = (
                    current + separator + part if current else part
                )

                if len(candidate) <= chunk_size:
                    current = candidate
                else:
                    if current:
                        result.extend(split_recursively(current))
                    current = part

            if current:
                result.extend(split_recursively(current))

            return result

        # Last resort: split an exceptionally long unbroken string.
        return [
            content[i:i + chunk_size]
            for i in range(0, len(content), chunk_size)
        ]

    raw_chunks = split_recursively(text)

    # Add overlap between resulting chunks.
    chunks = []

    for index, chunk in enumerate(raw_chunks):
        if index > 0:
            prefix = raw_chunks[index - 1][-overlap:] if overlap else ""
            chunk = prefix + chunk

        chunks.append(chunk)

    return chunks


def chunk_text(
    text: str,
    strategy: Literal["fixed", "recursive"],
    chunk_size: int = 1000,
    overlap: int = 200,
) -> list[str]:
    if strategy == "fixed":
        return fixed_chunking(text, chunk_size, overlap)

    if strategy == "recursive":
        return recursive_chunking(text, chunk_size, overlap)

    raise ValueError("Unsupported chunking strategy.")
