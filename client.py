"""
A command-line MCP (Model Context Protocol) client powered by Google Gemini.
This client launches an MCP server as a subprocess over stdio, discovers the tools that server exposes, hands those to Gemini as function declarations, and then runs as interactive chat loop where Gemini can call the tools to answer questions.
Usage:
python client.py <path_to_server_script>
"""

import os
import sys
import json
import asyncio
from typing import Any, Optional
from contextlib import AsyncExitStack
from google import genai
from google.genai import types
from google.genai.types import Tool, FunctionDeclaration

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from rich.console import Console
from rich.markup import escape
from dotenv import load_dotenv

load_dotenv()

console = Console()

DEFAULT_MODEL = "gemini-4-hydrogen"

MAX_TOOL_ROUNDS = 5


# Keys the Gemini `Schema` type accepts. Anything else in an MCP tool's JSON
# schema (notably "$schema", "additionalProperties", "const", "examples") makes
# the SDK raise a pydantic ValidationError, so it has to be stripped out.
ALLOWED_SCHEMA_KEYS = {
    "type", "format", "description", "nullable", "enum", "items", "anyOf",
    "properties", "required", "minimum", "maximum", "minItems", "maxItems",
    "minLength", "maxLength", "minProperties", "maxProperties", "pattern",
    "default", "propertyOrdering",
}


class MCPClient:
    def __init__(self) -> None:
        """Initialize the MCP client and configure the Gemini API."""
        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()
        self.tools: list[Tool] = []
        # Full conversation transcript, so the model remembers earlier turns.
        self.history: list[types.Content] = []

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY not found. Copy .env.example to .env and add your key."
            )

        self.model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
        self.genai_client = genai.Client(api_key=api_key)

    # ------------------------------------------------------------------ setup

    async def connect_to_server(self, server_script_path: str) -> None:
        """Launch the MCP server over stdio and discover its tools."""
        if not os.path.isfile(server_script_path):
            raise FileNotFoundError(f"Server script not found: {server_script_path}")

        if server_script_path.endswith(".py"):
            # sys.executable keeps us on the same interpreter/venv as the client.
            command = sys.executable
        elif server_script_path.endswith((".js", ".mjs", ".cjs")):
            command = "node"
        else:
            raise ValueError(
                f"Unsupported server script '{server_script_path}'. Expected .py or .js"
            )

        server_params = StdioServerParameters(
            command=command,
            args=[server_script_path],
            env=os.environ.copy(),
        )

        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        self.stdio, self.write = stdio_transport

        self.session = await self.exit_stack.enter_async_context(
            ClientSession(self.stdio, self.write)
        )
        await self.session.initialize()

        response = await self.session.list_tools()
        mcp_tools = response.tools

        console.print(
            f"\n[bold green]Connected.[/bold green] Model: [cyan]{escape(self.model)}[/cyan]  "
            f"Tools: [cyan]{escape(', '.join(t.name for t in mcp_tools)) or 'none'}[/cyan]"
        )

        self.tools = convert_mcp_tools_to_gemini(mcp_tools)

    # ------------------------------------------------------------- tool calls

    async def _run_tool(self, tool_name: str, tool_args: dict) -> dict:
        """Execute one MCP tool and return a JSON-serializable response payload."""
        if self.session is None:
            return {"error": "Not connected to an MCP server."}
        try:
            result = await self.session.call_tool(tool_name, tool_args or {})
        except Exception as exc:  # tool crashed, bad args, server died, ...
            return {"error": f"{type(exc).__name__}: {exc}"}

        if getattr(result, "isError", False):
            return {"error": mcp_content_to_text(result.content)}
        return {"result": mcp_content_to_text(result.content)}

    async def process_query(self, query: str) -> str:
        """Send a query to Gemini, running any tool calls it requests."""
        self.history.append(
            types.Content(role="user", parts=[types.Part.from_text(text=query)])
        )

        config = types.GenerateContentConfig(tools=self.tools or None)
        final_text: list[str] = []

        for _ in range(MAX_TOOL_ROUNDS):
            response = self.genai_client.models.generate_content(
                model=self.model,
                contents=self.history,
                config=config,
            )

            candidate = (response.candidates or [None])[0]
            if candidate is None or not candidate.content or not candidate.content.parts:
                final_text.append("(no response from model)")
                break

            self.history.append(candidate.content)

            # Collect every function call the model asked for in this turn.
            calls = [p.function_call for p in candidate.content.parts if p.function_call]
            for part in candidate.content.parts:
                if part.text:
                    final_text.append(part.text)

            if not calls:
                break

            response_parts = []
            for call in calls:
                args = dict(call.args or {})
                # escape(): tool names and model-chosen args can contain square
                # brackets, which rich would otherwise eat as style markup.
                console.print(
                    f"[dim]-> calling tool [bold]{escape(call.name)}[/bold] "
                    f"with {escape(str(args))}[/dim]"
                )
                payload = await self._run_tool(call.name, args)
                response_parts.append(
                    types.Part.from_function_response(name=call.name, response=payload)
                )

            self.history.append(types.Content(role="user", parts=response_parts))
        else:
            final_text.append(f"(stopped after {MAX_TOOL_ROUNDS} tool rounds)")

        return "\n".join(t for t in final_text if t).strip() or "(empty response)"

    # ------------------------------------------------------------- chat loop

    async def chat_loop(self) -> None:
        """Run an interactive chat session with the user."""
        console.print(
            "\n[bold]MCP Client started.[/bold] "
            "Type your question, [cyan]reset[/cyan] to clear history, "
            "or [cyan]quit[/cyan] to exit."
        )

        while True:
            try:
                query = input("\nQuery: ").strip()
            except (EOFError, KeyboardInterrupt):
                console.print("\nBye.")
                break

            if not query:
                continue
            if query.lower() in {"quit", "exit"}:
                break
            if query.lower() == "reset":
                self.history.clear()
                console.print("[dim]Conversation history cleared.[/dim]")
                continue

            try:
                answer = await self.process_query(query)
            except Exception as exc:
                detail = escape(f"{type(exc).__name__}: {exc}")
                console.print(f"[bold red]Error:[/bold red] {detail}")
                continue

            # markup=False: the model's answer is arbitrary text, and rich would
            # otherwise swallow anything in square brackets as style tags.
            console.print()
            console.print(answer, markup=False, highlight=False)

    async def cleanup(self) -> None:
        """Shut down the MCP server subprocess and release resources."""
        try:
            await self.exit_stack.aclose()
        except Exception:
            # Closing stdio transports during shutdown can raise noisy
            # cancellation errors; nothing useful is left to do about them.
            pass


