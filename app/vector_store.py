import json
from pathlib import Path
from typing import Any

import faiss
import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parent.parent

EMBEDDINGS_PATH = PROJECT_ROOT / "data" / "embeddings.jsonl"
INDEX_DIR = PROJECT_ROOT / "data" / "vector_index"

INDEX_PATH = INDEX_DIR / "index.faiss"
METADATA_PATH = INDEX_DIR / "metadata.json"


def load_embeddings(
    embeddings_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Load embedding records from JSONL."""
    if embeddings_path is None:
        embeddings_path = EMBEDDINGS_PATH

    records = []

    with embeddings_path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def build_index(
    embeddings_path: Path | None = None,
    index_dir: Path | None = None,
) -> None:
    """Build and persist the FAISS vector index."""
    if embeddings_path is None:
        embeddings_path = EMBEDDINGS_PATH

    if index_dir is None:
        index_dir = INDEX_DIR

    records = load_embeddings(embeddings_path)

    if not records:
        raise ValueError("No embeddings found.")

    vectors = np.array(
        [record["embedding"] for record in records],
        dtype="float32",
    )

    dimension = vectors.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(vectors)

    index_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    index_path = index_dir / "index.faiss"
    metadata_path = index_dir / "metadata.json"

    faiss.write_index(
        index,
        str(index_path),
    )

    metadata = []

    for record in records:
        metadata.append(
            {
                "chunk_id": record["chunk_id"],
                "document_id": record["document_id"],
                "title": record["title"],
                "source_path": record["source_path"],
                "updated_at": record["updated_at"],
                "chunk_index": record["chunk_index"],
                "category": record["category"],
                "team": record["team"],
                "content": record["content"],
            }
        )

    with metadata_path.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            metadata,
            file,
            indent=2,
        )

    print("=== DAY 09 VECTOR INDEX ===")
    print(f"Vectors loaded  : {len(records)}")
    print(f"Vector dimension: {dimension}")
    print(f"Index type      : FAISS IndexFlatIP")
    print(f"Index size      : {index.ntotal}")
    print(f"Index file      : {index_path}")
    print(f"Metadata file   : {metadata_path}")


if __name__ == "__main__":
    build_index()
