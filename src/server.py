#!/usr/bin/env python3
"""
MCP Server template with example tools.

Replace these example tools with your own implementation.
"""

import logging
from typing import Any

import mcp.server.models as models
import mcp.types as types
from mcp.server import Server

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Server("mcp-server")


@app.list_tools()
async def list_tools() -> list[models.Tool]:
    """List available tools."""
    return [
        models.Tool(
            name="echo",
            description="Echo back the input text",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "Text to echo back",
                    },
                },
                "required": ["text"],
            },
        ),
        models.Tool(
            name="add",
            description="Add two numbers",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "First number",
                    },
                    "b": {
                        "type": "number",
                        "description": "Second number",
                    },
                },
                "required": ["a", "b"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[models.TextContent]:
    """Execute a tool."""
    if name == "echo":
        text = arguments.get("text", "")
        return [models.TextContent(type="text", text=f"Echo: {text}")]
    elif name == "add":
        a = arguments.get("a", 0)
        b = arguments.get("b", 0)
        result = a + b
        return [models.TextContent(type="text", text=f"{a} + {b} = {result}")]
    else:
        return [models.TextContent(type="text", text=f"Unknown tool: {name}")]


if __name__ == "__main__":
    import sys

    app.run(
        transport="stdio",
        debug="-v" in sys.argv,
    )
