# Claude에게 도구를 보여 주고, 쪽지(tool_calls)가 오는지 보기 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)


@tool
def multiply(a: int, b: int) -> int:
    """두 정수를 곱합니다."""
    return a * b


@tool
def count_chars(text: str) -> int:
    """글자 수를 셉니다. 공백도 한 글자로 셉니다."""
    return len(text)


llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
llm_with_tools = llm.bind_tools([multiply, count_chars])

questions = [
    "17 곱하기 23은 얼마야?",
    "'안녕 파이썬'은 몇 글자야?",
    "오늘 기분이 어때?",
]

for question in questions:
    print("\n==============================")
    print("질문:", question)

    try:
        answer = llm_with_tools.invoke(question)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    print("글로 한 답:", repr(answer.content))
    print("쪽지 개수:", len(answer.tool_calls))
    for call in answer.tool_calls:
        print(" - 도구:", call["name"], "/ 값:", call["args"], "/ 번호:", call["id"])