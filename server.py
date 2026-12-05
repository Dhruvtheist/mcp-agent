"""Text Formatter MCP server using the official MCP Python SDK (v2.x).

This file exposes the Markdown formatting functions from ``formatter.py`` as
MCP tools over Streamable HTTP (at ``/mcp``) or stdio.
"""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable
from typing import Literal

from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from mcp_types import ToolAnnotations

import formatter

READ_ONLY_ANNOTATIONS = ToolAnnotations(
    read_only_hint=True,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=False,
)

mcp = MCPServer(
    name="Text Formatter MCP",
    instructions=(
        "Use these tools to format plain text into clean Markdown: "
        "H2 headings, H3 subheadings, paragraphs, and blockquotes."
    ),
)


def _run_formatter(fn: Callable[..., str], *args: str) -> str:
    """Run a formatting helper and convert input errors into friendly MCP tool errors."""
    try:
        return fn(*args)
    except (TypeError, ValueError) as exc:
        raise ToolError(str(exc)) from exc


@mcp.tool(
    name="format_h2",
    title="Format as H2 Heading",
    description=(
        "Format text as a Markdown H2 heading. "
        "Example: 'My Heading' becomes '## My Heading'."
    ),
    annotations=READ_ONLY_ANNOTATIONS,
)
def format_h2(text: str) -> str:
    """Format the provided text as a level-2 Markdown heading."""
    return _run_formatter(formatter.format_h2, text)


@mcp.tool(
    name="format_h3",
    title="Format as H3 Subheading",
    description=(
        "Format text as a Markdown H3 subheading. "
        "Example: 'My Subheading' becomes '### My Subheading'."
    ),
    annotations=READ_ONLY_ANNOTATIONS,
)
def format_h3(text: str) -> str:
    """Format the provided text as a level-3 Markdown heading."""
    return _run_formatter(formatter.format_h3, text)


@mcp.tool(
    name="format_paragraph",
    title="Format as Paragraph",
    description=(
        "Format text as a clean Markdown paragraph by removing extra outer spaces. "
        "Example: '  This is my paragraph.  ' becomes 'This is my paragraph.'."
    ),
    annotations=READ_ONLY_ANNOTATIONS,
)
def format_paragraph(text: str) -> str:
    """Format the provided text as a clean Markdown paragraph."""
    return _run_formatter(formatter.format_paragraph, text)


@mcp.tool(
    name="format_quote",
    title="Format as Blockquote",
    description=(
        "Format text as a Markdown blockquote. "
        "Example: 'This is my quotation.' becomes '> This is my quotation.'."
    ),
    annotations=READ_ONLY_ANNOTATIONS,
)
def format_quote(text: str) -> str:
    """Format the provided text as a Markdown blockquote."""
    return _run_formatter(formatter.format_quote, text)


@mcp.tool(
    name="auto_format",
    title="Auto-Format Text",
    description=(
        "Automatically detect and apply the best Markdown style (H2, H3, "
        "paragraph, or blockquote) to each line of text."
    ),
    annotations=READ_ONLY_ANNOTATIONS,
)
def auto_format(text: str) -> str:
    """Automatically choose and apply Markdown formatting per line."""
    return _run_formatter(formatter.auto_format, text)


@mcp.tool(
    name="format_text",
    title="Format Text by Style",
    description=(
        "Format text into Markdown. Optionally choose a style: "
        "'auto' (default, detects style per line), 'h2', 'h3', 'paragraph', or 'quote'."
    ),
    annotations=READ_ONLY_ANNOTATIONS,
)
def format_text(
    text: str,
    style: Literal["auto", "h2", "h3", "paragraph", "quote"] = "auto",
) -> str:
    """Format text into Markdown using a chosen style or automatic per-line detection."""
    return _run_formatter(formatter.format_text, text, style)


def _get_port(raw_port: str) -> int:
    """Parse and validate the TCP port number from environment configuration."""
    try:
        port = int(raw_port)
    except ValueError as exc:
        raise ValueError(f"MCP_PORT must be a whole number, got {raw_port!r}.") from exc

    if not (1 <= port <= 65535):
        raise ValueError(f"MCP_PORT must be between 1 and 65535, got {port}.")
    return port


def _get_transport_security() -> TransportSecuritySettings | None:
    """Build optional host/origin security settings from environment variables."""
    raw_hosts = os.getenv("MCP_ALLOWED_HOSTS", "").strip()
    if not raw_hosts:
        return None

    allowed_hosts = [item.strip() for item in raw_hosts.split(",") if item.strip()]
    raw_origins = os.getenv("MCP_ALLOWED_ORIGINS", "").strip()
    allowed_origins = [item.strip() for item in raw_origins.split(",") if item.strip()]
    return TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    )


def main() -> None:
    """Start the Text Formatter MCP server."""
    load_dotenv()

    parser = argparse.ArgumentParser(description="Run the Text Formatter MCP server.")
    parser.add_argument(
        "--transport",
        choices=["streamable-http", "stdio"],
        default=os.getenv("MCP_TRANSPORT", "streamable-http"),
        help="Transport protocol to run (default: streamable-http).",
    )
    args = parser.parse_args()

    if args.transport == "stdio":
        mcp.run(transport="stdio")
        return

    host = os.getenv("MCP_HOST", "127.0.0.1").strip() or "127.0.0.1"
    port = _get_port(os.getenv("MCP_PORT", "8000"))
    path = os.getenv("MCP_PATH", "/mcp").strip() or "/mcp"
    if not path.startswith("/"):
        path = f"/{path}"

    print(
        f"Starting Text Formatter MCP (Streamable HTTP) at http://{host}:{port}{path}",
        file=sys.stderr,
        flush=True,
    )
    mcp.run(
        transport="streamable-http",
        host=host,
        port=port,
        streamable_http_path=path,
        transport_security=_get_transport_security(),
    )


if __name__ == "__main__":
    main()
