import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError, field_validator

from app.database import initialize_database, insert_document, log_processing_event


class Document(BaseModel):
    document_id: str = Field(..., description="Unique document identifier")
    title: str = Field(..., description="Document title")
    content: str = Field(..., description="Document content")
    source_path: str = Field(..., description="Original document path")
    updated_at: datetime = Field(..., description="Last updated timestamp")

    @field_validator("document_id", "title", "content", "source_path")
    @classmethod
    def validate_not_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be empty")
        return value


def read_json_data(file_path: str) -> dict:
    """Read and parse a JSON document file."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Document file not found: {file_path}"
        )

    if not path.is_file():
        raise ValueError(
            f"Path is not a file: {file_path}"
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON: {exc.msg}"
        ) from exc

    if not isinstance(data, dict):
        raise ValueError(
            "Invalid document format: expected a JSON object"
        )

    return data


def load_document(file_path: str) -> Document:
    """Read and validate a document JSON file."""

    data = read_json_data(file_path)

    try:
        return Document.model_validate(data)
    except ValidationError as exc:
        raise ValueError(
            f"Document validation failed: {exc}"
        ) from exc


def main() -> int:
    """CLI entry point."""

    parser = argparse.ArgumentParser(
        description="Validate and load a document JSON file."
    )

    parser.add_argument(
        "file_path",
        help="Path to the document JSON file",
    )

    args = parser.parse_args()

    # Make sure the database and tables exist.
    initialize_database()

    # Default ID used when the JSON cannot provide one.
    document_id = "UNKNOWN"

    try:
        # Step 1: Read the raw JSON.
        data = read_json_data(args.file_path)

        # Step 2: Get document ID before validation.
        document_id = data.get("document_id", "UNKNOWN")

        # Step 3: Record STARTED event.
        log_processing_event(
            event_type="started",
            document_id=document_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
            status="started",
        )

        # Step 4: Validate the document.
        document = Document.model_validate(data)

        # Step 5: Store the validated document.
        insert_document(
            document_id=document.document_id,
            title=document.title,
            content=document.content,
            source_path=document.source_path,
            updated_at=document.updated_at.isoformat(),
        )

        # Step 6: Record COMPLETED event.
        log_processing_event(
            event_type="completed",
            document_id=document.document_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
            status="completed",
        )

        print("Document loaded successfully")
        print(f"Document ID: {document.document_id}")
        print(f"Title: {document.title}")
        print("Status: completed")

        return 0

    except FileNotFoundError as exc:

        # Record FAILED event.
        log_processing_event(
            event_type="failed",
            document_id=document_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
            status="failed",
            error_details=str(exc),
        )

        print("Document loading failed")
        print(f"Error: {exc}")

        return 1

    except (ValueError, ValidationError) as exc:

        # Record FAILED event.
        log_processing_event(
            event_type="failed",
            document_id=document_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
            status="failed",
            error_details=str(exc),
        )

        print("Document loading failed")
        print(f"Error: {exc}")

        return 1


if __name__ == "__main__":
    raise SystemExit(main())