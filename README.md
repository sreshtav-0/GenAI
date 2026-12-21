# Agents of the Deep (Deep Agents)

A single runnable that configures a **deep agent**—persistent memory, filesystem backends, and custom tools—on top of LangGraph-style orchestration. It demonstrates how long-horizon assistants combine model reasoning with structured storage and permissioned file access.

**Key points:** `create_deep_agent` with composite backends; user memory at `/memories/preferences.md`; custom `@tool` stubs for web fetch and notifications; Rich console output for debugging.

## Files

### `main.py`
Bootstraps environment variables (including `DEEP_AGENT_MODEL`), defines system conventions for memory, skills, and `/workspace/` scratch notes, and registers tools the agent may call. Wires `InMemorySaver`, `InMemoryStore`, and `CompositeBackend` (`StateBackend`, `StoreBackend`) so reads/writes stay scoped. Runs an interactive loop where the agent can update preferences, follow skills, and answer as a research-and-notes assistant—suitable as a template for deeper agent experiments.
