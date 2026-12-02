# 체인 스트리밍: 파서가 있을 때와 없을 때 비교 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 {role}입니다. 모든 답은 {count}문장으로 합니다."),
    ("human", "{question}"),
])

inputs = {"role": "파이썬 선생님", "count": 2, "question": "딕셔너리가 뭐야?"}

chain_with_parser = prompt | llm | StrOutputParser()
chain_without_parser = prompt | llm

print("[파서가 있는 체인]")
first_type = ""
for chunk in chain_with_parser.stream(inputs):
    if first_type == "":
        first_type = type(chunk).__name__
    print(chunk, end="", flush=True)
print()
print("조각 종류:", first_type)

print("\n[파서가 없는 체인]")
first_type = ""
for chunk in chain_without_parser.stream(inputs):
    if first_type == "":
        first_type = type(chunk).__name__
    print(chunk.text, end="", flush=True)
print()
print("조각 종류:", first_type)