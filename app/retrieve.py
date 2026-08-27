from app.search import SemanticSearcher


DEFAULT_TOP_K = 3
DEFAULT_MIN_SCORE = 0.0


def retrieve(
    question: str,
    top_k: int = DEFAULT_TOP_K,
    category: str | None = None,
    min_score: float = DEFAULT_MIN_SCORE,
) -> list[dict]:
    """
    Retrieve relevant chunks for a question.

    Applies top-k, optional category filtering,
    and minimum similarity score.
    """

    searcher = SemanticSearcher()

    return searcher.search(
        question=question,
        top_k=top_k,
        category=category,
        min_score=min_score,
    )


def format_context(results: list[dict]) -> str:
    """
    Format retrieved chunks into stable, traceable context.
    """

    if not results:
        return "No relevant evidence found."

    seen_chunks = set()
    context_parts = []

    for result in results:
        chunk_id = result["chunk_id"]

        if chunk_id in seen_chunks:
            continue

        seen_chunks.add(chunk_id)

        source_label = (
            f"[Source: {result['document_id']} | "
            f"{result['title']} | "
            f"Chunk: {chunk_id}]"
        )

        context_parts.append(
            f"{source_label}\n"
            f"{result['content']}"
        )

    return "\n\n".join(context_parts)