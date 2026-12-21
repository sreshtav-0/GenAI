# LangChain Agents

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
