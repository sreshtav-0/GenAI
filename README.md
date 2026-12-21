# GenAI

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
