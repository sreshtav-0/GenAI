"""
An example MCP server, so `client.py` can be tried end to end.
It exposes two groups of tools:
  * utilities  - clock, calculator, system info
  * filesystem - create folders and files, read, list, move

Run it indirectly through the client:
    python client.py server.py

All filesystem tools are confined to a single workspace directory. Set it with
the MCP_WORKSPACE environment variable (in .env or the shell); it defaults to
a "workspace" folder next to this script and is created on first use.

Replace this with any other MCP server script (your own, or a third party
one) - the client only needs a stdio server that speaks MCP.
"""

import math
import os
import platform
import shutil
from datetime import datetime, timezone
from pathlib import Path

from mcp.server.fastmcp import FastMCP

# log_level keeps the server's own INFO logs off the client's stderr.
mcp = FastMCP("demo-tools", log_level="ERROR")

# ----- workspace -----

# Every filesystem tool is sandboxed to this directory. The model chooses the
# arguments, so letting it roam the whole disk would be reckless.
WORKSPACE = Path(
    os.getenv("MCP_WORKSPACE") or Path(__file__).parent / "workspace"
).expanduser().resolve()

# Refuse to write files larger than this, to catch runaway generations.
MAX_WRITE_CHARS = 200_000
# Truncate reads so a huge file cannot blow up the model's context.
MAX_READ_CHARS = 20_000


class PathOutsideWorkspace(ValueError):
    """Raised when a requested path escapes the workspace sandbox."""


def _resolve(relative_path: str) -> Path:
    """
    Turn a user/model supplied path into an absolute path inside WORKSPACE.

    Rejects absolute paths, drive letters and any '..' that would climb out.
    """
    WORKSPACE.mkdir(parents=True, exist_ok=True)

    candidate = Path(relative_path.strip().strip('"').strip("'"))
    if candidate.is_absolute() or candidate.drive:
        # Allow an absolute path only if it is already inside the workspace.
        resolved = candidate.expanduser().resolve()
    else:
        resolved = (WORKSPACE / candidate).resolve()

    if resolved != WORKSPACE and WORKSPACE not in resolved.parents:
        raise PathOutsideWorkspace(
            f"'{relative_path}' is outside the workspace ({WORKSPACE}). "
            "Use a path relative to the workspace."
        )
    return resolved


def _display(path: Path) -> str:
    """Show a path relative to the workspace, for readable tool output."""
    try:
        rel = path.relative_to(WORKSPACE)
    except ValueError:
        return str(path)
    return str(rel) if str(rel) != "." else "."


# ----- utilities -----
@mcp.tool()
def current_time(tz: str = "utc") -> str:
    """Return the current date and time. tz is 'utc' or 'local'."""
    now = datetime.now(timezone.utc) if tz.lower() == "utc" else datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S ") + tz.upper()


@mcp.tool()
def calculate(expression: str) -> str:
    """
    Evaluate an arithmetic expression, e.g. "2 * (3 + 4)" or "sqrt(144)".
    Only math functions and numbers are allowed.
    """
    allowed = {k: v for k, v in vars(math).items() if not k.startswith("_")}
    try:
        value = eval(expression, {"__builtins__": {}}, allowed)  # noqa: S307
    except Exception as exc:
        return f"Could not evaluate '{expression}': {exc}"
    return str(value)


@mcp.tool()
def system_info() -> str:
    """Report the operating system and Python version of this machine."""
    return f"{platform.system()} {platform.release()} / Python {platform.python_version()}"


# ----- filesystem -----
@mcp.tool()
def workspace_info() -> str:
    """
    Report the absolute path of the workspace folder that all file operations
    are confined to, and how many entries it currently holds.
    """
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    count = sum(1 for _ in WORKSPACE.rglob("*"))
    return f"Workspace: {WORKSPACE} ({count} entries)"


@mcp.tool()
def create_directory(path: str) -> str:
    """
    Create a folder inside the workspace, including any missing parent
    folders. Succeeds quietly if the folder already exists.
    Example path: "notes/2026" or "project/src".
    """
    try:
        target = _resolve(path)
    except PathOutsideWorkspace as exc:
        return f"Refused: {exc}"

    if target.is_file():
        return f"Refused: '{_display(target)}' already exists as a file."

    existed = target.is_dir()
    target.mkdir(parents=True, exist_ok=True)
    verb = "Already exists" if existed else "Created folder"
    return f"{verb}: {_display(target)}"


