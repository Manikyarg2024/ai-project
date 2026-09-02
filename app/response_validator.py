from app.output_models import AnswerResponse, SourceReference


def validate_citations(
    response: AnswerResponse,
    retrieved_results: list[dict],
) -> AnswerResponse:
    """
    Validate that every cited source exists in the retrieved results.

    Only retrieved chunks are allowed to appear in the final response.
    """
    retrieved_by_chunk = {
        result["chunk_id"]: result
        for result in retrieved_results
    }

    validated_sources = []

    for source in response.sources:
        result = retrieved_by_chunk.get(source.chunk_id)

        if result is None:
            raise ValueError(
                f"Invalid citation: {source.chunk_id} "
                "was not present in retrieved results."
            )

        validated_sources.append(
            SourceReference(
                chunk_id=result["chunk_id"],
                document_id=result["document_id"],
                title=result["title"],
                score=result["score"],
                preview=result["content"][:200],
            )
        )

    return AnswerResponse(
        status=response.status,
        answer=response.answer,
        sources=validated_sources,
    )