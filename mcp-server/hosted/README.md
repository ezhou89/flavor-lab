# Hosted HTTP wrapper

ChatGPT does not support MCP. This directory is the honest bridge: a
stdlib-only HTTP server (`app.py`, zero dependencies) that exposes the
same tools as JSON endpoints, so the OpenAPI spec in `../openapi/` can
be imported as a GPT Action.

## Deploy

```bash
python3 hosted/app.py   # $PORT or 8000; FLAVOR_MCP_DATA_DIR to override data
```

Railway / Fly.io / any VPS: run that command, note the public URL.

## Wire up ChatGPT

1. Deploy the wrapper and copy its public URL.
2. In `../openapi/chatgpt-actions.yaml`, replace
   `https://YOUR-HOSTED-ENDPOINT` in `servers:` with that URL.
3. In ChatGPT, create a GPT → Configure → Actions → Import from URL (or
   paste the spec). No auth is required for the wrapper as shipped; add
   your own auth (e.g. a reverse proxy with a key) before exposing it
   publicly if you care about abuse.

## What works / what doesn't

- Works: every tool, over HTTP, as a GPT Action.
- Doesn't work: native MCP in ChatGPT (it doesn't exist), stdio transport,
  realtime MCP features, or anything that requires the MCP protocol
  itself. The spec is an HTTP API, not MCP.
