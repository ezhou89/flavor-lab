# Client configs — Flavor MCP

One server, every platform. All configs below launch the server straight
from the public repo with `uvx` (no clone needed; `uv` must be installed:
https://docs.astral.sh/uv/getting-started/installation/).

## Claude Desktop

Copy `claude-desktop.json` into your Claude Desktop config:

- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

Merge its `mcpServers` block into your existing config, then restart
Claude Desktop. The server appears as **flavor-mcp**.

## Claude Code

In your project (or `~/.claude.json` for global use), copy
`claude-code.json` to `.mcp.json`. Or add it from the CLI:

```bash
claude mcp add flavor-mcp -- uvx --from "flavor-mcp @ git+https://github.com/ezhou89/flavor-lab#subdirectory=mcp-server" flavor-mcp
```

## Cursor

Copy `cursor.json` to `.cursor/mcp.json` in your project (or
`~/.cursor/mcp.json` for global use), then restart Cursor. The server
appears under Cursor Settings → MCP.

## VS Code (Copilot / MCP)

Copy `vscode.json` to `.vscode/mcp.json` in your workspace. VS Code
picks it up automatically (MCP support in Copilot Chat). Requires VS Code
1.102+ with the MCP extension support enabled.

## Local development (from a checkout)

If you cloned flavor-lab and want to run the server from source instead
of from the git URL:

```bash
cd mcp-server
uv sync
uv run flavor-mcp
```

Point any client at that with:

```json
{ "command": "uv", "args": ["run", "--project", "/path/to/flavor-lab/mcp-server", "flavor-mcp"] }
```

## ChatGPT

ChatGPT does **not** support MCP natively — there is no ChatGPT plugin or
MCP connection to configure. See `../openapi/chatgpt-actions.yaml` and
`../hosted/README.md`: deploy the small HTTP wrapper (`hosted/app.py`)
somewhere public, put its URL in the spec's `servers` entry, and import
the spec as a GPT Action. That is the only supported ChatGPT path, and
it is HTTP-only (no stdio, no realtime MCP).
