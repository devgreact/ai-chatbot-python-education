# Claude와 스트리밍으로 대화하기 + 오류 처리 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude_stream, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

messages = []
total_cost = 0

print("스트리밍 챗봇입니다. 끝내려면 '종료'를 입력하세요.")

while True:
    question = input("\n나: ").strip()
    
    if question == "종료":
        break
    
    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요")
        continue

    add_message(messages, "user", question)

    usage = {}
    full_text = ""

    print("Claude: ", end="")

    try:
        for piece in ask_claude_stream(client, messages, usage=usage):
            print(piece, end="", flush=True)
            full_text = full_text + piece
    except anthropic.APIError as e:
        messages.pop()
        print("\n오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    print()

    if full_text == "":
        messages.pop()
        print("답이 비어 있어요. 방금 질문은 취소됩니다.")
        continue

    add_message(messages, "assistant", full_text)

    cost = calculate_cost(usage["input_tokens"], usage["output_tokens"])
    total_cost = total_cost + cost

    print(f"이번 호출: 입력 {usage['input_tokens']} Token, 출력 {usage['output_tokens']} Token, 비용 ${cost:.8f}")
    print(F"누적 비용: ${total_cost:.8f}")

print(f"\n대화를 마칩니다. 쌓인 메시지 개수: {len(messages)}")