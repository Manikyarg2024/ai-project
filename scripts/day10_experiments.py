import json
import time
from pathlib import Path

from app.advanced_retrieve import retrieve_reranked
from app.query_rewrite import rewrite_query
from app.search import SemanticSearcher


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = PROJECT_ROOT / "datasets" / "retrieval_test_cases.json"
OUTPUT_PATH = PROJECT_ROOT / "evals" / "day10_experiment_results.json"

INDEX_PATH = PROJECT_ROOT / "data" / "vector_index" / "index.faiss"
METADATA_PATH = PROJECT_ROOT / "data" / "vector_index" / "metadata.json"

TOP_K = 3
CANDIDATE_K = 10
MIN_SCORE = 0.0


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def reciprocal_rank(results, expected_source):
    for rank, result in enumerate(results, start=1):
        if result["document_id"] == expected_source:
            return 1.0 / rank
    return 0.0


def evaluate_baseline(test_cases):
    searcher = SemanticSearcher(
        index_path=INDEX_PATH,
        metadata_path=METADATA_PATH,
    )

    return evaluate_results(
        experiment_id="baseline",
        description="Frozen Day 09 baseline vector retrieval",
        test_cases=test_cases,
        retrieve_function=lambda question: searcher.search(
            question=question,
            top_k=TOP_K,
            min_score=MIN_SCORE,
        ),
    )


def evaluate_query_rewrite(test_cases):
    searcher = SemanticSearcher(
        index_path=INDEX_PATH,
        metadata_path=METADATA_PATH,
    )

    def retrieve_function(question):
        rewritten = rewrite_query(question)

        results = searcher.search(
            question=rewritten,
            top_k=TOP_K,
            min_score=MIN_SCORE,
        )

        for result in results:
            result["original_query"] = question
            result["rewritten_query"] = rewritten

        return results

    return evaluate_results(
        experiment_id="query_rewrite",
        description="Retrieve using deterministic rewritten queries",
        test_cases=test_cases,
        retrieve_function=retrieve_function,
    )


def evaluate_reranking(test_cases):
    searcher = SemanticSearcher(
        index_path=INDEX_PATH,
        metadata_path=METADATA_PATH,
    )

    def retrieve_function(question):
        return retrieve_reranked(
            question=question,
            top_k=TOP_K,
            candidate_k=CANDIDATE_K,
            min_score=MIN_SCORE,
            searcher=searcher,
        )

    return evaluate_results(
        experiment_id="reranking",
        description="Vector retrieval followed by lexical + vector reranking",
        test_cases=test_cases,
        retrieve_function=retrieve_function,
    )


def evaluate_rewrite_reranking(test_cases):
    searcher = SemanticSearcher(
        index_path=INDEX_PATH,
        metadata_path=METADATA_PATH,
    )

    def retrieve_function(question):
        rewritten = rewrite_query(question)

        results = retrieve_reranked(
            question=rewritten,
            top_k=TOP_K,
            candidate_k=CANDIDATE_K,
            min_score=MIN_SCORE,
            searcher=searcher,
        )

        for result in results:
            result["original_query"] = question
            result["rewritten_query"] = rewritten

        return results

    return evaluate_results(
        experiment_id="query_rewrite_reranking",
        description="Query rewriting followed by candidate reranking",
        test_cases=test_cases,
        retrieve_function=retrieve_function,
    )


def evaluate_results(
    experiment_id,
    description,
    test_cases,
    retrieve_function,
):
    question_results = []

    total_latency_ms = 0.0

    for case in test_cases:
        question_id = case["id"]
        question = case["question"]
        expected_source = case["expected_document_id"]

        start = time.perf_counter()

        results = retrieve_function(question)

        elapsed_ms = (time.perf_counter() - start) * 1000
        total_latency_ms += elapsed_ms

        rank = None

        for result_rank, result in enumerate(results, start=1):
            if result["document_id"] == expected_source:
                rank = result_rank
                break

        retrieved_sources = [
            result["document_id"]
            for result in results
        ]

        expected_score = None
        competitor_score = None

        for result in results:
            if result["document_id"] == expected_source:
                expected_score = result.get(
                    "original_score",
                    result.get("score"),
                )
                break

        competitors = [
            result
            for result in results
            if result["document_id"] != expected_source
        ]

        if competitors:
            competitor_score = max(
                result.get(
                    "original_score",
                    result.get("score"),
                )
                for result in competitors
            )

        score_gap = None

        if expected_score is not None and competitor_score is not None:
            score_gap = expected_score - competitor_score

        question_results.append(
            {
                "question_id": question_id,
                "question": question,
                "expected_source": expected_source,
                "retrieved_sources": retrieved_sources,
                "expected_rank": rank,
                "hit": rank is not None,
                "reciprocal_rank": reciprocal_rank(
                    results,
                    expected_source,
                ),
                "expected_original_score": expected_score,
                "competitor_original_score": competitor_score,
                "score_gap": score_gap,
                "latency_ms": round(elapsed_ms, 3),
                "results": [
                    {
                        "document_id": result["document_id"],
                        "chunk_id": result["chunk_id"],
                        "original_score": result.get(
                            "original_score",
                            result.get("score"),
                        ),
                        "final_score": result.get(
                            "final_score",
                            result.get("score"),
                        ),
                        "lexical_score": result.get(
                            "lexical_score"
                        ),
                    }
                    for result in results
                ],
            }
        )

    total = len(question_results)

    hit_rate = (
        sum(item["hit"] for item in question_results) / total
        if total
        else 0.0
    )

    mrr = (
        sum(item["reciprocal_rank"] for item in question_results) / total
        if total
        else 0.0
    )

    valid_gaps = [
        item["score_gap"]
        for item in question_results
        if item["score_gap"] is not None
    ]

    average_gap = (
        sum(valid_gaps) / len(valid_gaps)
        if valid_gaps
        else 0.0
    )

    average_latency = (
        total_latency_ms / total
        if total
        else 0.0
    )

    return {
        "experiment_id": experiment_id,
        "description": description,
        "metrics": {
            "hit_rate": round(hit_rate, 4),
            "recall_at_k": round(hit_rate, 4),
            "mrr": round(mrr, 4),
            "average_score_gap": round(average_gap, 6),
            "average_latency_ms": round(average_latency, 3),
        },
        "questions": question_results,
    }


def main():
    test_cases = load_json(DATASET_PATH)

    experiments = [
        evaluate_baseline(test_cases),
        evaluate_query_rewrite(test_cases),
        evaluate_reranking(test_cases),
        evaluate_rewrite_reranking(test_cases),
    ]

    report = {
        "experiment": "day10_advanced_retrieval",
        "dataset": str(DATASET_PATH),
        "top_k": TOP_K,
        "candidate_k": CANDIDATE_K,
        "min_score": MIN_SCORE,
        "experiments": experiments,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    print("=== DAY 10 ADVANCED RETRIEVAL EXPERIMENTS ===")

    for experiment in experiments:
        metrics = experiment["metrics"]

        print()
        print(f"Experiment : {experiment['experiment_id']}")
        print(f"Description: {experiment['description']}")
        print(f"Hit Rate   : {metrics['hit_rate']:.4f}")
        print(f"Recall@K   : {metrics['recall_at_k']:.4f}")
        print(f"MRR        : {metrics['mrr']:.4f}")
        print(f"Score Gap  : {metrics['average_score_gap']:.6f}")
        print(f"Latency    : {metrics['average_latency_ms']:.3f} ms")

    print()
    print(f"Report     : {OUTPUT_PATH}")


if __name__ == "__main__":
    main()