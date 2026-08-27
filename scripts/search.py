import argparse

from app.search import SemanticSearcher


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Semantic search over the Day 06 FAISS index."
    )

    parser.add_argument(
        "question",
        help="Question to search for.",
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=3,
        help="Number of results to return.",
    )

    parser.add_argument(
    "--category",
    help="Filter results by document category.",
    )

    parser.add_argument(
    "--min-score",
    type=float,
    help="Minimum similarity score.",
    )
    args = parser.parse_args()

    searcher = SemanticSearcher()

    results = searcher.search(
    question=args.question,
    top_k=args.top_k,
    category=args.category,
    min_score=args.min_score,
    )

    print("=== DAY 06 SEMANTIC SEARCH ===")
    print(f"Question: {args.question}")
    print(f"Top-K: {args.top_k}")
    print(f"Category filter: {args.category or 'None'}")
    print(f"Minimum score: {args.min_score if args.min_score is not None else 'None'}")
    print()

    for rank, result in enumerate(results, start=1):
        print(f"--- Result {rank} ---")
        print(f"Score       : {result['score']:.4f}")
        print(f"Chunk ID     : {result['chunk_id']}")
        print(f"Document ID  : {result['document_id']}")
        print(f"Title       : {result['title']}")
        print(f"Category    : {result['category']}")
        print(f"Team        : {result['team']}")
        print(f"Source      : {result['source_path']}")
        print(f"Content     : {result['content']}")
        print()


if __name__ == "__main__":
    main()