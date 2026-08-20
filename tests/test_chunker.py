import pytest

from app.chunker import (
    chunk_text,
    split_into_sections,
    validate_chunk_parameters,
)


def test_splits_markdown_into_sections():
    text = """# Security

Security information.

## Access Control

Access should be limited.

## Access Review

Access should be reviewed.
"""

    sections = split_into_sections(text)

    assert len(sections) == 3
    assert sections[0].startswith("# Security")
    assert sections[1].startswith("## Access Control")
    assert sections[2].startswith("## Access Review")


def test_keeps_heading_with_content():
    text = """# Security

## Access Control

Access should be limited to authorized users.
"""

    chunks = chunk_text(
        text,
        chunk_size=200,
        overlap=20,
    )

    assert len(chunks) == 1
    assert "# Security" in chunks[0]
    assert "## Access Control" in chunks[0]
    assert "Access should be limited" in chunks[0]


def test_long_text_creates_multiple_chunks():
    text = "A" * 1200

    chunks = chunk_text(
        text,
        chunk_size=500,
        overlap=50,
    )

    assert len(chunks) > 1

    for chunk in chunks:
        assert chunk.strip()


def test_empty_text_creates_no_chunks():
    assert chunk_text(
        "",
        chunk_size=500,
        overlap=50,
    ) == []


def test_rejects_invalid_chunk_size():
    with pytest.raises(ValueError):
        chunk_text(
            "Some content",
            chunk_size=0,
            overlap=10,
        )


def test_rejects_negative_overlap():
    with pytest.raises(ValueError):
        chunk_text(
            "Some content",
            chunk_size=500,
            overlap=-1,
        )


def test_rejects_overlap_equal_to_chunk_size():
    with pytest.raises(ValueError):
        chunk_text(
            "Some content",
            chunk_size=500,
            overlap=500,
        )


def test_does_not_split_known_word():
    text = (
        "Reviewers should consider correctness, "
        "maintainability, security, performance, "
        "and compatibility with existing functionality."
    )

    chunks = chunk_text(
        text,
        chunk_size=40,
        overlap=5,
    )

    assert len(chunks) > 1
    assert all(chunk.strip() for chunk in chunks)

    # Reconstruct the original text from the chunks
    # by checking that every chunk contains complete words.
    original_words = text.split()

    for chunk in chunks:
        chunk_words = chunk.split()

        for word in chunk_words:
            assert word in original_words