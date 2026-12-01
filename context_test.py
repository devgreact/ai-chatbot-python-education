# 컨텍스트에 날짜를 넣었을 때 달라지는 답 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude, get_now_text

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

question = "오늘 날짜가 며칠이야? 날짜만 한 줄로 답해 줘."

system_prompts = ["", "현재 시각은 " + get_now_text() + "입니다."]
labels = ["컨텍스트 없음", "시각을 넣어 줌"]

for index in range(len(system_prompts)):
    messages = []
    add_message(messages, "user", question)

    answer, in_tokens, out_tokens = ask_claude(client, messages, system_prompts[index])

    print("\n----------------------------------------")
    print(f"[{labels[index]}] 질문: {question}")
    print("답변:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")