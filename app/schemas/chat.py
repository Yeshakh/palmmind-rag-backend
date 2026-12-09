
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Schema for incoming chat requests."""

    session_id: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Unique conversation session ID.",
    )

    message: str = Field(
        ...,
        min_length=1,
        description="User's question or message.",
    )


class SourceInfo(BaseModel):
    """Information about a retrieved document chunk."""

    document_id: str
    filename: str
    chunk_index: int
    score: float


class ChatResponse(BaseModel):
    """Schema for chat API responses."""

    session_id: str
    question: str
    answer: str
    sources: list[SourceInfo]
