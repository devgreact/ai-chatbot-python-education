# Pydantic 양식(class) 기초 (터미널 실습, API 호출 없음)

from pydantic import BaseModel, ValidationError


class Review(BaseModel):
    sentiment: str
    score: int


review = Review(sentiment="긍정", score=4)
print("양식을 채운 결과:", review)
print("감정 칸:", review.sentiment)
print("점수 칸:", review.score)

print("\n[글자 '2'를 숫자 칸에 넣으면]")
review2 = Review(sentiment="부정", score="2")
print(review2.score, type(review2.score))

print("\n[숫자로 바꿀 수 없는 글자를 넣으면]")
try:
    Review(sentiment="중립", score="높음")
except ValidationError as e:
    print("검증 오류가 났어요. 틀린 칸의 수:", e.error_count())

print("\n[딕셔너리로 바꾸기]")
print(review.model_dump())