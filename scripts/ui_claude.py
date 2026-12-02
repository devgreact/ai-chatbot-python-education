# Claude가 화면 주문서(Screen)를 쓰게 하기 (터미널 실습)

import json
import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from ui_blocks import Screen

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1500,
)
screen_llm = llm.with_structured_output(Screen, include_raw=True)

questions = [
    "이번 주 지출을 정리해 줘. 식비 5만 원, 교통비 2만 원, 커피 1만 원.",
    "파이썬을 처음 배우는 사람을 위한 3단계 학습 계획을 만들어 줘.",
    "안녕?",
]

for question in questions:
    print("\n==============================")
    print("질문:", question)

    try:
        result = screen_llm.invoke(
            "사용자의 요청에 맞는 화면을 블록으로 구성해 주세요. "
            "숫자 하나를 강조할 때는 metric, 항목 나열은 list, 항목별 비교는 table을 쓰세요. "
            "표의 각 행은 열 개수와 같은 길이로 만드세요.\n\n"
            f"요청: {question}"
        )
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    usage = result["raw"].usage_metadata
    print(f"입력 {usage['input_tokens']} Token, 출력 {usage['output_tokens']} Token")

    if result["parsing_error"] is not None:
        print("양식에 맞지 않는 주문서가 왔어요:", result["parsing_error"])
        continue

    screen = result["parsed"]
    print("화면 제목:", screen.title)
    print("블록 종류:", [block.type for block in screen.blocks])
    print(json.dumps(screen.model_dump(), ensure_ascii=False, indent=2))