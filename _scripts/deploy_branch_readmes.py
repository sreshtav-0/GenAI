"""Write README.md on each GenAI topic branch and optionally commit/push."""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

READMES: dict[str, str] = {
    "main": """# GenAI

This repository collects hands-on generative-AI and Python work: API clients, async networking, provider-specific chatbots, LangChain/LangGraph pipelines, RAG, Streamlit UIs, MCP tooling, and coursework exercises. Each topic lives on its own branch so the tree contains only files for that concept.

## Branches

| Branch | Focus |
|--------|--------|
| `Introduction` | Core Python foundations before GenAI APIs |
| `API_Fetching` | REST clients, API keys, and third-party JSON/image APIs |
| `Async-Ops` | `asyncio`, event loops, and concurrent HTTP with `aiohttp` |
| `OpenAI_ChatBot` | Stateful async chat against the OpenAI Chat Completions API |
| `Gemini_ChatBot` | Context-aware Gemini client via `httpx` |
| `Groq_Conv_Bot` | Multi-model conversational client on Groq |
| `StreamLit` | Progressive Streamlit UI concepts through charts, chat, and state |
| `Multi-Modal-StreamLit-ChatBot` | Four-provider model comparison app with a judge layer |
| `LangChain-Expression-Language` | LCEL chains, prompts, and session memory |
| `LangChain_Agents` | Model initialization, tools, and introductory agents |
| `Langchain_RAG` | Document loading through embeddings and Chroma |
| `LangGraph` | State graphs, reducers, `Send`, and conditional routing |
| `LoopEngineering` | Writer–reviewer LangGraph loop with structured critique |
| `MCPServers` | Model Context Protocol demo server and Gemini client |
| `Agents-of-the-Deep-(Deep-Agents)` | Deep agent with filesystem/memory backends and tools |
| `Voice_Powered_RAG` | Speech-in, RAG reasoning, speech-out with ElevenLabs + Gradio |
| `GenAI-HW-4+` | Assigned exercises: units, APIs, CLI, SQLite, async weather, regex |

Check out a branch to run that topic in isolation. Use its `README.md` for file-by-file detail.
""",
    "API_Fetching": """# API Fetching

Progressive exercises in calling public REST APIs with Python: loading secrets from the environment, composing URLs, parsing JSON, and handling binary image responses. Together they show how API keys, query parameters, and error handling show up in real client code.

**Key points:** `python-dotenv` for keys; `requests` for HTTP; separation of fetch, parse, and display logic; one external service per script (weather, recipes, API Ninjas).

## Files

### `API_Basics_I`
OpenWeatherMap weather lookup driven by a user-entered city. Loads `OPEN_WEATHER_MAP` from `.env`, builds a query URL with `appid` and units, and prints a formatted report from the JSON payload. Functions are passed as callables (`get_api_key`, `get_city`) so fetch logic stays testable. Timestamp fields are converted with timezone offset for readable local time.

### `API_Basics_II`
Recipe search against TheMealDB without an API key. Uses `urllib.parse.quote` for safe query strings, `requests.get` with a timeout, and `raise_for_status` for HTTP failures. `display_recipe` walks meal fields and ingredient keys to print category, area, and ingredients. Demonstrates public JSON APIs and defensive handling when the network or payload fails.

### `API_Basics_III`
Multi-endpoint client for API Ninjas (`NINJA_API_KEY`): jokes JSON, QR code PNG bytes, and related utilities. Shows header-based authentication (`X-Api-Key`), streaming/binary saves with Pillow, and typed helpers for user input. Illustrates when an API returns images instead of JSON and how to persist them locally.
""",
    "Agents-of-the-Deep-(Deep-Agents)": """# Agents of the Deep (Deep Agents)

A single runnable that configures a **deep agent**—persistent memory, filesystem backends, and custom tools—on top of LangGraph-style orchestration. It demonstrates how long-horizon assistants combine model reasoning with structured storage and permissioned file access.

**Key points:** `create_deep_agent` with composite backends; user memory at `/memories/preferences.md`; custom `@tool` stubs for web fetch and notifications; Rich console output for debugging.

## Files

### `main.py`
Bootstraps environment variables (including `DEEP_AGENT_MODEL`), defines system conventions for memory, skills, and `/workspace/` scratch notes, and registers tools the agent may call. Wires `InMemorySaver`, `InMemoryStore`, and `CompositeBackend` (`StateBackend`, `StoreBackend`) so reads/writes stay scoped. Runs an interactive loop where the agent can update preferences, follow skills, and answer as a research-and-notes assistant—suitable as a template for deeper agent experiments.
""",
    "Async-Ops": """# Async Ops

A staircase from blocking HTTP to structured asyncio programs: comparing sync vs async fetch times, tasks and `gather`, event-loop scheduling, concurrency limits, and production-style retries with `aiohttp`.

**Key points:** `asyncio.to_thread` for wrapping blocking `requests`; `create_task` / `gather`; semaphores for rate limiting; resilient async clients with timeouts and retries.

## Files

### `ASync_Await_I`
Side-by-side timing of synchronous `requests.get` loops versus `asyncio.to_thread` + `gather` over multiple URLs. Colored logging makes interleaving visible so the win from overlapping I/O is obvious. Good first proof that async helps when work is I/O-bound, not CPU-bound.

### `Async_Await_II`
Introduces `async def`, `await asyncio.sleep`, and `asyncio.gather` with named coroutines (`greet`). Shows sequential `await` versus concurrent scheduling and returned results from coroutines. Reinforces that async functions must be driven by an event loop (`asyncio.run(main())`).

### `Async_Await_III`
Documents what the **event loop** does (track tasks, cooperative switch on I/O waits) and demonstrates `asyncio.create_task` with staggered `await` order. Completed task results are collected explicitly. Useful mental model before touching HTTP clients.

### `Async_Await_IV`
Concurrent OpenWeatherMap fetches with **`aiohttp`** and a **`asyncio.Semaphore`** to cap parallel requests. Each worker acquires the semaphore before `session.get`, logging wait vs active fetch. Shows how to avoid hammering an API when fanning out many calls.

### `Async_Await_V`
End-to-end async recipe/weather-style client with `safe_api_call`: configurable retries, timeouts, optional headers, and JSON parsing via `aiohttp`. Loads base URLs and keys from the environment (`dotenv`). Demonstrates patterns you would keep in a small async service layer.
""",
    "Gemini_ChatBot": """# Gemini Chatbot

Minimal **context-aware** client for Google’s Gemini Generative Language API using async `httpx` and an in-memory conversation list. Shows how to thread multi-turn history into REST payloads without a heavyweight SDK wrapper.

**Key points:** `GEMINI_API_KEY` via `.env`; `generativelanguage.googleapis.com/v1beta`; `ContextAwareGemini` class owns model id and history; async request/response handling.

## Files

### `main.py`
Defines `ContextAwareGemini` with configurable model (default `gemini-2.5-pro`), validates the API key at construction, and appends user/model turns to `conversation_history`. Builds JSON bodies for `generateContent` (or chat-equivalent) endpoints and prints replies with terminal color helpers. Suitable as a starting point for CLI or notebook chat loops against Gemini.
""",
    "Groq_Conv_Bot": """# Groq Conversational Bot

Async chat client for **Groq’s OpenAI-compatible** chat completions endpoint, with selectable models and rolling message history. Emphasizes low-latency inference and explicit HTTP rather than hiding details behind a thick abstraction.

**Key points:** `GROQ_KEY` environment variable; default `openai/gpt-oss-120b`; list of alternate Groq model ids; `httpx` async POST to `/openai/v1/chat/completions`.

## Files

### `main.py`
`ContextAwareGroq` stores `conversation_history` as role/content dicts compatible with chat APIs. Validates the key, exposes `available_model` for experimentation, and sends async requests with JSON payloads. Includes terminal styling for user feedback during multi-turn sessions—mirror structure used for OpenAI/Gemini bots in sibling branches.
""",
    "OpenAI_ChatBot": """# OpenAI Chatbot

Stateful asynchronous client for the **OpenAI Chat Completions API**, implemented with `httpx` and an explicit message list. Pairs with `test.py` for a minimal connectivity check against the same endpoint.

**Key points:** API key from environment; default `gpt-4o-mini`; conversation history in OpenAI chat message format; async HTTP for non-blocking CLI chat.

## Files

### `main.py`
`ContextAwareOpenAI` validates `api_key`, tracks `conversation_history`, and posts to `https://api.openai.com/v1/chat/completions`. Uses colored console output and structured error handling when the key is missing. Demonstrates the same architectural pattern as the Gemini and Groq branches for easy comparison across providers.

### `test.py`
Small `asyncio` + `httpx` smoke test that sends one user message with `Authorization: Bearer` and prints status and raw response body. Loads `OPENAI_API_KEY_VS` (or similar) from `.env` for quick key verification without running the full chat loop.
""",
    "Introduction": """# Introduction (Python Foundations)

Ten scripts that build Python fluency before generative-AI work: language basics, operators, I/O, SQLite CRUD, core collections, performance intuition, and functions. Each `Intro#-genAI.py` file is a self-contained lesson with runnable examples.

**Key points:** Interpreted, dynamically typed Python; structured data from strings through sets; persistence with files, JSON, and SQLite; iteration and reusable functions.

## Files

### `Intro1-genAI.py`
Overview of Python traits (interpreted, high-level, OO/functional, dynamic typing, rich stdlib) plus `print` mechanics: `sep`, `end`, and formatted output with emoji literals. Establishes how scripts in this repo are meant to be run and read.

### `Intro2-genAi.py`
Operators: arithmetic, comparison, logical, membership, identity, assignment, and bitwise—with `copy` imported where mutability matters. Serves as reference when reading API and data-pipeline code later.

### `Intro3-genAI.py`
File I/O with context managers (`with open`), plus `json` and `sqlite3` imports for structured persistence. Includes a long sample text block used to practice reading, writing, and pretty-printing (`pprint`) data.

### `Intro4-genAI.py`
SQLite **CRUD** on a `users` table: `create_table`, insert, select, update, and delete via `sqlite3.connect`. Shows parameterized queries and schema creation with `IF NOT EXISTS`—the same DB patterns reused in homework branches.

### `Intro5-genAI.py`
Strings, lists, tuples, dictionaries, and sets: concatenation, repetition, indexing, and mutability contrasts. Printed section headers make it easy to jump to one collection type during review.

### `Intro6-genAI.py`
Lists vs tuples in practice (concatenation, repetition, mutability) and introduction to **`timeit`** / `random` for micro-benchmark intuition. Bridges toward async and performance topics in later branches.

### `Intro7-genAI.py`
Dictionary rules: unique immutable keys, ordered pairs, nested structures, and common access/update idioms. Example records (e.g. contact-like dicts) mirror JSON you will see from REST APIs.

### `Intro8-genAI.py`
Sets: uniqueness, unordered storage, and mutable set operations. Complements list/dict material when deduplicating or membership tests matter in data prep.

### `Intro9-genAI.py`
Iteration vocabulary (iterable vs iterator), `range`, `for`/`while`, and related control flow. Foundational for parsing API result lists and batching requests later.

### `Intro10-genAI.py`
Functions and the **DRY** principle: wrapping repeated blocks, modular error containment, and simple call patterns. Ends the introduction track before external API keys appear in `API_Fetching`.
""",
    "LangChain-Expression-Language": """# LangChain Expression Language (LCEL)

Incremental scripts from a single `invoke` on an LLM to composable **LCEL chains**, structured prompts, session history, and a capstone RAG-aware chat in `main.py`. File names `concept1.py`–`concept9.py` follow lesson order—not arbitrary placeholders.

**Key points:** `prompt | llm | parser` piping; `ChatPromptTemplate` and `MessagesPlaceholder`; `RunnableWithMessageHistory`; FAISS retrieval wired into a runnable graph.

## Files

### `concept1.py`
**Basic LLM invocation** with `SystemMessage` + `HumanMessage` and `langchain_openai.OpenAI`. Loads and validates `OPENAI_API_KEY`. Smallest possible LangChain call before chains appear.

### `concept2.py`
**Manual multi-turn history** using message classes (`AIMessage`, `HumanMessage`, `SystemMessage`) and `ChatOpenAI.invoke`. Shows how the model sees prior turns when you assemble the list yourself.

### `concept3.py`
**First LCEL chain**: `PromptTemplate | ChatOpenAI | StrOutputParser` for a parameterized joke prompt. Introduces the pipe operator as composition of runnables.

### `concept4.py`
**ChatPromptTemplate** with system/human templates and multiple input variables. Structured prompts replace ad-hoc string concatenation for repeatable instructions.

### `concept5.py`
**Chat history via `MessagesPlaceholder`** inside a template, backed by `ChatMessageHistory`. Inserts prior turns into the prompt slot LangChain expects.

### `concept6.py`
**`RunnableWithMessageHistory`**: automatic session history, persistence across invocations, and session ids. Documents the pattern used in production chat wrappers.

### `concept7.py`
Helper layer on top of `concept6`—e.g. `fetch_history_messages(session_id)` for inspecting stored `BaseMessage` lists. Bridges lesson code to debugging and tests.

### `concept8.py`
**Chatbot memory exercise**: multi-turn `invoke` loop to verify the model remembers context when history runnables are wired correctly. Uses the same key and message types as earlier concepts.

### `concept9.py`
**History trimming and retrieval-style chaining** with `trim_messages`, `itemgetter`, and placeholders so long sessions stay within context limits. Prepares for the fuller pipeline in `main.py`.

### `main.py`
**Capstone**: small in-memory corpus → `RecursiveCharacterTextSplitter` → `FAISS` + `OpenAIEmbeddings` → retriever fused into a chat chain with `RunnableWithMessageHistory` and `SessionStore`. Demonstrates LCEL as the glue between RAG and conversational memory.
""",
    "LangChain_Agents": """# LangChain Agents

Entry materials for LangChain **model integration**, **tools**, and notebook exploration—how LLMs request structured tool calls and how to initialize chat models from one API.

**Key points:** `init_chat_model`; tool definitions the model can invoke; Jupyter notebook walkthrough; minimal `requirements.txt` for kernels.

## Files

### `LangChain_model_Integration.py`
Loads environment configuration and uses `langchain.chat_models.init_chat_model` to construct a chat model with pprint-friendly inspection of responses. Shows the modern single entry point for swapping providers during agent experiments.

### `LangChain_Tools.py`
Explains the tool contract: name, description, and callable the model can request during agent runs. Includes annotated examples of tools that fetch data or run side-effecting operations—foundation for ReAct-style agents.

### `LangChain_intro.ipynb`
Notebook-based tour of LangChain concepts (cells mix markdown explanation and executable setup). Use it for interactive probing before running the `.py` tooling scripts.

### `requirements.txt`
Lists `ipykernel` so the notebook runs in a dedicated Jupyter environment aligned with the branch.
""",
    "LangGraph": """# LangGraph

Four ordered examples of **stateful graphs**: minimal linear workflows, reducers and fan-in, dynamic `Send` parallelism, and conditional routing. Each `concept#.py` maps to one graph pattern named in the file header comment.

**Key points:** `StateGraph`, `TypedDict` state, partial node updates; `Annotated[..., operator.add]` reducers; Mermaid export via `draw_mermaid()`; conditional edges for branching logic.

## Files

### `concept1.py`
**Minimum viable graph**: state fields `text` and `length`; nodes `shout` (uppercase) then `measure` (`len`); linear edges `START → shout → measure → END`. Writes Mermaid diagram to disk for visualization—baseline for all later graphs.

### `concept2.py`
**State and reducers**: parallel `web` and `db` nodes append to `results` using `Annotated[list[str], operator.add]`; `merge` fan-in before `END`. Shows how LangGraph merges concurrent partial updates safely.

### `concept3.py`
**`Send` map-style parallelism**: `fan_out` dispatches one `write_joke` child per topic; jokes list merges via reducer. Illustrates dynamic fan-out without hand-wiring a fixed number of nodes.

### `concept4.py`
**Conditional routing**: random `number` checked at `check`, then `router_number` chooses `even` vs `odd` handler nodes. Uses `add_conditional_edges` and Rich console logging—pattern for classification or guard-rail branching in agents.
""",
    "Langchain_RAG": """# LangChain RAG

Chapter-style modules for **retrieval-augmented generation**: load documents, split text, embed, persist in Chroma, and expose search in Streamlit. Filenames `A_`–`D2_` follow the teaching sequence (loader → splitter → embeddings → vector DB → UI).

**Key points:** PDF/HTML/JSON loaders; multiple splitter strategies; OpenAI embeddings; Chroma persistence; Streamlit as a thin retrieval UI.

## Files

### `A_doc_loader.py`
**Document loaders** (e.g. web/PDF via BeautifulSoup and LangChain loaders) to produce `Document` objects for downstream splitting. Chapter 1 entry point—run this before splitters to populate `pdf_documents` and friends.

### `B_data_splitters.py`
Compares **Character**, **RecursiveCharacter**, **HTML header**, and **JSON** splitters with documented chunk sizes and overlap; imports loaded docs from `A_doc_loader`. Explains why recursive splitting is the default for generic prose.

### `C_Embeddings.py`
Embeds text with OpenAI (or configured) embedding models and pprint’s vector metadata. Connects natural language to dense vectors used for similarity search.

### `D1_ChromaDB.py`
Builds a **Chroma** collection from split documents in a temp or local path, demonstrating insert and query loops without a UI. CLI-oriented persistence check before Streamlit.

### `D2_ChromaST.py`
**Streamlit front-end** on top of Chroma retrieval—user query in, top-k chunks out, suitable for demoing grounded answers. Closes the RAG loop started in modules A–D1.
""",
    "LoopEngineering": """# Loop Engineering

A **writer–reviewer** LangGraph that drafts an explanation, then loops with structured critique until the reviewer passes or a revision cap is hit. Shows human-in-the-loop style quality control without manual stepping.

**Key points:** `ChatOpenAI` + `with_structured_output(Review)`; graph state with `draft`, `feedback`, `decision`, `revision_count`; `MAX_REVISIONS` safety bound.

## Files

### `backend.py`
Defines `Review` schema (`PASS` / `REVISE` + feedback), `State` typed dict, and nodes for **writer** and **reviewer** roles with beginner-friendly instructions. Compiles a `StateGraph` that re-enters the writer when the reviewer requests revision. Rich console output traces decisions—useful template for iterative content or code refinement loops.
""",
    "MCPServers": """# MCP Servers

Minimal **Model Context Protocol** stack: a sandboxed tool server and a **Gemini-powered CLI client** that discovers tools over stdio and lets the model call them in a chat loop.

**Key points:** FastMCP tool registration; workspace jail for filesystem tools; subprocess stdio transport; function declarations handed to Gemini.

## Files

### `server.py`
FastMCP server exposing **utility** tools (clock, calculator, system info) and **filesystem** tools confined to `MCP_WORKSPACE`. Enforces path resolution inside the workspace, size limits on read/write, and documents how to swap in other MCP servers. Run indirectly via `python client.py server.py`.

### `client.py`
Launches the server as a subprocess, lists MCP tools, maps them to Gemini function declarations, and runs an interactive chat where the model may invoke tools to answer questions. Documents the end-to-end MCP flow for local experimentation.
""",
    "Multi-Modal-StreamLit-ChatBot": """# Multi-Modal Streamlit Chatbot

Local Streamlit app that sends **one prompt** to ChatGPT, Gemini, Groq, and Claude (Anthropic Messages API) under identical instructions, then compares answers with overlap metrics and an optional judge model. Built for controlled cross-model evaluation and prompt-technique experiments.

**Key points:** Shared system prompt, technique, and token limit; optional image attachments with honest vision-capability checks; session-only API keys; Jaccard overlap plus JSON judge output.

## Files

### `app.py`
Streamlit UI: sidebar keys/models, prompt form, optional reference answer and image upload, and four-column results with latency. Orchestrates `run_comparison`, history TTL, and delete controls. Entry point: `streamlit run app.py`.

### `llm_handler.py`
Provider adapters for OpenAI, Gemini, Groq, and Anthropic: model lists, vision allowlists, temperature rules, shared prompt techniques, and `call_provider` error isolation. Single place API quirks are normalized so comparisons stay fair.

### `comparison.py`
**Jaccard** pairwise overlap on tokens, judge prompt builder, JSON parser for structured critique (similarities, differences, reasoning, accuracy), and in-memory history expiry helpers. Keeps scoring logic separate from UI and HTTP.

### `requirements.txt`
Pinned minimum versions for Streamlit and the four provider SDKs used by `llm_handler.py`.

### `tests/test_core.py`
Unit tests for image encoding/MIME handling, vision gating, Claude temperature cap, overlap math, judge JSON parsing, and history expiry—guards regressions without calling live APIs.

### `.gitignore`
Excludes caches, secrets, and local artifacts so keys and bytecode are not committed.
""",
    "StreamLit": """# StreamLit

A concept lab of **thirteen** `concept#.py` demos plus a sample **multipage** `Pages/` route and a CSV asset for charts. Numbers track lesson order from magic rendering through caching, inputs, media, layout, chat, and session state—not random filenames.

**Key points:** Progressive widgets (`st.write`, forms, charts, chat); `@st.cache_data`; `st.session_state`; multipage `Pages/about.py`; fetal-health CSV for realistic plots.

## Files

### `concept1.py`
**Streamlit magic**: bare `df`, literals, and Matplotlib figures at top level render without explicit `st.write`. Teaches implicit display rules and quick data previews.

### `concept2.py`
Playful **UI effects** (`st.balloons`, `st.snow`) and buttons with success messages. Lightweight introduction to interaction and feedback widgets.

### `concept3.py`
**Dataflow and caching**: slider input drives `@st.cache_data` expensive function; callback on button click. Shows rerun model and why cache decorators matter.

### `concept4.py`
**Text elements**: `title`, `header`, `subheader`, `write` with mixed types and limited HTML via `unsafe_allow_html`. Foundation for structuring app copy.

### `concept5.py`
**Tabular display**: `st.dataframe` and editable `st.data_editor` on a small people table. Introduces in-browser table editing.

### `concept6.py`
**Charts part 1**: area and simple charts from generated weather-like series. Begins the visualization track continued in `concept7.py`.

### `concept7.py`
**Charts part 2**: Altair, Seaborn, Plotly, Graphviz, and Matplotlib in one demo screen. Compares declarative vs imperative plotting inside Streamlit.

### `concept8.py`
**Input widgets**: buttons, forms, text/number inputs, sliders, select boxes, toggles, file upload, camera/audio, chat input, and more—grouped by widget family in comments.

### `concept9.py`
**Media and branding**: `st.logo`, `st.audio`, images/video, and related presentation widgets using assets under `StreamLit/Assets/`.

### `concept10.py`
**Chat UI**: `st.chat_message` roles (user/assistant/system) and `st.status` for long-running steps. Precursor to full chatbots in later branches.

### `concept11.py`
**Status callouts**: `success`, `info`, `warning`, `error`, and related feedback components with dividers. Documents visual emphasis patterns.

### `concept12.py`
**Layout and containers**: `st.columns`, `st.container`, CSS keyed styling, `st.expander`, and width/alignment options. Shows how to structure dense dashboards.

### `concept13.py`
**Caching and state**: user-defined functions in the UI, `@st.cache_data` / `st.session_state` patterns for persistent widget values across reruns. Capstone for interactive app behavior.

### `Pages/about.py`
Multipage **About** route (`st.title` / `st.write`) illustrating Streamlit’s `Pages/` navigation alongside root `concept*.py` scripts.

### `StreamLit/Assets/fetal_health.csv`
Tabular dataset (cardiotocography-style features) used as realistic input for chart concepts. Keeps examples grounded in numeric data rather than purely random series.
""",
    "Voice_Powered_RAG": """# Voice-Powered RAG

End-to-end **voice assistant**: microphone audio → ElevenLabs speech-to-text → LangChain agent with **FAISS RAG** → ElevenLabs TTS playback, hosted in **Gradio**. Grounds spoken answers in uploaded PDF/text documents.

**Key points:** `scribe_v1` STT; OpenAI chat + embeddings; retriever tool; `eleven_flash_v2_5` TTS; Gradio UI; strict env checks for keys.

## Files

### `main.py`
Loads documents with `PyPDFLoader`/`TextLoader`, splits and indexes with `FAISS`, builds a tool-calling agent with a retriever tool, and wires ElevenLabs clients for transcribe and synthesize. Gradio blocks capture audio, run the pipeline, and return spoken responses. Docstring lists required `OPENAI_API_KEY` and `ELEVENLABS_API_KEY` and the intended run command.
""",
    "GenAI-HW-4+": """# GenAI Homework (IV–IX)

Assigned exercises spanning unit conversion, public APIs, CLI tools, SQLite inventory, async weather, and email validation. Each file is one homework module; names `GenAI-HW-*` map to assignment numbers, not internal concept ids.

**Key points:** Defensive validation and timeouts; `argparse` + env for APIs; SQL CRUD; sync vs async weather fetch; regex input verification.

## Files

### `GenAI-HW-IV.py`
**Unit conversion**: MPG to km/L with explicit constants, input validation (`math.isfinite`, non-negative mpg), and configurable decimal precision. Pure function style without external APIs.

### `GenAI-HW-V`
**TheMealDB recipe CLI**: `fetch_recipe` with timeout, HTTP error handling, and pretty printing of meal metadata and ingredients. Default dish name provided for quick runs.

### `GenAI-HW-VI`
**OMDb movie lookup CLI**: `argparse`, optional API key from flag or `OMDB_API_KEY`, structured exit codes, and `requests` to `omdbapi.com`. Demonstrates script-style tools with `.env` support.

### `GenAI-HW-VII`
**SQLite product inventory**: schema creation, seed data, insert-or-ignore, and queries over `products` with expiry dates. Reinforces CRUD from the Introduction branch in a graded shape.

### `GenAI-HW-VIII`
**Async vs sync weather**: blocking `requests` fetch compared with an async pathway using OpenWeatherMap and `OPEN_WEATHER_MAP` from `.env`. Highlights when to adopt asyncio for I/O-bound homework extensions.

### `GenAI-HW-IX`
**Email validation loop**: interactive REPL testing addresses against `EMAIL_PATTERN` until blank input exits. Focuses on practical regex and user messaging rather than network calls.
""",
}


