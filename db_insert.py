# Supabase에 메시지 저장하기 (터미널 실습)

import tomllib
from supabase import create_client

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

new_row = {"room": "py-test", "role": "user", "content": "파이썬에서 저장한 첫 메시지"}
response = supabase.table("messages").insert(new_row).execute()

saved = response.data[0]
print("저장한 행:", saved)
print("자동으로 붙은 id:", saved["id"])
print("created_at도 자동으로 붙었나요?", "created_at" in saved)

rows = [
    {"room": "py-test", "role": "assistant", "content": "두 번째 메시지"},
    {"room": "py-test", "role": "user", "content": "세 번째 메시지"},
]
response2 = supabase.table("messages").insert(rows).execute()

print("한꺼번에 저장한 행의 수:", len(response2.data))