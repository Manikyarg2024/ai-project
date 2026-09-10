from unittest.mock import patch

from fastapi.testclient import TestClient

from app.api.errors import ProviderError
from app.api.main import app
from app.output_models import AnswerResponse


client = TestClient(app)


def test_successful_ingestion():
    response = client.post(
        "/ingest",
        json={"folder_path": "samples/documents"},
    )

    assert response.status_code == 200

    body = response.json()

    assert body["documents_found"] == 30
    assert body["documents_processed"] == 30
    assert body["documents_failed"] == 0
    assert body["processing_status"] == "completed"


def test_successful_ask():
    response = client.post(
        "/ask",
        headers={"X-Request-ID": "test-api-ask-001"},
        json={"question": "How do new employees get started?"},
    )

    assert response.status_code == 200

    body = response.json()

    assert body["request_id"] == "test-api-ask-001"
    assert body["status"] == "answered"
    assert body["answer"]
    assert len(body["sources"]) > 0


def test_invalid_ask_input():
    response = client.post(
        "/ask",
        headers={"X-Request-ID": "test-api-validation-001"},
        json={},
    )

    assert response.status_code == 422

    body = response.json()

    assert body["request_id"] == "test-api-validation-001"
    assert body["error_code"] == "VALIDATION_ERROR"
    assert body["message"] == "The request contains invalid input."


def test_unknown_document():
    response = client.get(
        "/documents/does-not-exist",
        headers={"X-Request-ID": "test-api-document-001"},
    )

    assert response.status_code == 404

    body = response.json()

    assert body["request_id"] == "test-api-document-001"
    assert body["error_code"] == "DOCUMENT_NOT_FOUND"
    assert body["message"] == "The requested document was not found."


def test_missing_evidence():
    with patch(
        "app.api.routes.answer_question",
        return_value=AnswerResponse(
            status="insufficient_evidence",
            answer=(
                "There is insufficient evidence in the provided "
                "documents to answer this question."
            ),
            sources=[],
        ),
    ):
        response = client.post(
            "/ask",
            headers={"X-Request-ID": "test-api-evidence-001"},
            json={"question": "What is a completely unknown topic?"},
        )

    assert response.status_code == 200

    body = response.json()

    assert body["request_id"] == "test-api-evidence-001"
    assert body["status"] == "insufficient_evidence"
    assert body["sources"] == []


def test_provider_failure():
    with patch(
        "app.api.routes.answer_question",
        side_effect=ProviderError(),
    ):
        response = client.post(
            "/ask",
            headers={"X-Request-ID": "test-api-provider-001"},
            json={"question": "How do new employees get started?"},
        )

    assert response.status_code == 503

    body = response.json()

    assert body["request_id"] == "test-api-provider-001"
    assert body["error_code"] == "PROVIDER_FAILURE"
    assert body["message"] == (
        "The model provider is temporarily unavailable."
    )
