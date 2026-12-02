# 규칙이 있을 때와 없을 때 비교 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

document = """그린 코딩 학원 안내
- 수업 시간: 평일 저녁 7시부터 9시 30분까지
- 휴무일: 일요일과 공휴일
- 수강료: 한 달에 20만 원
- 주차: 건물 주차장은 없고, 근처 공영주차장을 이용합니다."""

without_rule = """당신은 그린 코딩 학원의 안내 도우미입니다.
아래 [자료]를 보고 학원 질문에 답합니다. 답은 한두 문장으로 합니다.

[자료]
""" + document

with_rule = """당신은 그린 코딩 학원의 안내 도우미입니다.
규칙:
1. 아래 [자료]에 있는 내용만 근거로 답합니다.
2. 자료에 없는 내용은 추측하지 말고 "자료에 없어서 알 수 없어요."라고 답합니다.
3. 답은 한두 문장으로 합니다.

[자료]
""" + document

system_prompts = [without_rule, with_rule]
labels = ["규칙 없음", "규칙 있음"]
questions = ["환불 규정이 어떻게 돼요?", "원장님 성함이 뭐예요?"]

for index in range(len(system_prompts)):
    for question in questions:
        messages = []
        add_message(messages, "user", question)

        answer, in_tokens, out_tokens = ask_claude(client, messages, system_prompts[index])

        print("\n----------------------------------------")
        print(f"[{labels[index]}] 질문: {question}")
        print("답변:", answer)
        print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")