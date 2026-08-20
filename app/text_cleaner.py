import re


def normalize_whitespace(text: str) -> str:
    """
    Normalize whitespace while preserving meaningful paragraph
    and Markdown heading boundaries.
    """

    # Normalize Windows and old-style line endings.
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove trailing spaces from every line.
    lines = [line.rstrip() for line in text.split("\n")]

    cleaned_lines = []
    previous_blank = False

    for line in lines:
        stripped = line.strip()

        # Preserve a single blank line.
        if not stripped:
            if not previous_blank:
                cleaned_lines.append("")
            previous_blank = True
            continue

        cleaned_lines.append(stripped)
        previous_blank = False

    return "\n".join(cleaned_lines).strip()


def remove_empty_sections(text: str) -> str:
    """
    Remove Markdown headings that have no content or subsections.

    A heading is considered empty only when the next meaningful line
    is another heading at the same or higher level.
    """

    lines = text.splitlines()
    cleaned_lines = []

    index = 0

    while index < len(lines):
        current = lines[index]
        current_stripped = current.strip()

        heading_match = re.match(
            r"^(#{1,6})\s+",
            current_stripped,
        )

        if not heading_match:
            cleaned_lines.append(current)
            index += 1
            continue

        current_level = len(heading_match.group(1))

        next_index = index + 1

        # Skip blank lines after the heading.
        while (
            next_index < len(lines)
            and not lines[next_index].strip()
        ):
            next_index += 1

        if next_index < len(lines):
            next_heading_match = re.match(
                r"^(#{1,6})\s+",
                lines[next_index].strip(),
            )

            if next_heading_match:
                next_level = len(next_heading_match.group(1))

                # Remove the current heading only when the next
                # heading is at the same or higher level.
                #
                # Example:
                #
                # ## Empty Section
                # ## Next Section
                #
                # or
                #
                # ## Empty Section
                # # Main Section
                #
                if next_level <= current_level:
                    index += 1
                    continue

        cleaned_lines.append(current)
        index += 1

    return normalize_whitespace("\n".join(cleaned_lines))


def clean_text(text: str) -> str:
    """
    Apply all text-cleaning operations.
    """

    text = normalize_whitespace(text)
    text = remove_empty_sections(text)

    return text