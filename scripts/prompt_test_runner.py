import argparse
import json
import sys
from pathlib import Path

from app.model_client import ModelClient
from app.output_models import (
    ClassificationOutput,
    ExtractionOutput,
    SummarizationOutput,
)
from app.response_validator import validate_response


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = PROJECT_ROOT / "datasets" / "prompt_test_cases.json"
RESULTS_PATH = PROJECT_ROOT / "evals" / "day4_results.json"

PROMPT_FILES = {
    "classification": {
        "v1": PROJECT_ROOT / "prompts" / "classification_v1.txt",
    },
    "extraction": {
        "v1": PROJECT_ROOT / "prompts" / "extraction_v1.txt",
    },
    "summarization": {
        "v1": PROJECT_ROOT / "prompts" / "summarization_v1.txt",
        "v2": PROJECT_ROOT / "prompts" / "summarization_v2.txt",
    },
}

OUTPUT_MODELS = {
    "classification": ClassificationOutput,
    "extraction": ExtractionOutput,
    "summarization": SummarizationOutput,
}


def load_dataset() -> list[dict]:
    """Load the fixed Day 04 test dataset."""
    with DATASET_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_prompt(task: str, prompt_version: str) -> str:
    """Load the requested prompt version."""

    prompt_path = PROMPT_FILES[task][prompt_version]

    with prompt_path.open("r", encoding="utf-8") as file:
        return file.read()


def build_prompt(template: str, input_text: str) -> str:
    """Insert test input into the prompt template."""
    return template.replace("{input}", input_text)


def check_expected_values(data, expected: dict) -> bool:
    """Check important expected values from the test case."""

    if "label" in expected:
        return data.label == expected["label"]

    if "company_name" in expected:
        return (
            data.company_name == expected["company_name"]
            and data.review_date == expected["review_date"]
            and data.revenue_change == expected["revenue_change"]
            and data.planned_action == expected["planned_action"]
        )

    if "min_points" in expected:
        point_count = len(data.summary)

        if not (
            expected["min_points"]
            <= point_count
            <= expected["max_points"]
        ):
            return False

        return all(
            value in " ".join(data.summary)
            for value in expected["important_values"]
        )

    return True


def run_case(
    client: ModelClient,
    case: dict,
    prompt_version: str,
) -> dict:
    """Run one evaluation case."""

    task = case["task"]

    effective_prompt_version = (
        prompt_version if task == "summarization" else "v1"
    )

    result = {
        "case_id": case["case_id"],
        "task": task,
        "prompt_version": effective_prompt_version,
        "model": None,
        "latency_ms": None,
        "validation_result": False,
        "failure_category": None,
        "failure_reason": None,
        "accuracy_result": None,
    }

    try:
        template = load_prompt(task, effective_prompt_version)
        prompt = build_prompt(template, case["input"])

        response = client.generate(prompt)

        result["model"] = response.model
        result["latency_ms"] = response.latency_ms

    except Exception as exc:
        result["failure_category"] = "model_error"
        result["failure_reason"] = str(exc)
        return result

    validation = validate_response(
        response.text,
        OUTPUT_MODELS[task],
    )

    if not validation.success:
        result["failure_category"] = validation.failure_category
        result["failure_reason"] = validation.error
        return result

    result["validation_result"] = True

    accuracy_passed = check_expected_values(
        validation.data,
        case["expected"],
    )

    result["accuracy_result"] = accuracy_passed

    if not accuracy_passed:
        result["failure_category"] = "accuracy_error"
        result["failure_reason"] = (
            "Expected values did not match model output."
        )

    return result


def main() -> None:
    """Run all Day 04 evaluation cases."""

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--prompt-version",
        choices=["v1", "v2"],
        default="v1",
        help="Prompt version to evaluate.",
    )

    args = parser.parse_args()

    cases = load_dataset()

    client = ModelClient()

    results = []

    for case in cases:
        print(f"Running {case['case_id']}...")

        result = run_case(
            client,
            case,
            args.prompt_version,
        )

        results.append(result)

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    with RESULTS_PATH.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)

    print("\n=== DAY 04 TEST SUMMARY ===")
    print(f"Prompt version: {args.prompt_version}")
    print(f"Total cases: {len(results)}")

    passed = sum(
        1
        for result in results
        if result["validation_result"]
        and result["accuracy_result"]
    )

    print(f"Passed: {passed}")
    print(f"Failed: {len(results) - passed}")
    print(f"Results: {RESULTS_PATH}")

if __name__ == "__main__":
    main()