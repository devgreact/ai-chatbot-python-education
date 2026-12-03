# chatbot.py의 여러 바퀴 함수 테스트 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import ask_with_tools, make_tool_llm

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
tool_llm = make_tool_llm(llm)

questions = [
    "(17 + 3) × 5는 얼마야?",
    "10을 4로 나눈 값과, 1을 0으로 나눈 값을 둘 다 알려 줘.",
    "오늘 기분이 어때?",
]

for question in questions:
    print("\n질문:", question)

    try:
        answer, steps, in_tokens, out_tokens = ask_with_tools(tool_llm, question)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    for step in steps:
        mark = "성공" if step["ok"] else "실패"
        print(f" 바퀴 {step['round']}: {step['name']}({step['args']}) -> {step['result']} [{mark}]")
    print("답:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")