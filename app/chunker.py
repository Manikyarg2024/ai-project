import re


def validate_chunk_parameters(
    chunk_size: int,
    overlap: int,
) -> None:
    """Validate chunk size and overlap settings."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if overlap < 0:
        raise ValueError("overlap must not be negative")

    if overlap >= chunk_size:
        raise ValueError(
            "overlap must be smaller than chunk_size"
        )


def split_into_sections(text: str) -> list[str]:
    """
    Split Markdown text into logical sections.

    Markdown headings remain attached to the content
    that follows them.
    """

    lines = text.splitlines()

    sections = []
    current_section = []

    for line in lines:

        if re.match(r"^#{1,6}\s+", line.strip()):

            if current_section:
                section = "\n".join(
                    current_section
                ).strip()

                if section:
                    sections.append(section)

            current_section = [line.strip()]

        else:
            current_section.append(line.rstrip())

    if current_section:
        section = "\n".join(
            current_section
        ).strip()

        if section:
            sections.append(section)

    return sections


def split_long_text(
    text: str,
    chunk_size: int,
    overlap: int,
) -> list[str]:
    """
    Split long text without breaking normal words.

    Normal text is split at word boundaries.

    If a single token is longer than chunk_size,
    a character-based fallback is used because there
    is no word boundary available.
    """

    text = text.strip()

    if not text:
        return []

    if len(text) <= chunk_size:
        return [text]

    # --------------------------------------------------
    # Special case:
    # No whitespace at all.
    #
    # Example:
    # "AAAAAAAAAAAA...."
    #
    # There is no possible word boundary, so use
    # character-based splitting.
    # --------------------------------------------------

    if not re.search(r"\s", text):

        chunks = []

        start = 0

        while start < len(text):

            end = min(
                start + chunk_size,
                len(text),
            )

            chunk = text[start:end].strip()

            if chunk:
                chunks.append(chunk)

            if end >= len(text):
                break

            start = max(
                start + 1,
                end - overlap,
            )

        return chunks

    # --------------------------------------------------
    # Normal word-aware splitting.
    # --------------------------------------------------

    words = text.split()

    chunks = []

    current_words = []
    current_length = 0

    for word in words:

        # A single word is longer than chunk_size.
        if len(word) > chunk_size:

            # Save the current chunk first.
            if current_words:

                chunks.append(
                    " ".join(current_words)
                )

                current_words = []
                current_length = 0

            # Hard split this unusually long word.
            start = 0

            while start < len(word):

                end = min(
                    start + chunk_size,
                    len(word),
                )

                chunks.append(
                    word[start:end]
                )

                if end >= len(word):
                    break

                start = end - overlap

            continue

        # Length if this word is added.
        if not current_words:

            new_length = len(word)

        else:

            new_length = (
                current_length
                + 1
                + len(word)
            )

        # Word fits in current chunk.
        if new_length <= chunk_size:

            current_words.append(word)
            current_length = new_length

            continue

        # Current chunk is full.
        completed_chunk = " ".join(
            current_words
        )

        chunks.append(completed_chunk)

        # --------------------------------------------------
        # Create word-safe overlap.
        #
        # Never take the last N raw characters because
        # that can produce fragments such as:
        #
        # "ce,"
        # "nd the"
        #
        # Instead, take complete words from the end.
        # --------------------------------------------------

        overlap_words = []
        overlap_length = 0

        for previous_word in reversed(
            current_words
        ):

            additional_length = (
                len(previous_word)
                if not overlap_words
                else len(previous_word) + 1
            )

            if (
                overlap_length
                + additional_length
                > overlap
            ):
                break

            overlap_words.insert(
                0,
                previous_word
            )

            overlap_length += additional_length

        current_words = (
            overlap_words + [word]
        )

        current_length = len(
            " ".join(current_words)
        )

        # If overlap + new word somehow exceeds
        # the chunk size, remove overlap words.
        while (
            current_length > chunk_size
            and len(current_words) > 1
        ):

            current_words.pop(0)

            current_length = len(
                " ".join(current_words)
            )

    # Add remaining words.
    if current_words:

        chunks.append(
            " ".join(current_words)
        )

    return [
        chunk.strip()
        for chunk in chunks
        if chunk.strip()
    ]


def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50,
) -> list[str]:
    """
    Split cleaned text into meaningful chunks.

    Markdown headings remain associated with their
    respective sections whenever possible.
    """

    validate_chunk_parameters(
        chunk_size=chunk_size,
        overlap=overlap,
    )

    if not text.strip():
        return []

    sections = split_into_sections(text)

    chunks = []
    current_chunk = ""

    for section in sections:

        # --------------------------------------------------
        # If the section itself is larger than chunk_size,
        # split it independently.
        # --------------------------------------------------

        if len(section) > chunk_size:

            if current_chunk.strip():

                chunks.append(
                    current_chunk.strip()
                )

                current_chunk = ""

            chunks.extend(
                split_long_text(
                    section,
                    chunk_size,
                    overlap,
                )
            )

            continue

        # First section.
        if not current_chunk:

            current_chunk = section
            continue

        candidate = (
            f"{current_chunk}\n\n{section}"
        )

        # Keep sections together when possible.
        if len(candidate) <= chunk_size:

            current_chunk = candidate

        else:

            chunks.append(
                current_chunk.strip()
            )

            # Start the next chunk with complete-word
            # overlap from the previous chunk.
            previous_words = (
                current_chunk.split()
            )

            overlap_words = []
            overlap_length = 0

            for word in reversed(
                previous_words
            ):

                additional_length = (
                    len(word)
                    if not overlap_words
                    else len(word) + 1
                )

                if (
                    overlap_length
                    + additional_length
                    > overlap
                ):
                    break

                overlap_words.insert(
                    0,
                    word
                )

                overlap_length += additional_length

            overlap_text = " ".join(
                overlap_words
            )

            if overlap_text:

                current_chunk = (
                    f"{overlap_text}\n\n{section}"
                )

            else:

                current_chunk = section

            # If overlap + section is too large,
            # split it safely.
            if len(current_chunk) > chunk_size:

                split_chunks = split_long_text(
                    current_chunk,
                    chunk_size,
                    overlap,
                )

                chunks.extend(
                    split_chunks[:-1]
                )

                current_chunk = (
                    split_chunks[-1]
                )

    if current_chunk.strip():

        chunks.append(
            current_chunk.strip()
        )

    # Final safety check.
    return [
        chunk
        for chunk in chunks
        if chunk.strip()
    ]