# 파서를 붙이면 Token 정보가 사라지는 것 확인 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from chatbot import calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 간결한 도우미입니다. 모든 답은 한 문장으로 합니다."),
    ("human", "{question}"),
])

chain_with_parser = prompt | llm | StrOutputParser()
chain_without_parser = prompt | llm

inputs = {"question": "파이썬 리스트가 뭔지 설명해 줘."}

result1 = chain_with_parser.invoke(inputs)
print("[파서가 있는 체인]")
print("돌려준 값이 글(str)인가?", isinstance(result1, str))
print("답변:", result1)

result2 = chain_without_parser.invoke(inputs)
print("\n[파서가 없는 체인]")
print("돌려준 값의 종류:", type(result2).__name__)
print("답변:", result2.text)

usage = result2.usage_metadata
in_tokens = usage["input_tokens"]
out_tokens = usage["output_tokens"]
print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token, 비용 ${calculate_cost(in_tokens, out_tokens):.8f}")