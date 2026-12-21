# Gemini Chatbot

Minimal **context-aware** client for Google’s Gemini Generative Language API using async `httpx` and an in-memory conversation list. Shows how to thread multi-turn history into REST payloads without a heavyweight SDK wrapper.

**Key points:** `GEMINI_API_KEY` via `.env`; `generativelanguage.googleapis.com/v1beta`; `ContextAwareGemini` class owns model id and history; async request/response handling.

## Files

### `main.py`
Defines `ContextAwareGemini` with configurable model (default `gemini-2.5-pro`), validates the API key at construction, and appends user/model turns to `conversation_history`. Builds JSON bodies for `generateContent` (or chat-equivalent) endpoints and prints replies with terminal color helpers. Suitable as a starting point for CLI or notebook chat loops against Gemini.
