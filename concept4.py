from typing import Literal, TypedDict
from pathlib import Path
from random import randint
from langgraph.graph import START, END, StateGraph
from rich.console import Console

console = Console()

class GraphState(TypedDict):
    number: int
    result: str

def check_number(state: GraphState):
    console.print(f"[bold blue]Checking {state['number']}[/bold blue]")
    return {'result': ""}

def even_node(state: GraphState):
    return {'result': f"{state['number']} is even"}

def odd_node(state: GraphState):
    return {'result': f"{state['number']} is odd"}

def router_number(state:GraphState)->Literal["even", "odd"]:
    if state['number'] % 2 == 0:
        return 'even'
    return 'odd'

builder = StateGraph(GraphState)

builder.add_node("check", check_number)
builder.add_node('handle_even', even_node)
builder.add_node('handle_odd', odd_node)
builder.add_edge(START, 'check')
builder.add_conditional_edges(
    'check',
    router_number,
    {
        'even' : 'handle_even'
        'odd' : 'handle_odd'
    }
)
builder.add_edge('handle_even', END)
builder.add_edge('handle_odd', END)
graph = builder.compile()
mermaid_code = graph.get_graph().draw_mermaid()

Path(graph4.mmd).write_text(mermaid_code, encoding="utf-8")

number = randint(1, 100)
final_state = graph.invoke({'number': number, 'result': ""})

console.print(f"[bold magenta]{final_state['result']}[/bold magenta]")