@mcp.tool()
def write_file(path: str, content: str, overwrite: bool = False) -> str:
    """
    Create a file inside the workspace and write text into it. Parent folders
    are created automatically. If the file already exists, this fails unless
    overwrite is true, so existing work is never clobbered by accident.
    """
    try:
        target = _resolve(path)
    except PathOutsideWorkspace as exc:
        return f"Refused: {exc}"

    if target.is_dir():
        return f"Refused: '{_display(target)}' is a folder."
    if target.exists() and not overwrite:
        return (
            f"Refused: '{_display(target)}' already exists. "
            "Call again with overwrite=true to replace it, or use append_file."
        )
    if len(content) > MAX_WRITE_CHARS:
        return f"Refused: content is {len(content)} chars (limit {MAX_WRITE_CHARS})."

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    action = "Overwrote" if overwrite else "Created file"
    return f"{action}: {_display(target)} ({len(content)} chars)"


@mcp.tool()
def append_file(path: str, content: str) -> str:
    """
    Append text to the end of an EXISTING file in the workspace, without
    losing what is already there. The file must already exist - use
    write_file to create a new one.
    """
    try:
        target = _resolve(path)
    except PathOutsideWorkspace as exc:
        return f"Refused: {exc}"

    if target.is_dir():
        return f"Refused: '{_display(target)}' is a folder."
    # Appending to a missing file would silently create it, which turns a
    # misspelled filename into a stray file instead of a visible error.
    if not target.exists():
        return (
            f"Not found: '{_display(target)}'. Check the name, or use "
            "write_file to create it."
        )
    if len(content) > MAX_WRITE_CHARS:
        return f"Refused: content is {len(content)} chars (limit {MAX_WRITE_CHARS})."

    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle:
        handle.write(content)
    return f"Appended {len(content)} chars to {_display(target)}"


@mcp.tool()
def read_file(path: str) -> str:
    """
    Read a text file from the workspace and return its contents.
    Long files are truncated.
    """
    try:
        target = _resolve(path)
    except PathOutsideWorkspace as exc:
        return f"Refused: {exc}"

    if not target.exists():
        return f"Not found: {_display(target)}"
    if target.is_dir():
        return f"'{_display(target)}' is a folder. Use list_directory instead."

    try:
        text = target.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return f"'{_display(target)}' is not a UTF-8 text file."

    if len(text) > MAX_READ_CHARS:
        return text[:MAX_READ_CHARS] + f"\n... [truncated at {MAX_READ_CHARS} chars]"
    return text or "[file is empty]"


@mcp.tool()
def list_directory(path: str = ".") -> str:
    """
    List the folders and files directly inside a workspace folder.
    Use "." for the top of the workspace.
    """
    try:
        target = _resolve(path)
    except PathOutsideWorkspace as exc:
        return f"Refused: {exc}"

    if not target.exists():
        return f"Not found: {_display(target)}"
    if not target.is_dir():
        return f"'{_display(target)}' is a file, not a folder."

    entries = sorted(target.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
    if not entries:
        return f"{_display(target)} is empty."

    lines = [f"Contents of {_display(target)}:"]
    for entry in entries:
        if entry.is_dir():
            lines.append(f"  [dir]  {entry.name}/")
        else:
            lines.append(f"  [file] {entry.name}  ({entry.stat().st_size} bytes)")
    return "\n".join(lines)


@mcp.tool()
def move_path(source: str, destination: str) -> str:
    """
    Move or rename a file or folder within the workspace. Fails if something
    already exists at the destination.
    """
    try:
        src = _resolve(source)
        dst = _resolve(destination)
    except PathOutsideWorkspace as exc:
        return f"Refused: {exc}"

    if not src.exists():
        return f"Not found: {_display(src)}"
    if dst.exists():
        return f"Refused: '{_display(dst)}' already exists."

    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    return f"Moved {_display(src)} -> {_display(dst)}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
