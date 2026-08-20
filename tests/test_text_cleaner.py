from app.text_cleaner import clean_text


def test_normalizes_multiple_blank_lines():
    text = """
    # Title


    Some content.


    More content.
    """

    result = clean_text(text)

    assert result == (
        "# Title\n\n"
        "Some content.\n\n"
        "More content."
    )


def test_preserves_markdown_headings():
    text = """
    # Main Heading

    ## Sub Heading

    Some useful content.
    """

    result = clean_text(text)

    assert "# Main Heading" in result
    assert "## Sub Heading" in result
    assert "Some useful content." in result


def test_removes_empty_section():
    text = """
    # Security

    ## Empty Section

    ## Access Control

    Users must request access through the approved process.
    """

    result = clean_text(text)

    assert "## Empty Section" not in result
    assert "## Access Control" in result
    assert "Users must request access" in result