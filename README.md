# Groq Conversational Bot

Async chat client for **Groq’s OpenAI-compatible** chat completions endpoint, with selectable models and rolling message history. Emphasizes low-latency inference and explicit HTTP rather than hiding details behind a thick abstraction.

**Key points:** `GROQ_KEY` environment variable; default `openai/gpt-oss-120b`; list of alternate Groq model ids; `httpx` async POST to `/openai/v1/chat/completions`.

## Files

### `main.py`
`ContextAwareGroq` stores `conversation_history` as role/content dicts compatible with chat APIs. Validates the key, exposes `available_model` for experimentation, and sends async requests with JSON payloads. Includes terminal styling for user feedback during multi-turn sessions—mirror structure used for OpenAI/Gemini bots in sibling branches.
