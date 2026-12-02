# chatbot.py의 후기 분석 함수 테스트 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import analyze_review, make_review_llm

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
review_llm = make_review_llm(llm)

texts = [
    "배송이 정말 빨랐고 포장도 꼼꼼했어요. 다만 색이 사진보다 조금 어두웠어요.",
    "일주일 만에 고장 났어요. 고객센터도 연결이 안 됩니다.",
    "",
]

total_in = 0
total_out = 0

for text in texts:
    try:
        review, in_tokens, out_tokens, message = analyze_review(review_llm, text)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    total_in = total_in + in_tokens
    total_out = total_out + out_tokens

    print("\n후기:", repr(text))
    if review is None:
        print("분석하지 못했어요:", message)
    else:
        print(f"{review.sentiment} / {review.score}점 / 좋은 점 {len(review.good_points)}개, 아쉬운 점 {len(review.bad_points)}개")

print(f"\n합계: 입력 {total_in} Token, 출력 {total_out} Token")