# MCP Server Template

A clean, forkable template for rapidly building [Model Context Protocol](https://modelcontextprotocol.io/) servers using the [official Python SDK](https://github.com/modelcontextprotocol/python-sdk).

## Quick Start

### Clone and Setup

```bash
# Clone this template
git clone https://github.com/lintility/mcp-template.git my-mcp-server
cd my-mcp-server

# Update repository info in pyproject.toml
# Then install dependencies
pip install -e .
```

### Run the Server

```bash
python -m src.server
```

### Use with Claude

Add to your Claude configuration (`~/.config/claude/mcp.json`):

```json
{
  "mcpServers": {
    "my-server": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/path/to/my-mcp-server"
    }
  }
}
```

## Project Structure

```
mcp-template/
├── src/
│   └── server.py           # Main server implementation
├── tests/
│   └── test_server.py      # Example tests
├── pyproject.toml          # Project configuration and dependencies
├── README.md               # This file
└── .gitignore              # Git ignore rules
```

## Development

### Running Tests

```bash
pytest tests/
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint
ruff check src/ tests/

# Type checking
mypy src/
```

## Customization

1. Rename `src/` to match your server name if desired
2. Update `pyproject.toml` with your project details
3. Implement your tools in `src/server.py`
4. Add tests in `tests/`

## Resources

- [MCP Documentation](https://modelcontextprotocol.io/)
- [Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Example Servers](https://github.com/modelcontextprotocol/servers)
