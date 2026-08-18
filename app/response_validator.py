import json
from typing import Any, Type

from pydantic import BaseModel, ValidationError


class ValidationResult:
    """Result of parsing and validating an LLM response."""

    def __init__(
        self,
        success: bool,
        data: BaseModel | None = None,
        failure_category: str | None = None,
        error: str | None = None,
    ) -> None:
        self.success = success
        self.data = data
        self.failure_category = failure_category
        self.error = error


def validate_response(
    response_text: str,
    output_model: Type[BaseModel],
) -> ValidationResult:
    """Parse JSON and validate it against the provided Pydantic model."""

    try:
        parsed_data: Any = json.loads(response_text)

    except json.JSONDecodeError as exc:
        return ValidationResult(
            success=False,
            failure_category="parse_error",
            error=str(exc),
        )

    try:
        validated_data = output_model.model_validate(parsed_data)

        return ValidationResult(
            success=True,
            data=validated_data,
        )

    except ValidationError as exc:
        return ValidationResult(
            success=False,
            failure_category="validation_error",
            error=str(exc),
        )