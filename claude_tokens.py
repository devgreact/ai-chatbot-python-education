# 어림 비용(글자 수)과 실제 비용(Token) 비교 (터미널 실습)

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

    text = ""
    for block in response.content:
        if block.type == "text":
            text = text + block.text

    return text, response.usage.input_tokens, response.usage.output_tokens


questions = [
    "안녕, 내 이름은 지민이야. 한 문장으로 답해 줘.",
    "내가 좋아하는 색은 파란색이야. 한 문장으로 답해 줘.",
    "내 취미는 등산이야. 한 문장으로 답해 줘.",
    "지금까지 내가 말한 것을 한 문장으로 요약해 줘.",
    "내 이름이 뭐였지? 이름만 답해 줘.",
]

messages = []
turn = 0
total_estimate = 0
total_actual = 0

for question in questions:
    turn = turn + 1

    add_message(messages, "user", question)
    answer, in_tokens, out_tokens = ask(messages)
    add_message(messages, "assistant", answer)

    estimate = calculate_cost(len(question), len(answer))
    actual = calculate_cost(in_tokens, out_tokens)

    total_estimate = total_estimate + estimate
    total_actual = total_actual + actual

    print(f"{turn}번째: 어림 ${estimate:.8f} / 실제 ${actual:.8f}")

print(f"\n어림 합계: ${total_estimate:.8f}")
print(f"실제 합계: ${total_actual:.8f}")
print(f"실제는 어림의 {total_actual / total_estimate:.1f}배")