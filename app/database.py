import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "documents.db"


def get_connection() -> sqlite3.Connection:
    """Create a connection to the SQLite database."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database() -> None:
    """Create database tables using the SQL schema."""
    schema_path = PROJECT_ROOT / "schema.sql"

    with schema_path.open("r", encoding="utf-8") as file:
        schema = file.read()

    with get_connection() as connection:
        connection.executescript(schema)


def insert_document(
    document_id: str,
    title: str,
    content: str,
    source_path: str,
    updated_at: str,
) -> None:
    """Insert a document or update it during re-ingestion."""

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO documents (
                document_id,
                title,
                content,
                source_path,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(document_id)
            DO UPDATE SET
                title = excluded.title,
                content = excluded.content,
                source_path = excluded.source_path,
                updated_at = excluded.updated_at
            """,
            (
                document_id,
                title,
                content,
                source_path,
                updated_at,
            ),
        )

def get_document(document_id: str) -> sqlite3.Row | None:
    """Return a document by ID, or None when it does not exist."""

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                document_id,
                title,
                source_path,
                updated_at
            FROM documents
            WHERE document_id = ?
            """,
            (document_id,),
        ).fetchone()

    return row


def log_processing_event(
    event_type: str,
    document_id: str,
    timestamp: str,
    status: str,
    error_details: str | None = None,
) -> None:
    """Record a document processing event."""
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO processing_events (
                event_type,
                document_id,
                timestamp,
                status,
                error_details
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                event_type,
                document_id,
                timestamp,
                status,
                error_details,
            ),
        )