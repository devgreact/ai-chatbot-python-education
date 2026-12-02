# 구조화된 답 받기: 첫 번째 실습 (터미널 실습)

import tomllib
from pydantic import BaseModel
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)


class Review(BaseModel):
    sentiment: str
    score: int


llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

structured_llm = llm.with_structured_output(Review)

text = "배송이 정말 빨랐고 포장도 꼼꼼했어요. 다만 색이 사진보다 조금 어두웠어요."
result = structured_llm.invoke(f"다음 상품 후기를 분석해 주세요.\n\n후기: {text}")

print("돌아온 것의 종류:", type(result).__name__)
print("전체:", result)
print("감정 칸:", result.sentiment)
print("점수 칸:", result.score)
print("점수에 1을 더하면:", result.score + 1)