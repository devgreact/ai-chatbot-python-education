# ask_chain_stream으로 이어서 대화하기 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import add_message, ask_chain_stream, calculate_cost, personas, build_system_prompt

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

system_prompt = build_system_prompt(personas["간결한 도우미"])

messages = []
total_cost = 0

print("스트리밍 체인 챗봇입니다. 끝내려면 '종료'를 입력하세요.")

while True:
    question = input("\n나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    add_message(messages, "user", question)

    usage = {}
    answer = ""

    try:
        print("Claude: ", end="", flush=True)
        for text in ask_chain_stream(llm, messages, system_prompt, usage=usage):
            print(text, end="", flush=True)
            answer = answer + text
        print()
    except anthropic.APIError as e:
        messages.pop()
        print("\n오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    add_message(messages, "assistant", answer)

    cost = calculate_cost(usage["input_tokens"], usage["output_tokens"])
    total_cost = total_cost + cost

    print(f"이번 호출: 입력 {usage['input_tokens']} Token, 출력 {usage['output_tokens']} Token, 비용 ${cost:.8f}")
    print(f"누적 비용: ${total_cost:.8f}")

print(f"\n대화를 마칩니다. 쌓인 메시지 개수: {len(messages)}")