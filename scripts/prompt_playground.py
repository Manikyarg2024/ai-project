import argparse
from pathlib import Path

from app.model_client import ModelClient


PROMPT_FILES = {
    "summarize_v1": "prompts/summarization_v1.txt",
    "summarize_v2": "prompts/summarization_v2.txt",
    "extract": "prompts/extraction_v1.txt",
    "classify": "prompts/classification_v1.txt",
}


def load_prompt(task: str) -> str:
    prompt_path = PROMPT_FILES[task]

    return Path(prompt_path).read_text(encoding="utf-8")


def load_input(input_path: str) -> str:
    return Path(input_path).read_text(encoding="utf-8")


def build_prompt(template: str, input_text: str) -> str:
    return template.replace("{input}", input_text)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run AI prompt playground tasks."
    )

    parser.add_argument(
        "task",
        choices=PROMPT_FILES.keys(),
        help="Prompt task to execute.",
    )

    parser.add_argument(
        "input_file",
        help="Path to the input sample file.",
    )

    args = parser.parse_args()

    template = load_prompt(args.task)
    input_text = load_input(args.input_file)

    prompt = build_prompt(template, input_text)

    client = ModelClient()
    response = client.generate(prompt)

    print("\n=== PROMPT PLAYGROUND RESULT ===")
    print(f"Task: {args.task}")
    print(f"Model: {response.model}")
    print(f"Latency: {response.latency_ms:.2f} ms")
    print("\nOutput:")
    print(response.text)


if __name__ == "__main__":
    main()