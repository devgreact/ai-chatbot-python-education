# 도구 호출 반복(Agent)을 LangGraph로 짓기 (터미널 실습)
# 실행: python -m scripts.agent_graph

import operator
import tomllib
from typing import Annotated, Literal, TypedDict

import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.graph import END, START, StateGraph

from chatbot import get_message_text, make_tool_llm, run_tool_call


class AgentState(TypedDict):
    messages: Annotated[list, operator.add]   # 대화 메시지 (쌓기)
    steps: Annotated[list, operator.add]      # 도구 실행 기록 (쌓기)
    in_tokens: Annotated[int, operator.add]   # 입력 토큰 (더하기)
    out_tokens: Annotated[int, operator.add]  # 출력 토큰 (더하기)
    rounds: int                               # LLM을 부른 횟수 (덮어쓰기)
    total_calls: int                          # 실행한 도구 개수 (덮어쓰기)
    seen: dict                                # 이미 실행한 도구 요청과 결과 (덮어쓰기)


def build_agent_graph(tool_llm, max_rounds=5, max_calls=5, max_total_calls=10):
    # 노드를 이 함수 안에 만들어서 바깥 인자(tool_llm, 제한 숫자들)를 그대로 씁니다.

    def call_llm(state):
        reply = tool_llm.invoke(state["messages"])
        print(f" [노드 call_llm] {state['rounds'] + 1}번째 호출, 도구 요청 {len(reply.tool_calls)}개")
        return {
            "messages": [reply],
            "in_tokens": reply.usage_metadata["input_tokens"],
            "out_tokens": reply.usage_metadata["output_tokens"],
            "rounds": state["rounds"] + 1,
        }

    def run_tools(state):
        reply = state["messages"][-1]
        total_calls = state["total_calls"]
        seen = dict(state["seen"])
        new_messages = []
        new_steps = []

        for number, call in enumerate(reply.tool_calls):
            key = call["name"] + str(call["args"])

            if number >= max_calls:
                result, ok = f"한 번에 {max_calls}개까지만 실행해서 이 요청은 건너뛰었어요.", False
            elif total_calls >= max_total_calls:
                result, ok = f"도구는 질문 하나에 {max_total_calls}번까지만 실행해서 건너뛰었어요.", False
            elif key in seen:
                result, ok = f"같은 요청을 이미 실행했어요. 앞의 결과는 {seen[key]}입니다.", False
            else:
                result, ok = run_tool_call(call)
                total_calls = total_calls + 1
                if ok:
                    seen[key] = result

            new_steps.append(
                {"round": state["rounds"], "name": call["name"], "args": call["args"], "result": result, "ok": ok}
            )
            status = "success" if ok else "error"
            new_messages.append(ToolMessage(content=result, tool_call_id=call["id"], status=status))

        print(f" [노드 run_tools] 도구 요청 {len(reply.tool_calls)}개 처리")
        return {
            "messages": new_messages,
            "steps": new_steps,
            "total_calls": total_calls,
            "seen": seen,
        }

    def after_llm(state) -> Literal["run_tools", END]:
        # 갈림길 1: 도구 요청이 없으면 답이 나온 것이니 끝냅니다.
        if len(state["messages"][-1].tool_calls) == 0:
            return END
        return "run_tools"

    def after_tools(state) -> Literal["call_llm", END]:
        # 갈림길 2 (멈춤 장치): 정해진 바퀴 수를 돌았으면 끝냅니다.
        if state["rounds"] >= max_rounds:
            return END
        return "call_llm"

    builder = StateGraph(AgentState)
    builder.add_node("call_llm", call_llm)
    builder.add_node("run_tools", run_tools)
    builder.add_edge(START, "call_llm")
    builder.add_conditional_edges("call_llm", after_llm)
    builder.add_conditional_edges("run_tools", after_tools)
    return builder.compile()


def ask_agent(graph, question):
    # 돌려주는 값: (최종 답, 도구 실행 기록 목록, 입력 토큰, 출력 토큰)  (ask_with_tools와 같은 모양)
    start = {
        "messages": [HumanMessage(question)],
        "steps": [],
        "in_tokens": 0,
        "out_tokens": 0,
        "rounds": 0,
        "total_calls": 0,
        "seen": {},
    }
    # recursion_limit은 최후의 안전망입니다. 진짜 멈춤은 위의 갈림길이 맡습니다.
    final = graph.invoke(start, config={"recursion_limit": 25})
    last = final["messages"][-1]

    if isinstance(last, AIMessage) and len(last.tool_calls) == 0:
        answer = get_message_text(last)
        if answer == "":
            answer = "답을 만들지 못했어요."
    else:
        answer = f"{final['rounds']}바퀴를 돌아도 끝나지 않아서 멈췄어요."

    return answer, final["steps"], final["in_tokens"], final["out_tokens"]


class ForeverLLM:
    # 일부러 도구를 계속 부탁하는 가짜 Claude (끝나지 않는 Agent 시험용)
    def __init__(self):
        self.count = 0

    def invoke(self, messages):
        self.count = self.count + 1
        call = {
            "name": "multiply",
            "args": {"a": self.count, "b": 2},
            "id": f"call_{self.count}",
            "type": "tool_call",
        }
        return AIMessage(
            content="",
            tool_calls=[call],
            usage_metadata={"input_tokens": 10, "output_tokens": 5, "total_tokens": 15},
        )


QUESTIONS = [
    "17 곱하기 23은 얼마야?",
    "'안녕 파이썬'은 몇 글자야?",
    "지금 몇 시야? 그리고 12 곱하기 12도 알려줘.",
    "오늘 기분이 어때?",
]

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
graph = build_agent_graph(make_tool_llm(llm))

print("[1] 진짜 Claude에게 질문하기")
for question in QUESTIONS:
    print(f"\n질문: {question}")
    try:
        answer, steps, in_tokens, out_tokens = ask_agent(graph, question)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    for step in steps:
        print(f" 도구 실행: {step['name']}({step['args']}) -> {step['result']}")
    print("답:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")

print("\n[2] 끝나지 않는 가짜 Claude (5바퀴에서 멈추는지)")
forever_graph = build_agent_graph(ForeverLLM())
answer, steps, in_tokens, out_tokens = ask_agent(forever_graph, "아무거나")
print("답:", answer)
print("도구 실행 횟수:", len(steps))

print("\n그림(Mermaid 글)")
print(graph.get_graph().draw_mermaid())