from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path

from app.chunker import chunk_text
from app.text_cleaner import clean_text


SUPPORTED_EXTENSIONS = {".txt", ".md"}


@dataclass
class PreprocessedDocument:
    """Represents a cleaned document ready for chunking."""

    document_id: str
    title: str
    category: str
    team: str
    source_path: str
    updated_at: str
    content: str


def parse_document_file(file_path: Path) -> PreprocessedDocument:
    """
    Load and clean a TXT or Markdown document.

    The first four metadata lines are expected to contain:
    Document ID, Title, Category, and Team.
    """

    if not file_path.exists():
        raise FileNotFoundError(
            f"Document file not found: {file_path}"
        )

    if not file_path.is_file():
        raise ValueError(
            f"Path is not a file: {file_path}"
        )

    if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported document type: {file_path.suffix}"
        )

    raw_text = file_path.read_text(encoding="utf-8")

    lines = raw_text.splitlines()

    metadata = {}

    for line in lines[:4]:
        if ":" not in line:
            continue

        key, value = line.split(":", 1)

        metadata[key.strip().lower()] = value.strip()

    required_fields = {
        "document id": "document_id",
        "title": "title",
        "category": "category",
        "team": "team",
    }

    for source_key, target_key in required_fields.items():
        if not metadata.get(source_key):
            raise ValueError(
                f"Missing required metadata: {source_key}"
            )

    content_lines = lines[4:]

    raw_content = "\n".join(content_lines)

    cleaned_content = clean_text(raw_content)

    if not cleaned_content:
        raise ValueError(
            f"Document contains no meaningful content: {file_path}"
        )

    updated_at = datetime.fromtimestamp(
        file_path.stat().st_mtime,
        tz=timezone.utc,
    ).isoformat()

    return PreprocessedDocument(
        document_id=metadata["document id"],
        title=metadata["title"],
        category=metadata["category"],
        team=metadata["team"],
        source_path=str(file_path),
        updated_at=updated_at,
        content=cleaned_content,
    )


def load_documents(folder_path: str) -> list[PreprocessedDocument]:
    """
    Load all supported TXT and Markdown documents from a folder.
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

    documents = []

    for file_path in sorted(folder.iterdir()):
        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        document = parse_document_file(file_path)
        documents.append(document)

    return documents

def create_chunks(
    document: PreprocessedDocument,
    chunk_size: int = 500,
    overlap: int = 50,
) -> list[dict]:
    """Convert a preprocessed document into traceable chunks."""

    chunks = chunk_text(
        document.content,
        chunk_size=chunk_size,
        overlap=overlap,
    )

    records = []

    for index, content in enumerate(chunks):
        records.append(
            {
                "chunk_id": (
                    f"{document.document_id}_chunk_{index:03d}"
                ),
                "document_id": document.document_id,
                "title": document.title,
                "source_path": document.source_path,
                "updated_at": document.updated_at,
                "chunk_index": index,
                "category": document.category,
                "team": document.team,
                "content": content,
            }
        )

    return records

def write_chunks(
    chunks: list[dict],
    output_path: Path,
) -> None:
    """Write chunks to a JSONL file."""

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open(
        "w",
        encoding="utf-8",
    ) as file:
        for chunk in chunks:
            file.write(
                json.dumps(
                    chunk,
                    ensure_ascii=False,
                )
                + "\n"
            )