# ----------------------------------------------------------------- helpers


def mcp_content_to_text(content: Any) -> str:
    """Flatten an MCP tool result into plain text Gemini can consume."""
    if content is None:
        return ""

    items = content if isinstance(content, list) else [content]
    chunks: list[str] = []
    for item in items:
        text = getattr(item, "text", None)
        if text is not None:
            chunks.append(text)
            continue
        # Non-text content (images, embedded resources, structured data).
        dump = getattr(item, "model_dump", None)
        try:
            chunks.append(json.dumps(dump(mode="json") if dump else item, default=str))
        except (TypeError, ValueError):
            chunks.append(str(item))
    return "\n".join(chunks)


def clean_schema(schema: Any) -> Any:
    """
    Recursively strip JSON-schema keys the Gemini `Schema` type rejects.

    MCP servers commonly emit "$schema", "additionalProperties" and pydantic's
    "title", none of which the Gemini SDK accepts.
    """
    if isinstance(schema, list):
        return [clean_schema(item) for item in schema]
    if not isinstance(schema, dict):
        return schema

    cleaned: dict = {}
    for key, value in schema.items():
        if key not in ALLOWED_SCHEMA_KEYS:
            continue
        if key == "properties" and isinstance(value, dict):
            cleaned[key] = {k: clean_schema(v) for k, v in value.items()}
        elif key in {"items", "anyOf"}:
            cleaned[key] = clean_schema(value)
        else:
            cleaned[key] = value
    return cleaned


def convert_mcp_tools_to_gemini(mcp_tools: list) -> list:
    """
    Convert MCP tool definitions into Gemini function declarations.

    All declarations are wrapped in a single Tool, which is what the Gemini
    API expects for function calling.
    """
    declarations: list[FunctionDeclaration] = []

    for tool in mcp_tools:
        parameters = clean_schema(tool.inputSchema)
        # A tool with no inputs must not send an empty object schema.
        if not parameters.get("properties"):
            parameters = None
        try:
            declarations.append(
                FunctionDeclaration(
                    name=tool.name,
                    description=tool.description or "",
                    parameters=parameters,
                )
            )
        except Exception as exc:
            console.print(
                f"[yellow]Skipping tool '{escape(tool.name)}': incompatible schema "
                f"({type(exc).__name__})[/yellow]"
            )

    return [Tool(function_declarations=declarations)] if declarations else []


async def main() -> None:
    """Entry point: connect to the given MCP server and start chatting."""
    if len(sys.argv) < 2:
        print("Usage: python client.py <path_to_server_script>")
        sys.exit(1)

    client = MCPClient()
    try:
        await client.connect_to_server(sys.argv[1])
        await client.chat_loop()
    finally:
        await client.cleanup()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
