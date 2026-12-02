# db_ 함수와 auth_ 함수 테스트 (터미널 실습)

import tomllib
from supabase import create_client
from chatbot import (
    auth_sign_in,
    auth_sign_out,
    db_delete_room,
    db_load_messages,
    db_save_message,
)

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

user_id = auth_sign_in(supabase, "student1@example.com", "test1234")
print("로그인한 사용자 id:", user_id)

room = "func-test"

db_save_message(supabase, user_id, room, "user", "함수로 저장한 질문")
db_save_message(supabase, user_id, room, "assistant", "함수로 저장한 답")

messages = db_load_messages(supabase, room)
print("불러온 메시지 수:", len(messages))
print(messages)

deleted = db_delete_room(supabase, room)
print("지운 메시지 수:", deleted)

print("지운 뒤 메시지 수:", len(db_load_messages(supabase, room)))

auth_sign_out(supabase)
print("로그아웃 뒤 조회:", len(db_load_messages(supabase, room)))