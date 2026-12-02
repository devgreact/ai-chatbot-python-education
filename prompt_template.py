# PromptTemplate 연습 (Claude 호출 없이 틀만 확인)

from langchain_core.prompts import PromptTemplate

template = PromptTemplate.from_template(
    "{topic}에 대해 초등학생도 이해할 수 있게 {count}문장으로 설명해 줘."
)

print("틀의 종류:", type(template).__name__)
print("빈칸 이름:", template.input_variables)

text1 = template.format(topic="파이썬 리스트", count=2)
text2 = template.format(topic="딕셔너리", count=3)

print("\n[채운 결과 1]")
print(text1)
print("\n[채운 결과 2]")
print(text2)