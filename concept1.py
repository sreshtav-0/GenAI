# Minimum viable graph
from pathlib import Path
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

# 1. State
class State(TypedDict):
    text: str 
    length: int 

# 2. Nodes - takes state, return a PARTIAL update
def shout(state:State)->dict:
    return {"text": state["text"].upper()}

def measure(state:State)->dict:
    return {"length": len(state["text"])}

# 3. Graph 
builder = StateGraph(State)
builder.add_node("shout", shout)
builder.add_node("measure", measure)
builder.add_edge(START, "shout")
builder.add_edge("shout", "measure")
builder.add_edge("measure", END)

# 4. Compile -> runnable
graph = builder.compile()

# 5. Generate Mermaid Code
mermaid_code = graph.get_graph().draw_mermaid()
print(mermaid_code)

# 6. Save it as a mermaid file
Path("graph.mmd").write_text(mermaid_code, encoding="utf-8")

# 7. Run
print(graph.invoke({"text": "hello sreshtav"}))