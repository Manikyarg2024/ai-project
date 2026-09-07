import hashlib
import json
from pathlib import Path
from typing import Any

from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CHUNKS_PATH = PROJECT_ROOT / "data" / "chunks.jsonl"
EMBEDDINGS_PATH = PROJECT_ROOT / "data" / "embeddings.jsonl"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
BATCH_SIZE = 16


def load_chunks(
    chunks_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Load chunks from a JSONL dataset."""
    if chunks_path is None:
        chunks_path = CHUNKS_PATH

    chunks = []

    with chunks_path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                chunks.append(json.loads(line))

    return chunks


def content_hash(content: str) -> str:
    """Return a stable SHA-256 hash for chunk content."""
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def load_existing_embeddings(
    embeddings_path: Path | None = None,
) -> dict[str, dict[str, Any]]:
    """Load previously generated embeddings indexed by chunk ID."""
    if embeddings_path is None:
        embeddings_path = EMBEDDINGS_PATH

    if not embeddings_path.exists():
        return {}

    existing = {}

    with embeddings_path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                record = json.loads(line)
                existing[record["chunk_id"]] = record

    return existing


def generate_embeddings(
    chunks_path: Path | None = None,
    embeddings_path: Path | None = None,
) -> None:
    """Generate and persist embeddings for all chunks."""
    if chunks_path is None:
        chunks_path = CHUNKS_PATH

    if embeddings_path is None:
        embeddings_path = EMBEDDINGS_PATH

    chunks = load_chunks(chunks_path)
    existing = load_existing_embeddings(embeddings_path)

    model = SentenceTransformer(MODEL_NAME)

    records = []
    reused_count = 0
    generated_count = 0

    texts_to_encode = []
    chunks_to_encode = []

    for chunk in chunks:
        chunk_id = chunk["chunk_id"]
        current_hash = content_hash(chunk["content"])

        previous = existing.get(chunk_id)

        if (
            previous
            and previous.get("content_hash") == current_hash
            and previous.get("embedding_model") == MODEL_NAME
        ):
            records.append(previous)
            reused_count += 1
            continue

        texts_to_encode.append(chunk["content"])
        chunks_to_encode.append(chunk)

    if texts_to_encode:
        embeddings = model.encode(
            texts_to_encode,
            batch_size=BATCH_SIZE,
            show_progress_bar=True,
            normalize_embeddings=True,
        )

        for chunk, embedding in zip(chunks_to_encode, embeddings):
            record = {
                **chunk,
                "content_hash": content_hash(chunk["content"]),
                "embedding_model": MODEL_NAME,
                "embedding_dimension": len(embedding),
                "embedding": embedding.tolist(),
            }

            records.append(record)
            generated_count += 1

    records.sort(key=lambda record: record["chunk_id"])

    embeddings_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with embeddings_path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record) + "\n")

    print("=== DAY 09 EMBEDDINGS ===")
    print(f"Chunks loaded       : {len(chunks)}")
    print(f"Embeddings generated: {generated_count}")
    print(f"Embeddings reused   : {reused_count}")
    print(f"Embedding model     : {MODEL_NAME}")

    if records:
        print(
            f"Embedding dimension : "
            f"{records[0]['embedding_dimension']}"
        )

    print(f"Output file         : {embeddings_path}")


if __name__ == "__main__":
    generate_embeddings()
