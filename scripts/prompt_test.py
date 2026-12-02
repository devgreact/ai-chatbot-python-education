# system 프롬프트에 따라 답이 달라지는 것 확인 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

teacher_prompt = """당신은 파이썬을 처음 배우는 초등학생을 가르치는 친절한 선생님입니다.
규칙:
1. 답은 최대 세 문장으로 합니다.
2. 어려운 용어에는 일상 속 비유를 하나 들어 설명합니다.
3. 마지막 문장은 학생에게 하는 질문으로 끝냅니다."""

system_prompts = ["", teacher_prompt]
question = "리스트가 뭐야?"

for system_prompt in system_prompts:
    messages = []
    add_message(messages, "user", question)

    answer, in_tokens, out_tokens = ask_claude(client, messages, system_prompt)

    if system_prompt == "":
        label = "system 없음"
    else:
        label = "system 있음"

    print("\n----------------------------------------")
    print(f"[{label}] 질문: {question}")
    print("답변:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")