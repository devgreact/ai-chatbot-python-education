# 새 대화: 현재 방의 기록 지우기 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import add_message, ask_chain, get_history, personas, build_system_prompt

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

histories = {}

system_prompt = build_system_prompt(personas["간결한 도우미"])
session_id = "방1"

print("대화방 챗봇입니다.")
print("명령: /새대화 (현재 방 기록 지우기), /방이름 (방 옮기기), 종료")

while True:
    question = input(f"\n[{session_id}] 나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    if question == "/새대화":
        count = len(get_history(histories, session_id))
        histories[session_id] = []
        print(f"'{session_id}' 방의 기록을 지웠어요. (지운 메시지 {count}개)")
        continue

    if question.startswith("/"):
        new_id = question[1:].strip()
        if new_id == "":
            print("방 이름이 비어 있어요. 예: /방2")
            continue
        session_id = new_id
        count = len(get_history(histories, session_id))
        print(f"'{session_id}' 방으로 이동했어요. (쌓인 메시지 {count}개)")
        continue

    messages = get_history(histories, session_id)
    add_message(messages, "user", question)

    try:
        answer, in_tokens, out_tokens = ask_chain(llm, messages, system_prompt)
    except anthropic.APIError as e:
        messages.pop()
        print("오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    add_message(messages, "assistant", answer)
    print("Claude:", answer)
    print(f"(입력 {in_tokens} Token, 출력 {out_tokens} Token)")

print("\n대화방별 쌓인 메시지 개수:")
for room in histories:
    print(f"  {room}: {len(histories[room])}개")