# Voice-Powered RAG

End-to-end **voice assistant**: microphone audio → ElevenLabs speech-to-text → LangChain agent with **FAISS RAG** → ElevenLabs TTS playback, hosted in **Gradio**. Grounds spoken answers in uploaded PDF/text documents.

**Key points:** `scribe_v1` STT; OpenAI chat + embeddings; retriever tool; `eleven_flash_v2_5` TTS; Gradio UI; strict env checks for keys.

## Files

### `main.py`
Loads documents with `PyPDFLoader`/`TextLoader`, splits and indexes with `FAISS`, builds a tool-calling agent with a retriever tool, and wires ElevenLabs clients for transcribe and synthesize. Gradio blocks capture audio, run the pipeline, and return spoken responses. Docstring lists required `OPENAI_API_KEY` and `ELEVENLABS_API_KEY` and the intended run command.
