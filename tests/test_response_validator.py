from app.output_models import ClassificationOutput
from app.response_validator import validate_response


def test_valid_classification_response():
    response = '{"label": "billing", "reason": "The user was charged twice."}'

    result = validate_response(response, ClassificationOutput)

    assert result.success is True
    assert result.data is not None
    assert result.data.label == "billing"
    assert result.failure_category is None


def test_invalid_json_response():
    response = "This is a billing problem."

    result = validate_response(response, ClassificationOutput)

    assert result.success is False
    assert result.failure_category == "parse_error"


def test_invalid_classification_label():
    response = '{"label": "random", "reason": "Test"}'

    result = validate_response(response, ClassificationOutput)

    assert result.success is False
    assert result.failure_category == "validation_error"