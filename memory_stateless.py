# 기록을 안 보낼 때와 보낼 때 비교 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

system_message = {
    "role": "system",
    "content": "당신은 간결한 도우미입니다. 모든 답은 한 문장으로 합니다.",
}

print("[1] 기록 없이 두 번째 질문만 보내기")
response1 = llm.invoke([
    system_message,
    {"role": "user", "content": "내 이름이 뭐라고 했지?"},
])
print("Claude:", response1.text)

print("\n[2] 첫 대화 기록과 함께 보내기")
history = [
    {"role": "user", "content": "안녕, 내 이름은 지민이야."},
    {"role": "assistant", "content": "안녕하세요, 지민 님!"},
    {"role": "user", "content": "내 이름이 뭐라고 했지?"},
]
response2 = llm.invoke([system_message] + history)
print("Claude:", response2.text)