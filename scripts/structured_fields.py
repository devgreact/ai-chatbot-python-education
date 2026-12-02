# 양식 다듬기: 설명, 목록, 정해진 값 (터미널 실습)

import json
import tomllib
from typing import Literal
from pydantic import BaseModel, Field
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)


class Review(BaseModel):
    """상품 후기 분석 결과"""

    sentiment: Literal["긍정", "부정", "중립"] = Field(description="후기 전체의 감정")
    score: int = Field(description="만족도 점수. 1(매우 불만)부터 5(매우 만족)까지", ge=1, le=5)
    good_points: list[str] = Field(description="후기에서 좋다고 한 점들. 없으면 빈 목록")
    bad_points: list[str] = Field(description="후기에서 아쉽다고 한 점들. 없으면 빈 목록")


print("[Claude가 받는 양식]")
print(json.dumps(Review.model_json_schema(), ensure_ascii=False, indent=2))

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
structured_llm = llm.with_structured_output(Review)

texts = [
    "배송이 정말 빨랐고 포장도 꼼꼼했어요. 다만 색이 사진보다 조금 어두웠어요.",
    "일주일 만에 고장 났어요. 고객센터도 연결이 안 됩니다.",
    "그냥 평범해요.",
]

for text in texts:
    result = structured_llm.invoke(f"다음 상품 후기를 분석해 주세요.\n\n후기: {text}")
    print("\n후기:", text)
    print("감정:", result.sentiment, "/ 점수:", result.score)
    print("좋은 점:", result.good_points)
    print("아쉬운 점:", result.bad_points)
    print("좋은 점 개수:", len(result.good_points))