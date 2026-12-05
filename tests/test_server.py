"""Automated tests for the MCP tools exposed in server.py."""

import asyncio

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from server import mcp


def _extract_text(result) -> str:
    """Pull the plain text string out of an MCP CallToolResult."""
    assert not result.is_error, f"Unexpected tool error: {result.content}"
    assert result.content, "Expected tool response content, got empty list."
    return result.content[0].text


def test_tools_are_discovered_with_descriptions() -> None:
    tools = asyncio.run(mcp.list_tools())
    tool_map = {tool.name: tool for tool in tools}

    expected_names = {
        "auto_format",
        "format_h2",
        "format_h3",
        "format_paragraph",
        "format_quote",
        "format_text",
    }
    assert expected_names.issubset(tool_map.keys())

    for name in expected_names:
        assert tool_map[name].description, f"Tool {name} is missing a description."


@pytest.mark.parametrize(
    ("tool_name", "arguments", "expected"),
    [
        ("format_h2", {"text": "My Heading"}, "## My Heading"),
        ("format_h3", {"text": "My Subheading"}, "### My Subheading"),
        ("format_paragraph", {"text": "This is my paragraph."}, "This is my paragraph."),
        ("format_quote", {"text": "This is my quotation."}, "> This is my quotation."),
        ("auto_format", {"text": 'Title\nBody sentence.\n"A quote."'}, '## Title\nBody sentence.\n> "A quote."'),
        ("format_text", {"text": 'Title\nBody sentence.'}, "## Title\nBody sentence."),
        ("format_text", {"text": "My Heading", "style": "auto"}, "## My Heading"),
        ("format_text", {"text": "My Heading", "style": "h2"}, "## My Heading"),
        ("format_text", {"text": "My Subheading", "style": "h3"}, "### My Subheading"),
        ("format_text", {"text": "Body text.", "style": "paragraph"}, "Body text."),
        ("format_text", {"text": "A wise quote.", "style": "quote"}, "> A wise quote."),
    ],
)
def test_mcp_tools_return_expected_markdown(
    tool_name: str,
    arguments: dict[str, str],
    expected: str,
) -> None:
    result = asyncio.run(mcp.call_tool(tool_name, arguments))
    assert _extract_text(result) == expected


@pytest.mark.parametrize(
    ("tool_name", "arguments"),
    [
        ("format_h2", {"text": "   "}),
        ("format_h3", {"text": ""}),
        ("format_paragraph", {"text": "\n\t"}),
        ("format_quote", {"text": "   "}),
        ("format_text", {"text": "", "style": "h2"}),
        ("format_text", {"text": "Hello", "style": "unknown"}),
    ],
)
def test_mcp_tools_reject_invalid_input(
    tool_name: str,
    arguments: dict[str, str],
) -> None:
    with pytest.raises(ToolError):
        asyncio.run(mcp.call_tool(tool_name, arguments))
