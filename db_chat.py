# 로그인하는 터미널 챗봇 (대화 기록을 Supabase에 저장, 사용자별로 분리)

import sys
import tomllib
import anthropic
from postgrest.exceptions import APIError
from langchain_anthropic import ChatAnthropic
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    add_message,
    ask_chain,
    auth_sign_in,
    auth_sign_out,
    auth_sign_up,
    build_system_prompt,
    db_delete_room,
    db_load_messages,
    db_save_message,
    limit_messages,
    personas,
)

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

system_prompt = build_system_prompt(personas["간결한 도우미"])

print("1. 로그인  2. 회원가입")
choice = input("선택 (1 또는 2): ").strip()
email = input("이메일: ").strip()
password = input("비밀번호 (6자 이상): ").strip()

try:
    if choice == "2":
        user_id = auth_sign_up(supabase, email, password)
    else:
        user_id = auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인(가입)에 실패했어요:", e)
    sys.exit()

print("로그인했어요:", email)

room = input("대화방 이름 (그냥 엔터를 치면 방1): ").strip()
if room == "":
    room = "방1"

try:
    messages = db_load_messages(supabase, room)
except APIError as e:
    print("기록을 불러오지 못했어요:", e)
    sys.exit()

print(f"'{room}' 방에서 이전 대화 {len(messages)}개를 불러왔어요.")
for message in messages[-2:]:
    print("  (이전)", message["role"], ":", message["content"])

print("끝내려면 '종료', 이 방의 기록을 지우려면 '/새대화'를 입력하세요.")

while True:
    question = input(f"\n[{room}] 나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    if question == "/새대화":
        try:
            deleted = db_delete_room(supabase, room)
        except APIError as e:
            print("기록을 지우지 못했어요:", e)
            continue
        messages = []
        print(f"'{room}' 방의 기록 {deleted}개를 지웠어요. 새 대화를 시작합니다.")
        continue

    add_message(messages, "user", question)
    to_send = limit_messages(messages, 5)

    try:
        answer, in_tokens, out_tokens = ask_chain(llm, to_send, system_prompt)
    except anthropic.APIError as e:
        messages.pop()
        print("오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    add_message(messages, "assistant", answer)
    print("Claude:", answer)
    print(f"(보낸 메시지 {len(to_send)}개, 입력 {in_tokens} Token, 출력 {out_tokens} Token)")

    try:
        db_save_message(supabase, user_id, room, "user", question)
        db_save_message(supabase, user_id, room, "assistant", answer)
    except APIError as e:
        print("(경고) DB 저장에 실패했어요. 이 대화는 다음에 불러오지 못할 수 있어요:", e)

auth_sign_out(supabase)
print(f"\n로그아웃하고 마칩니다. 이 방의 메시지 개수: {len(messages)}")