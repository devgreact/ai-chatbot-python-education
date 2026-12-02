# LCEL: 틀 | 모델 | 파서 를 이어 붙인 체인 (터미널 실습)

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

chain = prompt | llm | parser

print("체인 종류:", type(chain).__name__)

inputs_list = [
    {"role": "파이썬 선생님", "count": 2, "question": "리스트가 뭐야?"},
    {"role": "영어 선생님", "count": 1, "question": "library는 무슨 뜻이야?"},
]

for inputs in inputs_list:
    answer = chain.invoke(inputs)

    print("\n----------------------------------------")
    print("입력:", inputs)
    print("답변:", answer)