# LangChain 스트리밍 연습 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

chunk_count = 0
first_type = ""

for chunk in llm.stream("파이썬 리스트를 세 문장으로 설명해 줘."):
    if chunk_count == 0:
        first_type = type(chunk).__name__

    chunk_count = chunk_count + 1
    print(chunk.text, end="", flush=True)

print()
print("조각 종류:", first_type)
print("조각 개수:", chunk_count)