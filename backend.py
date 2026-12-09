import os
from typing import Literal, TypedDict
from pathlib import Path
from langchain_openai import ChatOpenAI
from langgraph.graph import START, END, StateGraph
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from rich.console import Console

load_dotenv()

console = Console()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = 'gpt-6.1-sol'
MAX_REVISIONS = 3

model = ChatOpenAI(model = MODEL, api_key = OPENAI_API_KEY)

class Review(BaseModel):
    decision: Literal['PASS', 'REVISE'] = Field(
        description='PASS only if the answer satisfies every review rule; otheriwse REVISE'
    )
    feedback: str = Field(
        description = "Short, specific feedback. Empty string when decision is PASS."
    )

reviewer_model = model.with_structured_output(Review)

class State(TypedDict):
    topic:str
    draft:str
    feedback:str
    decision:str
    revision_count:int


def writer(state:State):
    response = model.invoke([{
        'role': 'system',
        'content': (
            'You are a beginner-friendly instructor. Explain the topic in 120-160 words.'
            'Use simple language, one everyday analogy, and one mini-example.'
        )},
        {
            'role': 'user',
            'content': f"Explain: {state['topic']}"
        }
    ])
    return {
        "draft": response.content,
        "feedback": "",
        "decision": "",
        "revision_count": 0
    }

def reviewer(state:State):
    review = reviewer_model.invoke([{
        "role": "system",
        "content": (
            "You are a strict reviewer. Check the answer using ONLY these rules:\n"
            "1. It is easy for a beginner.\n"
            "2. It contains an everyday analogy.\n"
            "3. It contains a mini concrete example.\n"
            "4. It stays focused on the requested topic.\n"
            "If any rule fails, choose REVISE and give one or two precise improvements."
        )
    },
    {
        "role": "user",
        "content": f"Topic: {state['topic']}\n\nAnswer:\n{state['draft']}"
    }
    ])
    return {"decision": review.decision, "feedback": review.feedback}

def reviser(state:State):
    response = model.invoke([{
        "role": "system",
        "content": (
            "You are a reviser. Improve the answer using the reviewer feeback."
            "Keep it beginner-friendly and concise. Return only the improved answer"
        )},
        {
          "role": "user",
          "content": (
            f"Topic: {state['topic']}\n\n"
            f"Current answer:\n{state['draft']}\n\n"
            f"Reviewer feedback:\n{state['feedback']}"
          )
        }
    ])
    return {"draft": response.content, "revision_count": state["revision_count"]+1}

def route_after_review(state:State):
    if state['decision'] == 'PASS':
        return 'done'
    if state['revision_count'] >= MAX_REVISIONS:
        return 'done'
    return 'revise'

builder = StateGraph(State)
builder.add_node('writer', writer)
builder.add_node('reviewer', reviewer)
builder.add_node('reviser', reviser)

builder.add_edge(START, 'writer')
builder.add_edge('writer', 'reviewer')
builder.add_conditional_edges(
    'reviewer', 
    route_after_review, 
    {'revise': 'revise', 'done':END}
)
builder.add_edge('reviser', 'reviewer')

graph = builder.compile()

mermaid_code = graph.get_graph().draw_mermaid()

Path("LoopEngineering.mmd").write_text(mermaid_code, encoding='utf-8')

def run_workflow(topic:str):
    initial_state: State = {
        'topic': topic,
        'draft': "",
        'feedback': "",
        'decision': "",
        'revision_count': 0
    }

    final_state = initial_state.copy()
    events = []

    for update in graph.stream(initial_state, stream_mode='updates'):
        for node_name, values in update.items():
            final_state.update(values)
            events.append({
                'agent': node_name,
                'draft': values.get('draft', ""),
                'decision': values.get('decision', ""),
                'feedback': values.get('feedback', ""),
                'revision_count': final_state['revision_count'],
            })

    return {
        'topic': topic,
        'events': events,
        'final_answer': final_state['draft'],
        'final_decision': final_state['decision'],
        'revision_count': final_state['revision_count'],
        'provider': 'OpenAI',
        'model': MODEL
    }

def runner(topic:str):
    result = run_workflow(topic)

    console.print("[bold cyan]=== SELF-CORRECTING MULTI-AGENT DEMO ===[/bold cyan]")
    console.print(f"[bold blue]Provider: {result['provider']}[/bold blue]")
    console.print(f"[bold yellow]Model: {result['model']}[/bold yellow]")
    console.print(f"[bold #A75211]Topic: {result['topic']}\n[/bold #A75211]")


    for event in result["events"]:
        console.print(f"[bold purple]\n--- {event['agent'].upper()} ---[/bold purple]")
        if event["agent"] in {"writer", "reviser"}:
            console.print(f"{event["draft"]}") 
        elif event["agent"] == "reviewer":
            console.print(f"[bold #145C9E]Decision: {event['decision']}[/bold #145C9E]")
            console.print(f"[bold #053B06]Decision: {event['feedback']}[/bold #053B06]" or "No changes needed")

    console.print("[bold blue]=== FINAL ANSWER ===[/bold blue]")
    console.print(f"[bold #C53062]{result['final_answer']}[/bold #C53062]")
    console.print(f"[bold #FFE20A]\nFinal Decision{result['final_decision']}[/bold #FFE20A]")
    console.print(f"[bold #6B0F1A]\nRevision used:{result['revision_count']}[/bold #6B0F1A]")


if __name__ == "__main__":
    topic = console.input("[bold cyan]Enter a topic: (example: What is an AI agent)[/bold cyan]").strip()
    if topic:
        runner(topic)