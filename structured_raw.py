# Token 확인과 양식에 안 맞는 답 다루기 (터미널 실습)

import tomllib
from typing import Literal
import anthropic
from pydantic import BaseModel, Field, ValidationError
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)


class Review(BaseModel):
    """상품 후기 분석 결과"""

    sentiment: Literal["긍정", "부정", "중립"] = Field(description="후기 전체의 감정")
    score: int = Field(description="만족도 점수. 1(매우 불만)부터 5(매우 만족)까지", ge=1, le=5)
    good_points: list[str] = Field(description="후기에서 좋다고 한 점들. 없으면 빈 목록")
    bad_points: list[str] = Field(description="후기에서 아쉽다고 한 점들. 없으면 빈 목록")


llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
raw_llm = llm.with_structured_output(Review, include_raw=True)


def analyze_review(text):
    # 돌려주는 값: (분석 결과 또는 None, 입력 Token, 출력 Token, 안내 글)
    if text.strip() == "":
        return None, 0, 0, "후기가 비어 있어요."

    try:
        result = raw_llm.invoke(f"다음 상품 후기를 분석해 주세요.\n\n후기: {text}")
    except anthropic.APIError as e:
        return None, 0, 0, f"Claude 호출 중 오류가 났어요: {e}"

    usage = result["raw"].usage_metadata
    in_tokens = usage["input_tokens"]
    out_tokens = usage["output_tokens"]

    if result["parsing_error"] is not None:
        return None, in_tokens, out_tokens, f"양식에 맞지 않는 답이 왔어요: {result['parsing_error']}"

    return result["parsed"], in_tokens, out_tokens, ""


print("[1] 정상 분석")
review, in_tokens, out_tokens, message = analyze_review("배송이 빠르고 포장이 좋아요. 가격이 조금 비싸요.")
print("결과:", review)
print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
print("안내 글:", repr(message))

print("\n[2] 빈 후기")
review, in_tokens, out_tokens, message = analyze_review("   ")
print("결과:", review)
print("안내 글:", message)

print("\n[3] 양식에 안 맞는 값이 들어오면 (직접 만든 값으로 시험)")
try:
    Review.model_validate({"sentiment": "좋음", "score": 9, "good_points": [], "bad_points": []})
except ValidationError as e:
    print("틀린 칸의 수:", e.error_count())
    for error in e.errors():
        print(" -", error["loc"], ":", error["msg"])