import json
from pathlib import Path

from app.search import SemanticSearcher


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = PROJECT_ROOT / "datasets" / "retrieval_test_cases.json"
BASELINE_CONFIG_PATH = PROJECT_ROOT / "configs" / "baseline_day9.json"
BASELINE_METADATA_PATH = (
    PROJECT_ROOT / "data" / "vector_index" / "metadata.json"
)
OUTPUT_PATH = PROJECT_ROOT / "evals" / "day9_experiment_results.json"


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def reciprocal_rank(results: list[dict], expected_source: str) -> float:
    for rank, result in enumerate(results, start=1):
        if result["document_id"] == expected_source:
            return 1.0 / rank

    return 0.0


def get_document_categories() -> dict[str, str]:
    metadata = load_json(BASELINE_METADATA_PATH)

    categories = {}

    for item in metadata:
        document_id = item["document_id"]

        if document_id not in categories:
            categories[document_id] = item.get("category")

    return categories


def evaluate_experiment(
    experiment_id: str,
    variable_changed: str,
    index_path: Path,
    metadata_path: Path,
    test_cases: list[dict],
    top_k: int,
    min_score: float,
    category_filters: dict[str, str] | None = None,
    query_rewrites: dict[str, str] | None = None,
) -> dict:

    searcher = SemanticSearcher(
        index_path=index_path,
        metadata_path=metadata_path,
    )

    question_results = []

    for case in test_cases:
        question_id = case["id"]
        question = case["question"]

        if query_rewrites and question_id in query_rewrites:
            question = query_rewrites[question_id]

        category_filter = None

        if category_filters:
            category_filter = category_filters.get(question_id)

        results = searcher.search(
            question=question,
            top_k=top_k,
            category=category_filter,
            min_score=min_score,
        )

        expected_source = case["expected_document_id"]

        retrieved_sources = [
            result["document_id"]
            for result in results
        ]

        rank = None

        for result_rank, result in enumerate(results, start=1):
            if result["document_id"] == expected_source:
                rank = result_rank
                break

        question_results.append(
            {
                "question_id": question_id,
                "question": question,
                "expected_source": expected_source,
                "category_filter": category_filter,
                "retrieved_sources": retrieved_sources,
                "expected_rank": rank,
                "hit": rank is not None,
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

    mrr = (
        sum(result["reciprocal_rank"] for result in question_results) / total
        if total
        else 0.0
    )

    return {
        "experiment_id": experiment_id,
        "variable_changed": variable_changed,
        "top_k": top_k,
        "min_score": min_score,
        "metrics": {
            "hit_rate": round(hit_rate, 4),
            "recall_at_k": round(hit_rate, 4),
            "mrr": round(mrr, 4),
        },
        "questions": question_results,
    }


def main() -> None:
    config = load_json(BASELINE_CONFIG_PATH)
    test_cases = load_json(DATASET_PATH)

    top_k = config["top_k"]
    min_score = config["min_score"]

    experiments = []

    baseline_index = PROJECT_ROOT / "data" / "vector_index" / "index.faiss"
    baseline_metadata = (
        PROJECT_ROOT / "data" / "vector_index" / "metadata.json"
    )

    # ---------------------------------------------------------
    # 1. BASELINE
    # Chunk size: 500
    # Chunk overlap: 50
    # ---------------------------------------------------------
    baseline = evaluate_experiment(
        experiment_id="baseline",
        variable_changed="none",
        index_path=baseline_index,
        metadata_path=baseline_metadata,
        test_cases=test_cases,
        top_k=top_k,
        min_score=min_score,
    )

    experiments.append(baseline)

    # ---------------------------------------------------------
    # 2. OVERLAP 100
    # Only chunk overlap changes: 50 -> 100
    # Chunk size remains 500
    # ---------------------------------------------------------
    overlap100 = evaluate_experiment(
        experiment_id="overlap100",
        variable_changed="chunk_overlap: 50 -> 100",
        index_path=(
            PROJECT_ROOT
            / "data"
            / "day9_exp_overlap100"
            / "vector_index"
            / "index.faiss"
        ),
        metadata_path=(
            PROJECT_ROOT
            / "data"
            / "day9_exp_overlap100"
            / "vector_index"
            / "metadata.json"
        ),
        test_cases=test_cases,
        top_k=top_k,
        min_score=min_score,
    )

    experiments.append(overlap100)

    # ---------------------------------------------------------
    # 3. CHUNK SIZE 300
    # Only chunk size changes: 500 -> 300
    # Chunk overlap remains 50
    # ---------------------------------------------------------
    chunk300 = evaluate_experiment(
        experiment_id="chunk300",
        variable_changed="chunk_size: 500 -> 300",
        index_path=(
            PROJECT_ROOT
            / "data"
            / "day9_exp_chunk300"
            / "vector_index"
            / "index.faiss"
        ),
        metadata_path=(
            PROJECT_ROOT
            / "data"
            / "day9_exp_chunk300"
            / "vector_index"
            / "metadata.json"
        ),
        test_cases=test_cases,
        top_k=top_k,
        min_score=min_score,
    )

    experiments.append(chunk300)

    # ---------------------------------------------------------
    # 4. TOP-K 5
    # Only top_k changes: 3 -> 5
    # ---------------------------------------------------------
    top_k_5 = evaluate_experiment(
        experiment_id="top_k_5",
        variable_changed="top_k: 3 -> 5",
        index_path=baseline_index,
        metadata_path=baseline_metadata,
        test_cases=test_cases,
        top_k=5,
        min_score=min_score,
    )

    experiments.append(top_k_5)

    # ---------------------------------------------------------
    # 5. METADATA FILTER
    # Only category filtering changes.
    # Categories are read from the actual metadata.json.
    # ---------------------------------------------------------
    document_categories = get_document_categories()

    category_filters = {}

    for case in test_cases:
        expected_source = case["expected_document_id"]
        category = document_categories.get(expected_source)

        if category:
            category_filters[case["id"]] = category

    metadata_filter = evaluate_experiment(
        experiment_id="metadata_filter",
        variable_changed="category_filter: expected document category",
        index_path=baseline_index,
        metadata_path=baseline_metadata,
        test_cases=test_cases,
        top_k=top_k,
        min_score=min_score,
        category_filters=category_filters,
    )

    experiments.append(metadata_filter)

    # ---------------------------------------------------------
    # 6. QUERY REWRITE
    # Only the query wording changes.
    # Retrieval configuration remains unchanged.
    # ---------------------------------------------------------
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

    query_rewrite = evaluate_experiment(
        experiment_id="query_rewrite",
        variable_changed="query: rewrite weak questions",
        index_path=baseline_index,
        metadata_path=baseline_metadata,
        test_cases=test_cases,
        top_k=top_k,
        min_score=min_score,
        query_rewrites=query_rewrites,
    )

    experiments.append(query_rewrite)

    # ---------------------------------------------------------
    # SAVE RESULTS
    # ---------------------------------------------------------
    results = {
        "experiment": "day9_controlled_experiments",
        "baseline_config": str(BASELINE_CONFIG_PATH),
        "rule": "Only one primary variable is changed per experiment.",
        "experiments": experiments,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    # ---------------------------------------------------------
    # PRINT SUMMARY
    # ---------------------------------------------------------
    print("=== DAY 09 CONTROLLED EXPERIMENTS ===")

    for experiment in experiments:
        metrics = experiment["metrics"]

        print()
        print(f"Experiment : {experiment['experiment_id']}")
        print(f"Changed    : {experiment['variable_changed']}")
        print(f"Hit Rate   : {metrics['hit_rate']:.4f}")
        print(f"Recall@K   : {metrics['recall_at_k']:.4f}")
        print(f"MRR        : {metrics['mrr']:.4f}")

    print()
    print(f"Report     : {OUTPUT_PATH}")


if __name__ == "__main__":
    main()