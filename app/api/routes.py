 

from fastapi import APIRouter, HTTPException, Request


from app.api.models import (
    AskRequest,
    DocumentResponse,
    IngestRequest,
    IngestResponse,
)

from app.database import get_document, log_retrieved_source
from app.ingest import ingest_folder
from app.rag import answer_question
from app.output_models import AnswerResponse

# API routes remain synchronous because the current RAG pipeline uses
# synchronous database, file, retrieval, and model-provider operations.
# FastAPI executes synchronous route handlers in its threadpool, avoiding
# blocking the main event loop.

router = APIRouter()


@router.get("/")
def root() -> dict[str, str]:
    return {"message": "Enterprise AI RAG API is running"}


@router.get("/health")
def health(request: Request) -> dict:
    config = request.app.state.config

    return {
        "status": "ok",
        "dependencies": {
            "openrouter_api_key": config.openrouter_api_key_configured,
            "openrouter_model": config.openrouter_model_configured,
        },
    }


@router.post("/ingest", response_model=IngestResponse)
def ingest(request: IngestRequest) -> IngestResponse:
    try:
        result = ingest_folder(request.folder_path)

        processing_status = (
            "completed"
            if result["documents_failed"] == 0
            else "completed_with_errors"
        )

        return IngestResponse(
            documents_found=result["documents_found"],
            documents_processed=result["documents_processed"],
            documents_failed=result["documents_failed"],
            chunk_count=result["chunks_created"],
            processing_status=processing_status,
        )

    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Document folder not found") from exc

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc



@router.post("/ask", response_model=AnswerResponse)
def ask(request: AskRequest, http_request: Request) -> AnswerResponse:
    response = answer_question(
        question=request.question,
        top_k=request.top_k,
        min_score=request.min_score,
    )

    response.request_id = http_request.state.request_id

    for rank, source in enumerate(response.sources, start=1):
        log_retrieved_source(
            request_id=http_request.state.request_id,
            source_id=source.chunk_id,
            score=source.score,
            rank=rank,
        )

    return response

@router.get("/documents/{document_id}", response_model=DocumentResponse)
def get_document_by_id(document_id: str) -> DocumentResponse:
    document = get_document(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    return DocumentResponse(
        document_id=document["document_id"],
        title=document["title"],
        source_path=document["source_path"],
        updated_at=document["updated_at"],
        processing_status="completed",
    )