# LangGraph 상태 칸: 덮어쓰기 vs 쌓기 (Claude 없이, 터미널 실습)

import operator
from typing import Annotated, TypedDict
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    last_step: str                          # 덮어쓰기 칸
    log: Annotated[list, operator.add]      # 쌓기 칸

def step_a(state):
    return {"last_step": "A", "log": ["A 실행"]}

def step_b(state):
    return {"last_step": "B", "log": ["B 실행"]}

def step_c(state):
    return {"last_step": "C", "log": ["C 실행"]}

builder = StateGraph(State)
builder.add_node("a", step_a)
builder.add_node("b", step_b)
builder.add_node("c", step_c)
builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("b", "c")
builder.add_edge("c", END)
graph = builder.compile()

result = graph.invoke({"last_step": "", "log": ["시작"]})
print("last_step:", result["last_step"])
print("log:", result["log"])