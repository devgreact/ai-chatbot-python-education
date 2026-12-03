# LangGraph 워크플로: 요약 -> 번역 (노드 안에서 Claude를 부릅니다)
# 실행: python -m scripts.graph_claude

import operator
import tomllib
from typing import Annotated, TypedDict

import anthropic
from langgraph.graph import END, START, StateGraph

from chatbot import ask_claude

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

claude = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

SUMMARY_PROMPT = "다음 글을 한국어 한두 문장으로 요약합니다. 요약문만 출력합니다."
TRANSLATE_PROMPT = "다음 한국어 글을 자연스러운 영어로 번역합니다. 번역문만 출력합니다."


class State(TypedDict):
    text: str                             # 처음 글 (덮어쓰기)
    summary: str                          # 요약 (덮어쓰기)
    english: str                          # 영어 번역 (덮어쓰기)
    usage: Annotated[list, operator.add]  # 토큰 기록 (쌓기)


def summarize(state):
    print(" [노드 summarize] 받은 글 글자 수:", len(state["text"]))
    messages = [{"role": "user", "content": state["text"]}]
    answer, tokens_in, tokens_out = ask_claude(claude, messages, SUMMARY_PROMPT)
    record = {"node": "summarize", "input": tokens_in, "output": tokens_out}
    return {"summary": answer, "usage": [record]}


def translate(state):
    print(" [노드 translate] 받은 요약:", state["summary"])
    messages = [{"role": "user", "content": state["summary"]}]
    answer, tokens_in, tokens_out = ask_claude(claude, messages, TRANSLATE_PROMPT)
    record = {"node": "translate", "input": tokens_in, "output": tokens_out}
    return {"english": answer, "usage": [record]}


builder = StateGraph(State)
builder.add_node("summarize", summarize)
builder.add_node("translate", translate)
builder.add_edge(START, "summarize")
builder.add_edge("summarize", "translate")
builder.add_edge("translate", END)
graph = builder.compile()

SAMPLE_TEXT = (
    "그린몰은 주문 후 평일 기준 2~3일 안에 상품을 배송합니다. "
    "결제가 끝난 주문은 상품 준비 단계로 넘어가며, 이 단계에서는 주문을 취소할 수 있습니다. "
    "배송이 시작된 뒤에는 취소할 수 없고, 상품을 받은 날부터 7일 안에 교환이나 반품을 신청할 수 있습니다."
)

result = graph.invoke({"text": SAMPLE_TEXT, "summary": "", "english": "", "usage": []})

print("\n요약:", result["summary"])
print("영어:", result["english"])
print("\n토큰 기록:")
for record in result["usage"]:
    print(" ", record)
total_in = sum(record["input"] for record in result["usage"])
total_out = sum(record["output"] for record in result["usage"])
print(f"합계: 입력 {total_in}, 출력 {total_out}")