import argparse

from app.retrieve import format_context, retrieve


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Retrieve context for a question."
    )

    parser.add_argument(
        "question",
        help="Question to retrieve context for.",
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=3,
        help="Number of chunks to retrieve.",
    )

    parser.add_argument(
        "--category",
        help="Optional document category filter.",
    )

    parser.add_argument(
        "--min-score",
        type=float,
        default=0.0,
        help="Minimum similarity score.",
    )

    args = parser.parse_args()

    results = retrieve(
        question=args.question,
        top_k=args.top_k,
        category=args.category,
        min_score=args.min_score,
    )

    context = format_context(results)

    print("=== DAY 07 RETRIEVAL CONTEXT ===")
    print(f"Question       : {args.question}")
    print(f"Top-K          : {args.top_k}")
    print(f"Category       : {args.category or 'None'}")
    print(f"Minimum score  : {args.min_score}")
    print(f"Results        : {len(results)}")
    print()

    print(context)


if __name__ == "__main__":
    main()