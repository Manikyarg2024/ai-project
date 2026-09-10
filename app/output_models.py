from typing import Literal

from pydantic import BaseModel, Field


class SourceReference(BaseModel):
    """A validated reference to a retrieved source chunk."""

    chunk_id: str
    document_id: str
    title: str
    score: float = Field(ge=0.0, le=1.0)
    preview: str



class AnswerResponse(BaseModel):
    """Structured response returned by the grounded Q&A pipeline."""

    request_id: str | None = None
    status: Literal["answered", "insufficient_evidence"]
    answer: str
    sources: list[SourceReference] = Field(default_factory=list)