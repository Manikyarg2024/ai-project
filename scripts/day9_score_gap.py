import json
from pathlib import Path

from app.search import SemanticSearcher


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = PROJECT_ROOT / "datasets" / "retrieval_test_cases.json"
OUTPUT_PATH = PROJECT_ROOT / "evals" / "day9_score_gap_results.json"

BASELINE_INDEX = PROJECT_ROOT / "data" / "vector_index" / "index.faiss"
BASELINE_METADATA = PROJECT_ROOT / "data" / "vector_index" / "metadata.json"

OVERLAP_INDEX = (
    PROJECT_ROOT
    / "data"
    / "day9_exp_overlap100"
    / "vector_index"
    / "index.faiss"
)

OVERLAP_METADATA = (
    PROJECT_ROOT
    / "data"
    / "day9_exp_overlap100"
    / "vector_index"
    / "metadata.json"
)

CHUNK300_INDEX = (
    PROJECT_ROOT
    / "data"
    / "day9_exp_chunk300"
    / "vector_index"
    / "index.faiss"
)

CHUNK300_METADATA = (
    PROJECT_ROOT
    / "data"
    / "day9_exp_chunk300"
    / "vector_index"
    / "metadata.json"
)


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_document_categories() -> dict[str, str]:
    metadata = load_json(BASELINE_METADATA)

    categories = {}

    for item in metadata:
        document_id = item["document_id"]

        if document_id not in categories:
            categories[document_id] = item.get("category")

    return categories


def calculate_score_gap(
    results: list[dict],
    expected_source: str,
) -> tuple[float | None, float | None, float | None]:
    expected_score = None
    competitor_score = None

    for result in results:
        if result["document_id"] == expected_source:
            expected_score = result["score"]
            break

    for result in results:
        if result["document_id"] != expected_source:
            competitor_score = result["score"]
            break

    if expected_score is None:
        return None, competitor_score, None

    if competitor_score is None:
        return expected_score, None, None

    return (
        expected_score,
        competitor_score,
        expected_score - competitor_score,
    )


def evaluate(
    experiment_id: str,
    index_path: Path,
    metadata_path: Path,
    test_cases: list[dict],
    top_k: int = 3,
    category_filters: dict[str, str] | None = None,
    query_rewrites: dict[str, str] | None = None,
):
    searcher = SemanticSearcher(
        index_path=index_path,
        metadata_path=metadata_path,
    )

    questions = []

    for case in test_cases:
        question_id = case["id"]
        question = case["question"]
        expected_source = case["expected_document_id"]

        if query_rewrites and question_id in query_rewrites:
            question = query_rewrites[question_id]

        category_filter = None

        if category_filters:
            category_filter = category_filters.get(question_id)

        results = searcher.search(
            question=question,
            top_k=top_k,
            category=category_filter,
            min_score=0.4,
        )

        expected_score, competitor_score, score_gap = calculate_score_gap(
            results,
            expected_source,
        )

        questions.append(
            {
                "question_id": question_id,
                "expected_source": expected_source,
                "expected_score": expected_score,
                "strongest_competitor_score": competitor_score,
                "score_gap": score_gap,
            }
        )

    gaps = [
        item["score_gap"]
        for item in questions
        if item["score_gap"] is not None
    ]

    average_gap = sum(gaps) / len(gaps) if gaps else 0.0

    return {
        "experiment_id": experiment_id,
        "average_score_gap": round(average_gap, 6),
        "questions": questions,
    }


def main():
    test_cases = load_json(DATASET_PATH)

    categories = get_document_categories()

    category_filters = {}

    for case in test_cases:
        category = categories.get(case["expected_document_id"])

        if category:
            category_filters[case["id"]] = category

    query_rewrites = {
        "q01": "What are the employee onboarding steps for new employees?",
        "q05": (
            "What receipts and supporting information are required "
            "when submitting business expenses?"
        ),
        "q06": (
            "What code review and approval steps must happen "
            "before code changes are merged?"
        ),
        "q07": (
            "What is the required security incident reporting process "
            "and where should security incidents be reported?"
        ),
        "q09": (
            "How should customer support requests be categorized "
            "and assigned to the appropriate support queue?"
        ),
    }

    experiments = []

    experiments.append(
        evaluate(
            "baseline",
            BASELINE_INDEX,
            BASELINE_METADATA,
            test_cases,
        )
    )

    experiments.append(
        evaluate(
            "overlap100",
            OVERLAP_INDEX,
            OVERLAP_METADATA,
            test_cases,
        )
    )

    experiments.append(
        evaluate(
            "chunk300",
            CHUNK300_INDEX,
            CHUNK300_METADATA,
            test_cases,
        )
    )

    experiments.append(
        evaluate(
            "top_k_5",
            BASELINE_INDEX,
            BASELINE_METADATA,
            test_cases,
            top_k=5,
        )
    )

    experiments.append(
        evaluate(
            "metadata_filter",
            BASELINE_INDEX,
            BASELINE_METADATA,
            test_cases,
            category_filters=category_filters,
        )
    )

    experiments.append(
        evaluate(
            "query_rewrite",
            BASELINE_INDEX,
            BASELINE_METADATA,
            test_cases,
            query_rewrites=query_rewrites,
        )
    )

    output = {
        "experiment": "day9_score_gap_analysis",
        "definition": (
            "score_gap = expected document score - strongest "
            "non-expected document score"
        ),
        "experiments": experiments,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(output, file, indent=4)

    print("=== DAY 09 SCORE GAP ANALYSIS ===")

    for experiment in experiments:
        print()
        print(f"Experiment : {experiment['experiment_id']}")
        print(
            f"Average Gap: "
            f"{experiment['average_score_gap']:.6f}"
        )

        for question in experiment["questions"]:
            print(
                f"{question['question_id']} | "
                f"expected={question['expected_score']} | "
                f"competitor={question['strongest_competitor_score']} | "
                f"gap={question['score_gap']}"
            )

    print()
    print(f"Report written : {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
