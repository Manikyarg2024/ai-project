import re

from app.search import SemanticSearcher


DEFAULT_TOP_K = 3
DEFAULT_CANDIDATE_K = 10


def tokenize(text: str) -> list[str]:
    """Convert text into normalized tokens."""
    return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())


def lexical_score(query: str, content: str) -> float:
    """Calculate simple normalized keyword overlap."""
    query_tokens = set(tokenize(query))
    content_tokens = set(tokenize(content))

    if not query_tokens:
        return 0.0

    overlap = query_tokens.intersection(content_tokens)

    return len(overlap) / len(query_tokens)


def rerank_results(
    query: str,
    results: list[dict],
) -> list[dict]:
    """
    Rerank retrieved candidates using vector similarity
    and lexical keyword overlap.
    """

    reranked = []

    for result in results:
        vector_score = float(result["score"])
        lexical = lexical_score(query, result["content"])

        final_score = (
            0.75 * vector_score
            + 0.25 * lexical
        )

        updated_result = dict(result)

        updated_result["original_score"] = vector_score
        updated_result["lexical_score"] = round(lexical, 6)
        updated_result["final_score"] = round(final_score, 6)

        reranked.append(updated_result)

    reranked.sort(
        key=lambda result: result["final_score"],
        reverse=True,
    )

    return reranked


def retrieve_reranked(
    question: str,
    top_k: int = DEFAULT_TOP_K,
    candidate_k: int = DEFAULT_CANDIDATE_K,
    category: str | None = None,
    min_score: float = 0.0,
    searcher: SemanticSearcher | None = None,
) -> list[dict]:
    """
    Retrieve candidates using semantic search,
    then rerank using lexical + vector relevance.

    An existing searcher can be supplied so the embedding
    model is reused instead of loaded for every query.
    """

    if searcher is None:
        searcher = SemanticSearcher()

    candidates = searcher.search(
        question=question,
        top_k=candidate_k,
        category=category,
        min_score=min_score,
    )

    reranked = rerank_results(
        query=question,
        results=candidates,
    )

    return reranked[:top_k]