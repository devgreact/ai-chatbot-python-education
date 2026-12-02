# Claude와 이어서 대화하기 + 실제 Token 비용 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])


def ask(messages):
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1000,
        messages=messages,
    )

    # content에는 생각 블록 등이 섞일 수 있으므로 글(text) 블록만 이어 붙입니다.
    text = ""
    for block in response.content:
        if block.type == "text":
            text = text + block.text

    return text, response.usage.input_tokens, response.usage.output_tokens


messages = []
total_input = 0
total_output = 0
total_cost = 0

print("Claude와 대화합니다. 끝내려면 '종료'를 입력하세요.")

while True:
    question = input("\n나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    add_message(messages, "user", question)

    try:
        answer, in_tokens, out_tokens = ask(messages)
    except anthropic.APIError as e:
        messages.pop()
        print("오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    add_message(messages, "assistant", answer)

    cost = calculate_cost(in_tokens, out_tokens)
    total_input = total_input + in_tokens
    total_output = total_output + out_tokens
    total_cost = total_cost + cost

    print("Claude:", answer)
    print(f"이번 호출: 입력 {in_tokens} Token, 출력 {out_tokens} Token, 비용 ${cost:.8f}")
    print(f"누적 비용: ${total_cost:.8f}")

print("\n----- 대화 종료 -----")
print(f"쌓인 메시지 개수: {len(messages)}")
print(f"총 입력 Token: {total_input}")
print(f"총 출력 Token: {total_output}")
print(f"총 비용: ${total_cost:.8f}")