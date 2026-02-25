# Contributing to MCP Server Template

## Development Setup

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install in development mode with dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

## Running Tests

```bash
pytest tests/ -v
```

## Code Quality

We use `black`, `ruff`, and `mypy` for code quality. Before submitting a PR, run:

```bash
# Format code
black src/ tests/

# Lint
ruff check src/ tests/

# Type check
mypy src/
```

## Project Structure

- `src/server.py` - Main server implementation
- `tests/` - Test files
- `pyproject.toml` - Project configuration and dependencies

## Adding Tools

1. Add the tool to the `list_tools()` function
2. Implement the tool logic in `call_tool()`
3. Add tests in `tests/test_server.py`

Example:

```python
@app.list_tools()
async def list_tools() -> list[models.Tool]:
    return [
        models.Tool(
            name="my_tool",
            description="What it does",
            inputSchema={
                "type": "object",
                "properties": {
                    "param": {
                        "type": "string",
                        "description": "Parameter description",
                    },
                },
                "required": ["param"],
            },
        ),
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[models.TextContent]:
    if name == "my_tool":
        param = arguments.get("param", "")
        # Your implementation here
        return [models.TextContent(type="text", text=f"Result: {param}")]
```

## Submitting Changes

1. Create a feature branch: `git checkout -b feature/my-feature`
2. Make your changes
3. Run tests and linters
4. Commit with clear messages
5. Push and submit a PR

## Resources

- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [Python SDK Docs](https://github.com/modelcontextprotocol/python-sdk)
