import json
from pathlib import Path

from app.search import SemanticSearcher


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = PROJECT_ROOT / "datasets" / "retrieval_test_cases.json"
REPORT_PATH = PROJECT_ROOT / "evals" / "day6_retrieval_results.json"

TOP_K = 3


def load_test_cases() -> list[dict]:
    """Load retrieval evaluation questions."""
    with DATASET_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def evaluate() -> None:
    """Run all retrieval test cases and save the results."""
    test_cases = load_test_cases()
    searcher = SemanticSearcher()

    evaluation_results = []

    for case in test_cases:
        results = searcher.search(
            question=case["question"],
            top_k=TOP_K,
        )

        expected_document_id = case["expected_document_id"]

        expected_rank = None

        for rank, result in enumerate(results, start=1):
            if result["document_id"] == expected_document_id:
                expected_rank = rank
                break

        passed = expected_rank is not None

        evaluation_results.append(
            {
                "id": case["id"],
                "question": case["question"],
                "expected_document_id": expected_document_id,
                "expected_rank": expected_rank,
                "passed": passed,
                "results": results,
            }
        )

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(
            evaluation_results,
            file,
            indent=2,
        )

    passed_count = sum(
        1 for result in evaluation_results if result["passed"]
    )

    total_count = len(evaluation_results)

    print("=== DAY 06 RETRIEVAL EVALUATION ===")
    print(f"Total questions : {total_count}")
    print(f"Passed          : {passed_count}")
    print(f"Failed          : {total_count - passed_count}")

    if total_count:
        pass_rate = passed_count / total_count * 100
        print(f"Pass rate       : {pass_rate:.1f}%")

    print()
    
    for result in evaluation_results:
        status = "PASS" if result["passed"] else "FAIL"

        print(
            f"{result['id']} {status} | "
            f"Expected: {result['expected_document_id']} | "
            f"Rank: {result['expected_rank']}"
        )

    print()
    print(f"Report written : {REPORT_PATH}")


if __name__ == "__main__":
    evaluate()
