"""Text formatting helper functions for creating clean Markdown output.

This module keeps the formatting logic separate from the MCP server code,
which makes it easy to read, test, and reuse.
"""

from collections.abc import Callable
import re

_LIST_ITEM_RE = re.compile(r"^\d+[.)]\s+")
_SUBSECTION_RE = re.compile(r"^\d+\.\d+(?:\.\d+)*\b")
_QUOTE_PAIRS = {
    '"': '"',
    "'": "'",
    "\u201c": "\u201d",
    "\u2018": "\u2019",
}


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


def _is_quote_line(line: str) -> bool:
    """Return True if a line is wrapped in quotes or includes quote attribution."""
    if not line:
        return False

    close_q = _QUOTE_PAIRS.get(line[0])
    if close_q is None:
        return False

    if len(line) >= 2 and line.endswith(close_q):
        return True

    close_idx = line.find(close_q, 1)
    if close_idx != -1:
        trailing = line[close_idx + 1 :].strip()
        if trailing.startswith(("-", "\u2014", "\u2013")):
            return True

    return False


def _is_heading_candidate(line: str, next_line: str | None) -> bool:
    """Return True if a short, unpunctuated line looks like a section heading."""
    if not line or not any(ch.isalpha() for ch in line):
        return False

    if line.startswith(("#", ">", "`", "- ", "* ", "+ ", "\u2022 ")):
        return False

    if _LIST_ITEM_RE.match(line):
        return False

    if "://" in line:
        return False

    if len(line) > 70 or len(line.split()) > 8:
        return False

    if line.endswith((".", "!", "?", ",", ";")):
        return False

    if next_line and next_line[0].islower():
        return False

    return True


def auto_format(text: str) -> str:
    """Automatically select and apply the best Markdown style to each line.

    Chooses between ``h2``, ``h3``, ``quote``, and ``paragraph`` per line based
    on existing Markdown markers, quotation marks, line length, punctuation,
    and document structure.
    """
    cleaned = _validate_text(text)
    raw_lines = cleaned.splitlines()

    formatted_lines: list[str] = []
    seen_h2 = False
    prev_kind: str | None = None
    last_nonblank_kind: str | None = None

    for idx, raw_line in enumerate(raw_lines):
        stripped = raw_line.strip()
        if not stripped:
            if formatted_lines and prev_kind != "blank":
                formatted_lines.append("")
                prev_kind = "blank"
            continue

        next_stripped: str | None = None
        if idx + 1 < len(raw_lines):
            candidate = raw_lines[idx + 1].strip()
            next_stripped = candidate or None

        if stripped.startswith("### ") and stripped[4:].strip():
            formatted_lines.append(format_h3(stripped[4:]))
            prev_kind = last_nonblank_kind = "h3"
        elif stripped.startswith("## ") and stripped[3:].strip():
            formatted_lines.append(format_h2(stripped[3:]))
            seen_h2 = True
            prev_kind = last_nonblank_kind = "h2"
        elif stripped == ">":
            formatted_lines.append(">")
            prev_kind = last_nonblank_kind = "quote"
        elif stripped.startswith(">") and stripped[1:].strip():
            formatted_lines.append(format_quote(stripped[1:]))
            prev_kind = last_nonblank_kind = "quote"
        elif _is_quote_line(stripped):
            formatted_lines.append(format_quote(stripped))
            prev_kind = last_nonblank_kind = "quote"
        elif _is_heading_candidate(stripped, next_stripped):
            is_h3 = seen_h2 and (
                bool(_SUBSECTION_RE.match(stripped))
                or stripped.endswith(":")
                or last_nonblank_kind == "h2"
                or prev_kind in ("paragraph", "quote")
            )
            if is_h3:
                formatted_lines.append(format_h3(stripped))
                prev_kind = last_nonblank_kind = "h3"
            else:
                formatted_lines.append(format_h2(stripped))
                seen_h2 = True
                prev_kind = last_nonblank_kind = "h2"
        else:
            formatted_lines.append(format_paragraph(stripped))
            prev_kind = last_nonblank_kind = "paragraph"

    return "\n".join(formatted_lines)


FORMATTERS: dict[str, Callable[[str], str]] = {
    "auto": auto_format,
    "h2": format_h2,
    "h3": format_h3,
    "paragraph": format_paragraph,
    "quote": format_quote,
}


def format_text(text: str, style: str = "auto") -> str:
    """Format text into Markdown using a chosen style or automatic per-line detection.

    Supported styles: ``auto``, ``h2``, ``h3``, ``paragraph``, ``quote``.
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
