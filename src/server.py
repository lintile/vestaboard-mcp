#!/usr/bin/env python3
"""Vestaboard MCP Server with cloud and local API support."""

import json
import logging
from typing import Any, cast

from dotenv import load_dotenv
import mcp.types as types
from mcp.server import Server

from src.vestaboard import CloudClient, VestaboardError, VestaboardManager

# Load environment variables from .env
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Initialize manager
vb_manager = VestaboardManager()


app = Server("vestaboard-mcp")


@app.list_tools()
async def list_tools() -> list[types.Tool]:
    """List available Vestaboard tools."""
    tools = []

    # Cloud API tools (only if available)
    if vb_manager.cloud:
        assert vb_manager.cloud is not None
        tools.extend(
            [
                types.Tool(
                    name="cloud_read_message",
                    description="Read the currently displayed message from the Vestaboard "
                    "using the cloud API",
                    inputSchema={"type": "object", "properties": {}, "required": []},
                ),
                types.Tool(
                    name="cloud_send_message",
                    description="Send a message to the Vestaboard using the cloud API",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "Text message to display "
                                "(will be auto-formatted)",
                            },
                            "characters": {
                                "type": "array",
                                "description": (
                                    "Character code array (array of 6 arrays with "
                                    "codes). Overrides text if both provided."
                                ),
                            },
                            "override": {
                                "type": "boolean",
                                "description": "Send message even during quiet hours "
                                "(default: false)",
                            },
                        },
                        "required": [],
                    },
                ),
                types.Tool(
                    name="cloud_format_message",
                    description="Convert text to Vestaboard character code format",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "Text to convert to character codes",
                            },
                        },
                        "required": ["text"],
                    },
                ),
                types.Tool(
                    name="cloud_get_transition",
                    description="Get current transition settings " "(Flagship/Note devices only)",
                    inputSchema={"type": "object", "properties": {}, "required": []},
                ),
                types.Tool(
                    name="cloud_set_transition",
                    description="Set transition effects (Flagship/Note devices only)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "transition": {
                                "type": "string",
                                "enum": ["classic", "wave", "drift", "curtain"],
                                "description": "Transition type",
                            },
                            "speed": {
                                "type": "string",
                                "enum": ["gentle", "fast"],
                                "description": "Animation speed (default: gentle)",
                            },
                        },
                        "required": ["transition"],
                    },
                ),
            ]
        )

    # Local API tools
    tools.extend(
        [
            types.Tool(
                name="local_enable_api",
                description="Enable the Local API using an enablement token "
                "(must have received token via email)",
                inputSchema={"type": "object", "properties": {}, "required": []},
            ),
            types.Tool(
                name="local_send_message",
                description="Send a message to the local Vestaboard with optional animation",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "characters": {
                            "type": "array",
                            "description": "Character code array (array of 6 arrays with codes)",
                        },
                        "strategy": {
                            "type": "string",
                            "enum": [
                                "column",
                                "reverse-column",
                                "edges-to-center",
                                "row",
                                "diagonal",
                                "random",
                            ],
                            "description": "Animation strategy (optional)",
                        },
                        "step_interval_ms": {
                            "type": "integer",
                            "description": "Delay between animation steps in milliseconds "
                            "(optional)",
                        },
                        "step_size": {
                            "type": "integer",
                            "description": "Number of updates per animation step (optional)",
                        },
                    },
                    "required": ["characters"],
                },
            ),
            types.Tool(
                name="local_read_message",
                description="Read the currently displayed message on the local Vestaboard",
                inputSchema={"type": "object", "properties": {}, "required": []},
            ),
        ]
    )

    return tools


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[types.TextContent]:
    """Execute a Vestaboard tool."""
    try:
        # Cloud API tools
        if name == "cloud_read_message":
            if not vb_manager.has_cloud():
                return [
                    types.TextContent(
                        type="text",
                        text="Error: Cloud API not configured. Set VESTABOARD_CLOUD_TOKEN.",
                    )
                ]
            result = await cast(CloudClient, vb_manager.cloud).read_message()
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

        elif name == "cloud_send_message":
            if not vb_manager.has_cloud():
                return [
                    types.TextContent(
                        type="text",
                        text="Error: Cloud API not configured. Set VESTABOARD_CLOUD_TOKEN.",
                    )
                ]
            text = arguments.get("text")
            characters = arguments.get("characters")
            override = arguments.get("override", False)

            result = await cast(CloudClient, vb_manager.cloud).send_message(
                text=text, characters=characters, override=override
            )
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

        elif name == "cloud_format_message":
            if not vb_manager.has_cloud():
                return [
                    types.TextContent(
                        type="text",
                        text="Error: Cloud API not configured. Set VESTABOARD_CLOUD_TOKEN.",
                    )
                ]
            text = arguments.get("text", "")
            result = await cast(CloudClient, vb_manager.cloud).format_message(text)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

        elif name == "cloud_get_transition":
            if not vb_manager.has_cloud():
                return [
                    types.TextContent(
                        type="text",
                        text="Error: Cloud API not configured. Set VESTABOARD_CLOUD_TOKEN.",
                    )
                ]
            result = await cast(CloudClient, vb_manager.cloud).get_transition()
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

        elif name == "cloud_set_transition":
            if not vb_manager.has_cloud():
                return [
                    types.TextContent(
                        type="text",
                        text="Error: Cloud API not configured. Set VESTABOARD_CLOUD_TOKEN.",
                    )
                ]
            transition = arguments.get("transition", "")
            speed = arguments.get("speed", "gentle")

            result = await cast(CloudClient, vb_manager.cloud).set_transition(transition, speed)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

        # Local API tools
        elif name == "local_enable_api":
            result = await vb_manager.local.enable_api()
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

        elif name == "local_send_message":
            characters = arguments.get("characters")
            if not characters:
                return [
                    types.TextContent(
                        type="text",
                        text="Error: characters array is required",
                    )
                ]

            strategy = arguments.get("strategy")
            step_interval_ms = arguments.get("step_interval_ms")
            step_size = arguments.get("step_size")

            result = await vb_manager.local.send_message(
                characters=characters,
                strategy=strategy,
                step_interval_ms=step_interval_ms,
                step_size=step_size,
            )
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

        elif name == "local_read_message":
            result = await vb_manager.local.read_message()
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

        else:
            return [types.TextContent(type="text", text=f"Unknown tool: {name}")]

    except VestaboardError as e:
        return [
            types.TextContent(
                type="text",
                text=f"Vestaboard API Error: {str(e)}",
            )
        ]
    except Exception as e:
        logger.exception(f"Error calling tool {name}: {type(e).__name__}: {str(e)}")
        error_msg = f"Error: {type(e).__name__}: {str(e)}"
        return [
            types.TextContent(
                type="text",
                text=error_msg,
            )
        ]


if __name__ == "__main__":
    import anyio
    from mcp.server.stdio import stdio_server

    async def main() -> None:
        async with stdio_server() as (read_stream, write_stream):
            await app.run(
                read_stream,
                write_stream,
                app.create_initialization_options(),
            )

    anyio.run(main)