def run(cmd: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, check=check)


def deploy(commit: bool, push: bool) -> int:
    run(["git", "fetch", "origin"], REPO)
    errors: list[str] = []

    for branch, content in READMES.items():
        ref = f"origin/{branch}"
        probe = run(["git", "rev-parse", "--verify", ref], REPO, check=False)
        if probe.returncode != 0:
            errors.append(f"skip {branch}: no {ref}")
            continue

        wt: Path | None = None
        on_main_repo = branch == "main"
        if on_main_repo:
            wt = REPO
        else:
            tmp = tempfile.mkdtemp(prefix="genai-readme-")
            wt = Path(tmp) / "wt"
            run(["git", "worktree", "add", "-B", branch, str(wt), ref], REPO)

        readme = wt / "README.md"
        readme.write_text(content.strip() + "\n", encoding="utf-8")
        if not commit:
            print(f"[dry] wrote README for {branch}")
            if not on_main_repo:
                run(["git", "worktree", "remove", "--force", str(wt)], REPO)
            continue

        status = run(["git", "status", "--porcelain"], wt, check=False)
        run(["git", "add", "README.md"], wt)
        diff = run(["git", "diff", "--cached", "--quiet"], wt, check=False)
        if diff.returncode == 0 and "README.md" not in status.stdout:
            print(f"[ok] {branch}: README unchanged")
            if not on_main_repo:
                run(["git", "worktree", "remove", "--force", str(wt)], REPO)
            continue

        run(
            ["git", "commit", "-m", f"docs: add branch README for {branch}"],
            wt,
        )
        if push:
            push_r = run(
                ["git", "push", "origin", f"HEAD:{branch}"],
                wt,
                check=False,
            )
            if push_r.returncode != 0:
                errors.append(f"{branch} push failed: {push_r.stderr.strip()}")
            else:
                print(f"[pushed] {branch}")
        else:
            print(f"[committed] {branch}")
        if not on_main_repo:
            run(["git", "worktree", "remove", "--force", str(wt)], REPO)

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    return 0


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--commit", action="store_true")
    p.add_argument("--push", action="store_true")
    args = p.parse_args()
    if args.push and not args.commit:
        p.error("--push requires --commit")
    raise SystemExit(deploy(args.commit, args.push))


if __name__ == "__main__":
    main()