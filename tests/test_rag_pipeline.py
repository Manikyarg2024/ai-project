import json
from pathlib import Path

from app import ingest
from app import retrieve


def create_test_document(
    folder: Path,
    document_id: str,
    title: str,
    category: str,
    team: str,
    content: str,
) -> Path:
    """Create a small approved document for integration testing."""

    file_path = folder / f"{document_id}.md"

    text = (
        f"Document ID: {document_id}\n"
        f"Title: {title}\n"
        f"Category: {category}\n"
        f"Team: {team}\n\n"
        f"{content}\n"
    )

    file_path.write_text(
        text,
        encoding="utf-8",
    )

    return file_path


def test_ingest_then_retrieve(tmp_path, monkeypatch):
    """A document should be ingestible and retrievable."""

    documents_dir = tmp_path / "documents"
    documents_dir.mkdir()

    create_test_document(
        folder=documents_dir,
        document_id="test_001",
        title="Test Access Management",
        category="Security",
        team="Security Operations",
        content="""
# Access Management

## Approval Process

Access requests must be approved by the responsible manager
before access is granted.

## Review

Access permissions should be reviewed periodically.
""",
    )

    chunks_path = tmp_path / "chunks.jsonl"
    embeddings_path = tmp_path / "embeddings.jsonl"
    index_dir = tmp_path / "vector_index"

    monkeypatch.setattr(
        ingest,
        "CHUNKS_PATH",
        chunks_path,
    )

    monkeypatch.setattr(
        "app.embeddings.CHUNKS_PATH",
        chunks_path,
    )

    monkeypatch.setattr(
        "app.embeddings.EMBEDDINGS_PATH",
        embeddings_path,
    )

    monkeypatch.setattr(
        "app.vector_store.EMBEDDINGS_PATH",
        embeddings_path,
    )

    monkeypatch.setattr(
        "app.vector_store.INDEX_DIR",
        index_dir,
    )

    monkeypatch.setattr(
        "app.vector_store.INDEX_PATH",
        index_dir / "index.faiss",
    )

    monkeypatch.setattr(
        "app.vector_store.METADATA_PATH",
        index_dir / "metadata.json",
    )

    result = ingest.ingest_folder(
        folder_path=str(documents_dir),
        chunk_size=500,
        overlap=50,
    )

    assert result["documents_found"] == 1
    assert result["documents_processed"] == 1
    assert result["documents_failed"] == 0
    assert result["chunks_created"] > 0

    searcher = retrieve.SemanticSearcher(
        index_path=index_dir / "index.faiss",
        metadata_path=index_dir / "metadata.json",
    )

    results = searcher.search(
        question="Who must approve access requests?",
        top_k=3,
    )

    assert results
    assert results[0]["document_id"] == "test_001"


def test_format_context_has_stable_source_label():
    """Formatted context should contain a stable source label."""

    results = [
        {
            "chunk_id": "test_001_chunk_000",
            "document_id": "test_001",
            "title": "Test Access Management",
            "content": "Access requests require approval.",
        }
    ]

    context = retrieve.format_context(results)

    assert (
        "[Source: test_001 | Test Access Management | "
        "Chunk: test_001_chunk_000]"
    ) in context

def test_failed_document_does_not_stop_ingestion(
    tmp_path,
    monkeypatch,
):
    """A failed document should be logged while valid documents continue."""

    documents_dir = tmp_path / "documents"
    documents_dir.mkdir()

    create_test_document(
        folder=documents_dir,
        document_id="test_001",
        title="Valid Document",
        category="HR",
        team="People Operations",
        content="""
# Employee Onboarding

New employees must complete the approved onboarding process.
""",
    )

    invalid_file = documents_dir / "test_002.md"

    invalid_file.write_text(
        """Document ID: test_002
Title: Invalid Document
Category: HR

This document is missing the required Team metadata.
""",
        encoding="utf-8",
    )

    chunks_path = tmp_path / "chunks.jsonl"
    embeddings_path = tmp_path / "embeddings.jsonl"
    index_dir = tmp_path / "vector_index"
    database_path = tmp_path / "documents.db"

    monkeypatch.setattr(
        ingest,
        "CHUNKS_PATH",
        chunks_path,
    )

    monkeypatch.setattr(
        "app.embeddings.CHUNKS_PATH",
        chunks_path,
    )

    monkeypatch.setattr(
        "app.embeddings.EMBEDDINGS_PATH",
        embeddings_path,
    )

    monkeypatch.setattr(
        "app.vector_store.EMBEDDINGS_PATH",
        embeddings_path,
    )

    monkeypatch.setattr(
        "app.vector_store.INDEX_DIR",
        index_dir,
    )

    monkeypatch.setattr(
        "app.vector_store.INDEX_PATH",
        index_dir / "index.faiss",
    )

    monkeypatch.setattr(
        "app.vector_store.METADATA_PATH",
        index_dir / "metadata.json",
    )

    monkeypatch.setattr(
        "app.database.DATABASE_PATH",
        database_path,
    )

    result = ingest.ingest_folder(
        folder_path=str(documents_dir),
        chunk_size=500,
        overlap=50,
    )

    assert result["documents_found"] == 2
    assert result["documents_processed"] == 1
    assert result["documents_failed"] == 1
    assert result["chunks_created"] > 0