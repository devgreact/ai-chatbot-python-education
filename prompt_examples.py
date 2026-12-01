# 규칙만 vs 규칙 + 예시 비교 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

rule_only = """당신은 영어 단어 선생님입니다.
사용자가 영어 단어를 말하면 아래 세 줄 형식으로만 답합니다.
뜻: (한국어 뜻)
예문: (영어 예문 한 개)
번역: (예문의 한국어 번역)"""

rule_with_example = """당신은 영어 단어 선생님입니다.
사용자가 영어 단어를 말하면 아래 세 줄 형식으로만 답합니다.
뜻: (한국어 뜻)
예문: (영어 예문 한 개)
번역: (예문의 한국어 번역)

예시:
사용자: apple
답변:
뜻: 사과
예문: I eat an apple every morning.
번역: 나는 매일 아침 사과를 먹는다."""

system_prompts = [rule_only, rule_with_example]
labels = ["규칙만", "규칙 + 예시"]
words = ["library", "borrow"]

for index in range(len(system_prompts)):
    for word in words:
        messages = []
        add_message(messages, "user", word)

        answer, in_tokens, out_tokens = ask_claude(client, messages, system_prompts[index])

        print("\n----------------------------------------")
        print(f"[{labels[index]}] 단어: {word}")
        print(answer)
        print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")