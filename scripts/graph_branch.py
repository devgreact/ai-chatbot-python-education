# LangGraph 첫 갈림길: 숫자에 따라 다른 노드로 (Claude 없이, 터미널 실습)

from typing import Literal, TypedDict
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    number: int
    message: str

def check(state):
    print(" [노드 check] 받은 상태:", state)
    return {}

def say_big(state):
    print(" [노드 say_big]")
    return {"message": "큰 수예요"}

def say_small(state):
    print(" [노드 say_small]")
    return {"message": "작은 수예요"}

def route(state) -> Literal["say_big", "say_small", END]:
    # 갈림길 안내원: 다음에 갈 노드의 이름표를 돌려줍니다.
    if state["number"] < 0:
        return END
    if state["number"] >= 10:
        return "say_big"
    return "say_small"

builder = StateGraph(State)
builder.add_node("check", check)
builder.add_node("say_big", say_big)
builder.add_node("say_small", say_small)
builder.add_edge(START, "check")
builder.add_conditional_edges("check", route)
builder.add_edge("say_big", END)
builder.add_edge("say_small", END)
graph = builder.compile()

for number in [25, 3, -5]:
    print(f"\n[number={number}]")
    print("최종 상태:", graph.invoke({"number": number, "message": "(없음)"}))

print("\n그림(Mermaid 글)")
print(graph.get_graph().draw_mermaid())