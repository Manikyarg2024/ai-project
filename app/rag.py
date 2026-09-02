from app.generate import generate_grounded_answer
from app.output_models import AnswerResponse
from app.retrieve import retrieve


DEFAULT_TOP_K = 3
DEFAULT_MIN_SCORE = 0.40


def retrieve_context(query: str) -> list[str]:
    """Retrieve relevant context for a query."""
    results = retrieve(
        question=query,
        top_k=DEFAULT_TOP_K,
        min_score=DEFAULT_MIN_SCORE,
    )

    return [result["content"] for result in results]


def should_abstain(results: list[dict]) -> bool:
    """
    Return True when there is not enough retrieved evidence
    to generate a grounded answer.
    """
    return len(results) == 0


def create_abstention_response() -> AnswerResponse:
    """Create a safe response when evidence is insufficient."""
    return AnswerResponse(
        status="insufficient_evidence",
        answer=(
            "There is insufficient evidence in the provided "
            "documents to answer this question."
        ),
        sources=[],
    )


def answer_question(
    question: str,
    top_k: int = DEFAULT_TOP_K,
    min_score: float = DEFAULT_MIN_SCORE,
) -> AnswerResponse:
    """
    Run the complete grounded RAG question-answering pipeline.
    """
    results = retrieve(
        question=question,
        top_k=top_k,
        min_score=min_score,
    )

    if should_abstain(results):
        return create_abstention_response()

    return generate_grounded_answer(
        question=question,
        results=results,
    )