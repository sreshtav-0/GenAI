# LangChain Expression Language (LCEL)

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
