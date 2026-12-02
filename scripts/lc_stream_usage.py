# 스트리밍하면서 Token 사용량 얻기 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from chatbot import calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 간결한 도우미입니다. 모든 답은 두 문장으로 합니다."),
    ("human", "{question}"),
])

chain = prompt | llm

full = None

for chunk in chain.stream({"question": "파이썬 튜플이 뭐야?"}):
    print(chunk.text, end="", flush=True)

    if full is None:
        full = chunk
    else:
        full = full + chunk

print()

usage = full.usage_metadata
in_tokens = usage["input_tokens"]
out_tokens = usage["output_tokens"]

print("이어 붙인 전체 글이 위 답변과 같은가?", len(full.text) > 0)
print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token, 비용 ${calculate_cost(in_tokens, out_tokens):.8f}")