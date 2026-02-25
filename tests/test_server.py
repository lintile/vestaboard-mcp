"""Tests for the MCP server."""

import pytest

from src.server import app


@pytest.mark.asyncio
async def test_list_tools() -> None:
    """Test listing available tools."""
    tools = await app.list_tools()
    assert len(tools) > 0
    tool_names = {tool.name for tool in tools}
    assert "echo" in tool_names
    assert "add" in tool_names


@pytest.mark.asyncio
async def test_echo_tool() -> None:
    """Test the echo tool."""
    result = await app.call_tool("echo", {"text": "Hello, World!"})
    assert len(result) > 0
    assert "Hello, World!" in result[0].text


@pytest.mark.asyncio
async def test_add_tool() -> None:
    """Test the add tool."""
    result = await app.call_tool("add", {"a": 5, "b": 3})
    assert len(result) > 0
    assert "8" in result[0].text


@pytest.mark.asyncio
async def test_unknown_tool() -> None:
    """Test calling an unknown tool."""
    result = await app.call_tool("unknown", {})
    assert len(result) > 0
    assert "Unknown tool" in result[0].text
