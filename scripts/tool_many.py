# Claude에게 도구 5개를 보여 주고, 한 번에 쪽지가 몇 장 오는지 보기 (터미널 실습)
import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import make_tool_llm

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
tool_llm = make_tool_llm(llm)

questions = [
    "17 곱하기 23과 '안녕 파이썬'의 글자 수를 알려 줘.",
    "지금 몇 시야?",
    "10을 4로 나누면 얼마야?",
    "(17 + 3) × 5는 얼마야?",
]

for question in questions:
    print("\n==============================")
    print("질문:", question)

    try:
        answer = tool_llm.invoke(question)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    print("쪽지 개수:", len(answer.tool_calls))
    for call in answer.tool_calls:
        print(" - 도구:", call["name"], "/ 값:", call["args"])