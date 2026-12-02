# db_ 함수 세 개 테스트 (터미널 실습)

import tomllib
from supabase import create_client
from chatbot import db_save_message, db_load_messages, db_delete_room

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

room = "func-test"

db_save_message(supabase, room, "user", "함수로 저장한 질문")
db_save_message(supabase, room, "assistant", "함수로 저장한 답")

messages = db_load_messages(supabase, room)
print("불러온 메시지 수:", len(messages))
print(messages)

deleted = db_delete_room(supabase, room)
print("지운 메시지 수:", deleted)

print("지운 뒤 메시지 수:", len(db_load_messages(supabase, room)))