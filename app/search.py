import json
from pathlib import Path
from typing import Any

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parent.parent

INDEX_PATH = PROJECT_ROOT / "data" / "vector_index" / "index.faiss"
METADATA_PATH = PROJECT_ROOT / "data" / "vector_index" / "metadata.json"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

DEFAULT_TOP_K = 3


class SemanticSearcher:
    """Perform semantic search over the FAISS vector index."""

    def __init__(
        self,
        index_path: Path = INDEX_PATH,
        metadata_path: Path = METADATA_PATH,
        model_name: str = MODEL_NAME,
    ) -> None:
        self.index = faiss.read_index(str(index_path))

        with metadata_path.open("r", encoding="utf-8") as file:
            self.metadata: list[dict[str, Any]] = json.load(file)

        self.model = SentenceTransformer(model_name)

    def search(
        self,
        question: str,
        top_k: int = DEFAULT_TOP_K,
        category: str | None = None,
        min_score: float | None = None,
    ) -> list[dict[str, Any]]:
        """Return the most semantically similar chunks."""

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        if min_score is not None and not 0.0 <= min_score <= 1.0:
            raise ValueError("min_score must be between 0 and 1.")

        candidate_k = self.index.ntotal

        query_embedding = self.model.encode(
            [question],
            normalize_embeddings=True,
        )

        query_vector = np.asarray(
            query_embedding,
            dtype="float32",
        )

        scores, indices = self.index.search(
            query_vector,
            candidate_k,
        )

        results = []

        for score, index_position in zip(scores[0], indices[0]):
            if index_position < 0:
                continue

            score = float(score)
            metadata = self.metadata[index_position]

            if category is not None:
                if metadata["category"].lower() != category.lower():
                    continue

            if min_score is not None and score < min_score:
                continue

            results.append(
                {
                    "score": score,
                    "chunk_id": metadata["chunk_id"],
                    "document_id": metadata["document_id"],
                    "title": metadata["title"],
                    "content": metadata["content"],
                    "source_path": metadata["source_path"],
                    "updated_at": metadata["updated_at"],
                    "chunk_index": metadata["chunk_index"],
                    "category": metadata["category"],
                    "team": metadata["team"],
                }
            )

            if len(results) >= top_k:
                break

        return results