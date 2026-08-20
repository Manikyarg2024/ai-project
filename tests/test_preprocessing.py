from pathlib import Path

from app.preprocessing import load_documents, parse_document_file


DOCUMENTS_DIR = Path("samples/documents")


def test_loads_single_document():
    document = parse_document_file(
        DOCUMENTS_DIR / "doc_001.txt"
    )

    assert document.document_id == "doc_001"
    assert document.title == "Employee Onboarding"
    assert document.category == "HR"
    assert document.team == "People Operations"
    assert document.content


def test_loads_all_documents():
    documents = load_documents(str(DOCUMENTS_DIR))

    assert len(documents) == 30


def test_markdown_headings_are_preserved():
    document = parse_document_file(
        DOCUMENTS_DIR / "doc_021.md"
    )

    assert "# Security Access Control" in document.content
    assert "## Principle of Least Privilege" in document.content