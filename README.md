# MCP Servers

Minimal **Model Context Protocol** stack: a sandboxed tool server and a **Gemini-powered CLI client** that discovers tools over stdio and lets the model call them in a chat loop.

**Key points:** FastMCP tool registration; workspace jail for filesystem tools; subprocess stdio transport; function declarations handed to Gemini.

## Files

### `server.py`
FastMCP server exposing **utility** tools (clock, calculator, system info) and **filesystem** tools confined to `MCP_WORKSPACE`. Enforces path resolution inside the workspace, size limits on read/write, and documents how to swap in other MCP servers. Run indirectly via `python client.py server.py`.

### `client.py`
Launches the server as a subprocess, lists MCP tools, maps them to Gemini function declarations, and runs an interactive chat where the model may invoke tools to answer questions. Documents the end-to-end MCP flow for local experimentation.
