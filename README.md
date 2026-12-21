# LangChain RAG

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
