# LangGraph

Four ordered examples of **stateful graphs**: minimal linear workflows, reducers and fan-in, dynamic `Send` parallelism, and conditional routing. Each `concept#.py` maps to one graph pattern named in the file header comment.

**Key points:** `StateGraph`, `TypedDict` state, partial node updates; `Annotated[..., operator.add]` reducers; Mermaid export via `draw_mermaid()`; conditional edges for branching logic.

## Files

### `concept1.py`
**Minimum viable graph**: state fields `text` and `length`; nodes `shout` (uppercase) then `measure` (`len`); linear edges `START → shout → measure → END`. Writes Mermaid diagram to disk for visualization—baseline for all later graphs.

### `concept2.py`
**State and reducers**: parallel `web` and `db` nodes append to `results` using `Annotated[list[str], operator.add]`; `merge` fan-in before `END`. Shows how LangGraph merges concurrent partial updates safely.

### `concept3.py`
**`Send` map-style parallelism**: `fan_out` dispatches one `write_joke` child per topic; jokes list merges via reducer. Illustrates dynamic fan-out without hand-wiring a fixed number of nodes.

### `concept4.py`
**Conditional routing**: random `number` checked at `check`, then `router_number` chooses `even` vs `odd` handler nodes. Uses `add_conditional_edges` and Rich console logging—pattern for classification or guard-rail branching in agents.
