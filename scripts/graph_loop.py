# LangGraph 반복: 조건을 만족할 때까지 되돌아가기 + 멈춤 장치 (Claude 없이, 터미널 실습)

import operator
from typing import Annotated, Literal, TypedDict

from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    number: int
    goal: int
    steps: int
    log: Annotated[list, operator.add]


def double(state):
    new_number = state["number"] * 2
    print(f" [노드 double] {state['number']} -> {new_number}")
    return {
        "number": new_number,
        "steps": state["steps"] + 1,
        "log": [new_number],
    }


def route_safe(state) -> Literal["double", END]:
    # 목표에 닿았거나, 5번 돌았으면 멈춥니다. (안전장치)
    if state["number"] >= state["goal"]:
        return END
    if state["steps"] >= 5:
        return END
    return "double"


def route_forever(state) -> Literal["double", END]:
    # 일부러 만든 잘못된 안내원: 멈추는 길이 없습니다.
    return "double"


def build(router):
    builder = StateGraph(State)
    builder.add_node("double", double)
    builder.add_edge(START, "double")
    builder.add_conditional_edges("double", router)
    return builder.compile()


start = {"number": 3, "goal": 40, "steps": 0, "log": [3]}

print("[1] 목표(40)에 닿을 때까지 두 배로")
result = build(route_safe).invoke(start)
print("최종 상태:", result)

print("\n[2] 목표가 너무 커서 5번 만에 멈추는 경우 (안전장치)")
result = build(route_safe).invoke({**start, "goal": 100000})
print("최종 상태:", result)

print("\n[3] 멈추는 길이 없는 잘못된 그래프 (돌 수 있는 횟수를 8로 제한)")
try:
    build(route_forever).invoke(start, config={"recursion_limit": 8})
except GraphRecursionError as e:
    print("멈췄어요:", type(e).__name__)
    print("메시지:", str(e).splitlines()[0])

print("\n그림(Mermaid 글)")
print(build(route_safe).get_graph().draw_mermaid())