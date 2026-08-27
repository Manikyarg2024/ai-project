from datetime import datetime, timezone
from pathlib import Path

from app.database import (
    initialize_database,
    insert_document,
    log_processing_event,
)
from app.embeddings import generate_embeddings
from app.preprocessing import (
    create_chunks,
    parse_document_file,
    write_chunks,
)
from app.vector_store import build_index


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CHUNKS_PATH = PROJECT_ROOT / "data" / "chunks.jsonl"

DEFAULT_CHUNK_SIZE = 500
DEFAULT_OVERLAP = 50


def log_event(
    event_type: str,
    document_id: str,
    status: str,
    error_details: str | None = None,
) -> None:
    """Record a document processing event."""

    log_processing_event(
        event_type=event_type,
        document_id=document_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        status=status,
        error_details=error_details,
    )


def ingest_folder(
    folder_path: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_OVERLAP,
) -> dict[str, int]:
    """
    Ingest all approved documents from a folder.

    A failed document is logged and does not stop
    the remaining documents.
    """

    folder = Path(folder_path)

    if not folder.exists():
        raise FileNotFoundError(
            f"Document folder not found: {folder_path}"
        )

    if not folder.is_dir():
        raise ValueError(
            f"Path is not a directory: {folder_path}"
        )

    initialize_database()

    supported_extensions = {".txt", ".md"}

    files = sorted(
        file_path
        for file_path in folder.iterdir()
        if file_path.is_file()
        and file_path.suffix.lower() in supported_extensions
    )

    all_chunks = []
    processed = 0
    failed = 0

    for file_path in files:

        document_id = file_path.stem

        log_event(
            event_type="ingestion_started",
            document_id=document_id,
            status="started",
        )

        try:
            document = parse_document_file(file_path)

            insert_document(
                document_id=document.document_id,
                title=document.title,
                content=document.content,
                source_path=document.source_path,
                updated_at=document.updated_at,
            )

            chunks = create_chunks(
                document=document,
                chunk_size=chunk_size,
                overlap=overlap,
            )

            all_chunks.extend(chunks)

            log_event(
                event_type="ingestion_completed",
                document_id=document.document_id,
                status="completed",
            )

            processed += 1

        except Exception as exc:

            failed += 1

            log_event(
                event_type="ingestion_failed",
                document_id=document_id,
                status="failed",
                error_details=str(exc),
            )

            print(
                f"FAILED: {file_path.name} - {exc}"
            )

    write_chunks(
        chunks=all_chunks,
        output_path=CHUNKS_PATH,
    )

    if all_chunks:
        generate_embeddings()
        build_index()

    return {
        "documents_found": len(files),
        "documents_processed": processed,
        "documents_failed": failed,
        "chunks_created": len(all_chunks),
    }