from app.response_validator import validate_citations  
import json
from pathlib import Path
from app.api.errors import ProviderError

from app.model_client import ModelClient
from app.output_models import AnswerResponse
from app.retrieve import format_context


PROMPT_PATH = Path("prompts/grounded_answer_v1.txt")


def load_grounded_prompt() -> str:
    """Load the grounded answer prompt template."""
    return PROMPT_PATH.read_text(encoding="utf-8")


def build_grounded_prompt(
    question: str,
    results: list[dict],
) -> str:
    """Build a prompt containing only retrieved evidence."""
    template = load_grounded_prompt()
    context = format_context(results)

    return (
        f"{template}\n\n"
        f"USER QUESTION:\n{question}\n\n"
        f"PROVIDED CONTEXT:\n{context}"
    )


def generate_grounded_answer(
    question: str,
    results: list[dict],
) -> AnswerResponse:
    """Generate and parse a grounded answer."""
    prompt = build_grounded_prompt(question, results)


    client = ModelClient()
    try:
        response = client.generate(prompt)
    except Exception as exc:
        raise ProviderError() from exc

    try:
        data = json.loads(response.text)
        answer_response = AnswerResponse.model_validate(data)
    except (json.JSONDecodeError, ValueError) as exc:
        raise ProviderError() from exc

    return validate_citations(
        response=answer_response,
        retrieved_results=results,
    )