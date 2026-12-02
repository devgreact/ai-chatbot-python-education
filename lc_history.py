# 체인에 대화 기록 넣기 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from chatbot import add_message

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "{system_prompt}"),
    MessagesPlaceholder("history"),
])

chain = prompt | llm | StrOutputParser()

system_prompt = "당신은 간결한 도우미입니다. 모든 답은 두 문장 이내로 합니다."
messages = []

print("체인 챗봇입니다. 끝내려면 '종료'를 입력하세요.")

while True:
    question = input("\n나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    add_message(messages, "user", question)

    try:
        answer = chain.invoke({"system_prompt": system_prompt, "history": messages})
    except anthropic.APIError as e:
        messages.pop()
        print("오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    add_message(messages, "assistant", answer)
    print("Claude:", answer)

print(f"\n대화를 마칩니다. 쌓인 메시지 개수: {len(messages)}")