# 틀 → 모델 → 파서, 세 단계를 하나씩 실행해 보기 (터미널 실습)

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
parser = StrOutputParser()

inputs = {"role": "파이썬 선생님", "count": 2, "question": "리스트가 뭐야?"}

prompt_value = prompt.invoke(inputs)
print("1단계 (틀) 결과 종류:", type(prompt_value).__name__)
for message in prompt_value.to_messages():
    print("  ", type(message).__name__, ":", message.content)

response = llm.invoke(prompt_value)
print("\n2단계 (모델) 결과 종류:", type(response).__name__)

answer = parser.invoke(response)
print("\n3단계 (파서) 결과가 글(str)인가?", isinstance(answer, str))
print("답변:", answer)