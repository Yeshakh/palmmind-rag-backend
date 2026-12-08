from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):
    document_id: int
    filename: str
    chunking_strategy: str
    chunk_count: int
    message: str