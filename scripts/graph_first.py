# LangGraph 첫 그래프: 글 정리 -> 글자 수 세기 (Claude 없이, 터미널 실습)

from typing import TypedDict
from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    text: str
    length: int


def clean(state):
    # 앞뒤 공백을 지우고, 여러 칸 띄어쓰기를 한 칸으로 줄입니다. 바꾼 칸(text)만 돌려줍니다.
    print(" [노드 clean] 받은 상태:", state)
    cleaned = " ".join(state["text"].split())
    return {"text": cleaned}


def count(state):
    # 정리된 글의 글자 수를 셉니다. 바꾼 칸(length)만 돌려줍니다.
    print(" [노드 count] 받은 상태:", state)
    return {"length": len(state["text"])}


builder = StateGraph(State)
builder.add_node("clean", clean)
builder.add_node("count", count)
builder.add_edge(START, "clean")
builder.add_edge("clean", "count")
builder.add_edge("count", END)
graph = builder.compile()

print("[1] 실행")
result = graph.invoke({"text": "  안녕   하세요   반가워요  "})
print("최종 상태:", result)

print("\n[2] 그림(Mermaid 글)")
print(graph.get_graph().draw_mermaid())