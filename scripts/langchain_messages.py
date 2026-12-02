# LangChain 메시지 종류와 대화 기록 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

messages = [
    SystemMessage(content="당신은 간결한 도우미입니다. 모든 답은 한 문장으로 합니다."),
    HumanMessage(content="내 이름은 지민이야."),
    AIMessage(content="안녕하세요, 지민 님!"),
    HumanMessage(content="내 이름이 뭐라고 했지?")
]

print("보낸 메시지 종류:", [type(message).__name__ for message in messages])

response = llm.invoke(messages)

print("답변:", response.text)
print("입력 Token:", response.usage_metadata["input_tokens"])
print("출력 Token:", response.usage_metadata["output_tokens"])