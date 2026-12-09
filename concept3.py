# `Send` - map-reduce/dynamic parallelism 
import operator

from pathlib import Path
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

class Overall(TypedDict):
    topics: list[str]
    jokes: Annotated[list[str], operator.add]

class JokeInput(TypedDict):
    topic: str

def fan_out(state:Overall)->list[Send]:
    return [Send("write_joke", {"topic": t}) for t in state["topics"]]

def write_joke(state: JokeInput)->dict:
    return {"jokes": [f"A joke about {state["topic"]}"]}

builder = StateGraph(Overall)
builder.add_node("write_joke", write_joke)
builder.add_conditional_edges(START, fan_out, ["write_joke"])
builder.add_edge("write_joke", END)

graph =  builder.compile()

# 5. Generate Mermaid Code
mermaid_code = graph.get_graph().draw_mermaid()
print(mermaid_code)

# 6. Save it as a mermaid file
Path("graph3.mmd").write_text(mermaid_code, encoding="utf-8")

result = graph.invoke({
    "topics": ["Python", "Cats", "Space"],
    "jokes": []
})

for joke in result["jokes"]:
    print(joke)
