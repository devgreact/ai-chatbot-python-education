# 도구(함수)를 @tool로 만들고 직접 불러 보기 (API 호출 없음)

from langchain_core.tools import tool


@tool
def multiply(a: int, b: int) -> int:
    """두 정수를 곱합니다."""
    return a * b


@tool
def count_chars(text: str) -> int:
    """글자 수를 셉니다. 공백도 한 글자로 셉니다."""
    return len(text)


print("[도구의 이름표]")
print("이름:", multiply.name)
print("설명:", multiply.description)
print("받는 값:", multiply.args)

print("\n[직접 실행하기]")
print("17 x 23 =", multiply.invoke({"a": 17, "b": 23}))
print("글자 수:", count_chars.invoke({"text": "안녕 파이썬"}))

print("\n[잘못된 값을 주면]")
try:
    multiply.invoke({"a": "열", "b": 23})
except Exception as e:
    print("오류가 났어요:", type(e).__name__)