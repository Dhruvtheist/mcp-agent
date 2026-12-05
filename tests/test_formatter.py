"""Automated tests for the Markdown formatting functions in formatter.py."""

import pytest

from formatter import (
    auto_format,
    format_h2,
    format_h3,
    format_paragraph,
    format_quote,
    format_text,
)


class TestNormalText:
    """Verify standard expected Markdown output for normal inputs."""

    def test_format_h2(self) -> None:
        assert format_h2("My Heading") == "## My Heading"

    def test_format_h3(self) -> None:
        assert format_h3("My Subheading") == "### My Subheading"

    def test_format_paragraph(self) -> None:
        assert format_paragraph("This is my paragraph.") == "This is my paragraph."

    def test_format_quote(self) -> None:
        assert format_quote("This is my quotation.") == "> This is my quotation."

    @pytest.mark.parametrize(
        ("style", "text", "expected"),
        [
            ("h2", "My Heading", "## My Heading"),
            ("H2", "My Heading", "## My Heading"),
            (" h3 ", "My Subheading", "### My Subheading"),
            ("paragraph", "This is my paragraph.", "This is my paragraph."),
            ("QUOTE", "This is my quotation.", "> This is my quotation."),
        ],
    )
    def test_format_text_combined(self, style: str, text: str, expected: str) -> None:
        assert format_text(text, style) == expected


class TestWhitespaceAndMultiline:
    """Verify leading/trailing spaces and multi-line strings are handled cleanly."""

    @pytest.mark.parametrize(
        ("func", "raw", "expected"),
        [
            (format_h2, "   My Heading   ", "## My Heading"),
            (format_h3, "\tMy Subheading\n", "### My Subheading"),
            (format_paragraph, "  This is my paragraph.  ", "This is my paragraph."),
            (format_quote, "  This is my quotation.  ", "> This is my quotation."),
        ],
    )
    def test_trims_leading_and_trailing_spaces(self, func, raw: str, expected: str) -> None:
        assert func(raw) == expected

    def test_headings_flatten_multiline_text(self) -> None:
        assert format_h2("First Line\nSecond Line") == "## First Line Second Line"
        assert format_h3("Part A\r\nPart B") == "### Part A Part B"

    def test_paragraph_keeps_lines_trimmed(self) -> None:
        assert format_paragraph("  Line one.  \n  Line two.  ") == "Line one.\nLine two."

    def test_quote_prefixes_every_line(self) -> None:
        result = format_quote("First line.\n\nSecond line.")
        assert result == "> First line.\n>\n> Second line."


class TestSpecialMarkdownCharacters:
    """Verify special Markdown characters and punctuation do not break formatting."""

    def test_special_characters_preserved(self) -> None:
        sample = "**bold** & *italic* `code` [link](https://example.com) #1 > test"
        assert format_h2(sample) == f"## {sample}"
        assert format_h3(sample) == f"### {sample}"
        assert format_paragraph(sample) == sample
        assert format_quote(sample) == f"> {sample}"


class TestEmptyAndInvalidInput:
    """Verify empty text and non-string inputs raise helpful errors."""

    @pytest.mark.parametrize("func", [format_h2, format_h3, format_paragraph, format_quote])
    @pytest.mark.parametrize("bad_text", ["", "   ", "\t\n\r "])
    def test_empty_or_whitespace_raises_value_error(self, func, bad_text: str) -> None:
        with pytest.raises(ValueError, match="empty"):
            func(bad_text)

    @pytest.mark.parametrize("func", [format_h2, format_h3, format_paragraph, format_quote])
    @pytest.mark.parametrize("bad_input", [None, 123, 45.6, ["hello"], {"text": "hi"}])
    def test_non_string_raises_type_error(self, func, bad_input) -> None:
        with pytest.raises(TypeError, match="string"):
            func(bad_input)

    def test_format_text_invalid_style(self) -> None:
        with pytest.raises(ValueError, match="Invalid style"):
            format_text("Hello", "h1")

        with pytest.raises(ValueError, match="Invalid style"):
            format_text("Hello", "")

    def test_format_text_non_string_style(self) -> None:
        with pytest.raises(TypeError, match="style"):
            format_text("Hello", None)  # type: ignore[arg-type]


class TestAutoFormat:
    """Verify automatic per-line Markdown style selection."""

    def test_auto_format_mixed_document(self) -> None:
        raw = (
            "Project Overview\n"
            "This tool formats plain text into clean Markdown.\n"
            "\n"
            "Key Features:\n"
            "- Fast formatting\n"
            "- Clean output\n"
            "\n"
            '"Simplicity is the ultimate sophistication."'
        )
        expected = (
            "## Project Overview\n"
            "This tool formats plain text into clean Markdown.\n"
            "\n"
            "### Key Features:\n"
            "- Fast formatting\n"
            "- Clean output\n"
            "\n"
            '> "Simplicity is the ultimate sophistication."'
        )
        assert auto_format(raw) == expected
        assert format_text(raw) == expected
        assert format_text(raw, "AUTO") == expected

    def test_auto_format_h2_then_h3_then_new_h2_section(self) -> None:
        raw = (
            "Introduction\n"
            "Background\n"
            "Here is some context.\n"
            "\n"
            "Conclusion\n"
            "Thanks for reading."
        )
        expected = (
            "## Introduction\n"
            "### Background\n"
            "Here is some context.\n"
            "\n"
            "## Conclusion\n"
            "Thanks for reading."
        )
        assert auto_format(raw) == expected

    def test_auto_format_preserves_existing_markdown_and_numbered_lists(self) -> None:
        raw = (
            "## Existing H2\n"
            "### Existing H3\n"
            "> Existing quote\n"
            "1. First step\n"
            "2. Second step"
        )
        assert auto_format(raw) == raw

    def test_auto_format_quoted_attribution_and_wrapped_sentence(self) -> None:
        raw = (
            '"Watch water." - Bruce Lee\n'
            "This short line wraps onto\n"
            "the next line with a period."
        )
        expected = (
            '> "Watch water." - Bruce Lee\n'
            "This short line wraps onto\n"
            "the next line with a period."
        )
        assert auto_format(raw) == expected

    def test_auto_format_invalid_input(self) -> None:
        with pytest.raises(ValueError, match="empty"):
            auto_format("   \n  ")
        with pytest.raises(TypeError, match="string"):
            auto_format(123)  # type: ignore[arg-type]
