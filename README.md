# Multi-Modal Streamlit Chatbot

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
