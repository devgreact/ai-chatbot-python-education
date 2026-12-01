# 자료가 길어질수록 입력 Token과 비용이 늘어나는 것 확인 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude, build_system_prompt, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

document = """그린 코딩 학원 안내
- 수업 시간: 평일 저녁 7시부터 9시 30분까지
- 휴무일: 일요일과 공휴일
- 수강료: 한 달에 20만 원
- 주차: 건물 주차장은 없고, 근처 공영주차장을 이용합니다.
"""

question = "수강료가 얼마예요? 숫자만 답해 줘."
repeat_counts = [1, 20, 100]

for count in repeat_counts:
    reference = document * count
    system_prompt = build_system_prompt("당신은 학원 안내 도우미입니다.", "", reference)

    messages = []
    add_message(messages, "user", question)

    answer, in_tokens, out_tokens = ask_claude(client, messages, system_prompt)
    cost = calculate_cost(in_tokens, out_tokens)

    print(f"\n자료 {count}번 반복 (글자 수 {len(reference)})")
    print("답변:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
    print(f"1번 호출 비용 ${cost:.8f} / 1000번 호출 비용 ${cost * 1000:.4f}")