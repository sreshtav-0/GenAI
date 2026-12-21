# OpenAI Chatbot

Stateful asynchronous client for the **OpenAI Chat Completions API**, implemented with `httpx` and an explicit message list. Pairs with `test.py` for a minimal connectivity check against the same endpoint.

**Key points:** API key from environment; default `gpt-4o-mini`; conversation history in OpenAI chat message format; async HTTP for non-blocking CLI chat.

## Files

### `main.py`
`ContextAwareOpenAI` validates `api_key`, tracks `conversation_history`, and posts to `https://api.openai.com/v1/chat/completions`. Uses colored console output and structured error handling when the key is missing. Demonstrates the same architectural pattern as the Gemini and Groq branches for easy comparison across providers.

### `test.py`
Small `asyncio` + `httpx` smoke test that sends one user message with `Authorization: Bearer` and prints status and raw response body. Loads `OPENAI_API_KEY_VS` (or similar) from `.env` for quick key verification without running the full chat loop.
