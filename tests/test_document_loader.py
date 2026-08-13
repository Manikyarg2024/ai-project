import json
import sqlite3
from pathlib import Path

import pytest

from app.database import log_processing_event
from app.document_loader import Document, load_document


def test_valid_document(tmp_path):
    """A valid document should load successfully."""

    document_data = {
        "document_id": "TEST-001",
        "title": "Test Document",
        "content": "This is valid test content.",
        "source_path": "/documents/test.pdf",
        "updated_at": "2026-08-13T10:00:00Z",
    }

    file_path = tmp_path / "valid.json"
    file_path.write_text(
        json.dumps(document_data),
        encoding="utf-8",
    )

    document = load_document(str(file_path))

    assert document.document_id == "TEST-001"
    assert document.title == "Test Document"
    assert document.content == "This is valid test content."


def test_missing_required_field(tmp_path):
    """A document missing a required field should fail validation."""

    document_data = {
        "document_id": "TEST-002",
        "title": "Missing Content",
        "source_path": "/documents/test.pdf",
        "updated_at": "2026-08-13T10:00:00Z",
    }

    file_path = tmp_path / "missing_field.json"
    file_path.write_text(
        json.dumps(document_data),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Document validation failed"):
        load_document(str(file_path))


def test_malformed_json(tmp_path):
    """Malformed JSON should produce a useful error."""

    file_path = tmp_path / "malformed.json"
    file_path.write_text(
        '{"document_id": "TEST-003", "title": "Broken"',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Invalid JSON"):
        load_document(str(file_path))


def test_missing_file(tmp_path):
    """A missing file should raise FileNotFoundError."""

    file_path = tmp_path / "does_not_exist.json"

    with pytest.raises(FileNotFoundError, match="Document file not found"):
        load_document(str(file_path))


def test_successful_sql_event_insertion(tmp_path):
    """A processing event should be inserted into the temporary database."""

    database_path = tmp_path / "test.db"

    connection = sqlite3.connect(database_path)

    connection.execute(
        """
        CREATE TABLE processing_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            document_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            status TEXT NOT NULL,
            error_details TEXT
        )
        """
    )

    connection.commit()
    connection.close()

    # Temporarily replace the database connection used by the application.
    import app.database as database_module

    original_database_path = database_module.DATABASE_PATH
    database_module.DATABASE_PATH = Path(database_path)

    try:
        log_processing_event(
            event_type="completed",
            document_id="TEST-005",
            timestamp="2026-08-13T10:00:00+00:00",
            status="completed",
        )

        connection = sqlite3.connect(database_path)

        row = connection.execute(
            """
            SELECT event_type, document_id, status
            FROM processing_events
            WHERE document_id = ?
            """,
            ("TEST-005",),
        ).fetchone()

        connection.close()

        assert row == (
            "completed",
            "TEST-005",
            "completed",
        )

    finally:
        database_module.DATABASE_PATH = original_database_path