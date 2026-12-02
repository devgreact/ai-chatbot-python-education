# chatbot.py의 주문서 함수 테스트 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import generate_screen, make_screen_llm

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1500,
)
screen_llm = make_screen_llm(llm)

requests = [
    "다음 주 운동 계획을 요일별 표로 만들어 줘. 월·수·금만 운동해.",
    "   ",
]

for request in requests:
    print("\n요청:", repr(request))

    try:
        screen, in_tokens, out_tokens, message = generate_screen(screen_llm, request)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    if screen is None:
        print("만들지 못했어요:", message)
    else:
        print("화면 제목:", screen.title)
        print("블록 종류:", [block.type for block in screen.blocks])
        print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")