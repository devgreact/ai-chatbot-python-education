# 기록 제한을 적용한 대화: 입력 Token이 늘지 않는 것 확인 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import add_message, ask_chain, calculate_cost, limit_messages, personas, build_system_prompt

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

system_prompt = build_system_prompt(personas["간결한 도우미"])

questions = [
    "파이썬 리스트가 뭐야?",
    "딕셔너리는 뭐야?",
    "튜플은 뭐야?",
    "집합(set)은 뭐야?",
    "for문은 뭐야?",
    "함수는 뭐야?",
    "클래스는 뭐야?",
    "모듈은 뭐야?",
]

max_pairs = 2
messages = []
total_input = 0
total_cost = 0
turn = 0

print(f"최근 {max_pairs}쌍만 보냅니다.")
print("번호 | 전체 기록 | 보낸 메시지 수 | 입력 Token")

for question in questions:
    turn = turn + 1
    add_message(messages, "user", question)

    to_send = limit_messages(messages, max_pairs)

    try:
        answer, in_tokens, out_tokens = ask_chain(llm, to_send, system_prompt)
    except anthropic.APIError as e:
        print("오류가 발생했어요:", e)
        break

    print(f"{turn} | {len(messages)} | {len(to_send)} | {in_tokens}")

    add_message(messages, "assistant", answer)

    total_input = total_input + in_tokens
    total_cost = total_cost + calculate_cost(in_tokens, out_tokens)

print(f"\n입력 Token 합계: {total_input}")
print(f"누적 비용: ${total_cost:.8f}")
print(f"화면(기록)에 남아 있는 메시지 수: {len(messages)}")