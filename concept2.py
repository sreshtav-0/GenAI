# State and Reducers
import operator

from pathlib import Path
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    query: str
    results: Annotated[list[str], operator.add]

def web(state):
    return {"results": ["web hit"]}

def db(state):
    return {"results": ["db hit"]}

def merge(state):
    return {}

b = StateGraph(State)
b.add_node(web)
b.add_node(db)
b.add_node(merge)

b.add_edge(START, "web")
b.add_edge(START, "db")
b.add_edge(["web", "db"], "merge")
b.add_edge("merge", END)

graph = b.compile()

# 5. Generate Mermaid Code
mermaid_code = graph.get_graph().draw_mermaid()
print(mermaid_code)

# 6. Save it as a mermaid file
Path("graph2.mmd").write_text(mermaid_code, encoding="utf-8")

result = graph.invoke({"query": "Who was Martin Luther King Jr.?"})
print(result)
