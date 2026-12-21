# Loop Engineering

A **writer–reviewer** LangGraph that drafts an explanation, then loops with structured critique until the reviewer passes or a revision cap is hit. Shows human-in-the-loop style quality control without manual stepping.

**Key points:** `ChatOpenAI` + `with_structured_output(Review)`; graph state with `draft`, `feedback`, `decision`, `revision_count`; `MAX_REVISIONS` safety bound.

## Files

### `backend.py`
Defines `Review` schema (`PASS` / `REVISE` + feedback), `State` typed dict, and nodes for **writer** and **reviewer** roles with beginner-friendly instructions. Compiles a `StateGraph` that re-enters the writer when the reviewer requests revision. Rich console output traces decisions—useful template for iterative content or code refinement loops.
