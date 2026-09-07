import json
from pathlib import Path

from app.search import SemanticSearcher


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = PROJECT_ROOT / "datasets" / "retrieval_test_cases.json"
INDEX_PATH = PROJECT_ROOT / "data" / "vector_index" / "index.faiss"
METADATA_PATH = PROJECT_ROOT / "data" / "vector_index" / "metadata.json"
OUTPUT_PATH = PROJECT_ROOT / "evals" / "day9_baseline_metrics.json"

TOP_K = 3
MIN_SCORE = 0.40


def load_dataset() -> list[dict]:
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def reciprocal_rank(results: list[dict], expected_source: str) -> float:
    for rank, result in enumerate(results, start=1):
        if result["document_id"] == expected_source:
            return 1.0 / rank

    return 0.0


def main() -> None:
    dataset = load_dataset()

    searcher = SemanticSearcher(
    index_path=INDEX_PATH,
    metadata_path=METADATA_PATH,
)

    question_results = []

    for case in dataset:
        question_id = case["id"]
        question = case["question"]
        expected_source = case["expected_document_id"]

        results = searcher.search(
            question=question,
            top_k=TOP_K,
            min_score=MIN_SCORE,
        )

        retrieved_sources = [
            result["document_id"]
            for result in results
        ]

        hit = expected_source in retrieved_sources

        question_results.append(
            {
                "question_id": question_id,
                "question": question,
                "expected_source": expected_source,
                "retrieved_sources": retrieved_sources,
                "hit": hit,
                "reciprocal_rank": reciprocal_rank(
                    results,
                    expected_source,
                ),
            }
        )

    total = len(question_results)

    hit_rate = (
        sum(result["hit"] for result in question_results) / total
        if total
        else 0.0
    )

    recall_at_k = hit_rate

    mrr = (
        sum(result["reciprocal_rank"] for result in question_results) / total
        if total
        else 0.0
    )

    report = {
        "experiment": "day9_baseline",
        "config": {
            "top_k": TOP_K,
            "min_score": MIN_SCORE,
            "index_path": str(INDEX_PATH),
            "metadata_path": str(METADATA_PATH),
        },
        "metrics": {
            "total_questions": total,
            "hit_rate": round(hit_rate, 4),
            "recall_at_3": round(recall_at_k, 4),
            "mrr": round(mrr, 4),
        },
        "questions": question_results,
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("=== DAY 09 BASELINE RETRIEVAL EVALUATION ===")
    print(f"Questions: {total}")
    print(f"Hit Rate: {hit_rate:.4f}")
    print(f"Recall@3: {recall_at_k:.4f}")
    print(f"MRR: {mrr:.4f}")
    print(f"Report: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
