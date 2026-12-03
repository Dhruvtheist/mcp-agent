"""Text formatting helper functions for creating clean Markdown output.

This module keeps the formatting logic separate from the MCP server code,
which makes it easy to read, test, and reuse.
"""

from collections.abc import Callable


def _validate_text(text: str) -> str:
    """Validate that the input is a non-empty string and trim outer spaces.

    Args:
        text: The raw text provided by the caller.

    Returns:
        The cleaned string with leading and trailing whitespace removed.

    Raises:
        TypeError: If ``text`` is not a string (for example, ``None`` or a number).
        ValueError: If ``text`` is empty or contains only whitespace.
    """
    if not isinstance(text, str):
        raise TypeError(
            f"Expected text to be a string, but got {type(text).__name__}."
        )

    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Text cannot be empty or contain only spaces.")

    return cleaned


def format_h2(text: str) -> str:
    """Format text as a Markdown level-2 heading (``## Heading``)."""
    cleaned = _validate_text(text)
    single_line = " ".join(part.strip() for part in cleaned.splitlines() if part.strip())
    return f"## {single_line}"


def format_h3(text: str) -> str:
    """Format text as a Markdown level-3 heading (``### Subheading``)."""
    cleaned = _validate_text(text)
    single_line = " ".join(part.strip() for part in cleaned.splitlines() if part.strip())
    return f"### {single_line}"


def format_paragraph(text: str) -> str:
    """Format text as a clean Markdown paragraph."""
    cleaned = _validate_text(text)
    lines = [line.strip() for line in cleaned.splitlines()]
    return "\n".join(lines)


def format_quote(text: str) -> str:
    """Format text as a Markdown blockquote (``> Quotation``)."""
    cleaned = _validate_text(text)
    formatted_lines = [
        f"> {line.strip()}" if line.strip() else ">"
        for line in cleaned.splitlines()
    ]
    return "\n".join(formatted_lines)


FORMATTERS: dict[str, Callable[[str], str]] = {
    "h2": format_h2,
    "h3": format_h3,
    "paragraph": format_paragraph,
    "quote": format_quote,
}


def format_text(text: str, style: str) -> str:
    """Format text into Markdown using one of the supported style names.

    Supported styles: ``h2``, ``h3``, ``paragraph``, ``quote``.
    """
    if not isinstance(style, str):
        raise TypeError(
            f"Expected style to be a string, but got {type(style).__name__}."
        )

    normalized_style = style.strip().lower()
    if normalized_style not in FORMATTERS:
        supported = ", ".join(FORMATTERS.keys())
        raise ValueError(
            f"Invalid style '{style}'. Please choose one of: {supported}."
        )

    return FORMATTERS[normalized_style](text)
