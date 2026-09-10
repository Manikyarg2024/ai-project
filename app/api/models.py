from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    folder_path: str = Field(min_length=1)


class IngestResponse(BaseModel):
    documents_found: int
    documents_processed: int
    documents_failed: int
    chunk_count: int
    processing_status: str

class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=3, ge=1, le=20)
    min_score: float = Field(default=0.40, ge=0.0, le=1.0)

class DocumentResponse(BaseModel):
    document_id: str
    title: str
    source_path: str
    updated_at: str
    processing_status: str

class ErrorResponse(BaseModel):
    """Consistent error response returned by the API."""

    request_id: str
    error_code: str
    message: str