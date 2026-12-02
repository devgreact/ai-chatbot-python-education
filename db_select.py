# Supabase에서 대화 기록 불러오기 (터미널 실습)

import tomllib
from supabase import create_client

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

print("[1] py-test 방의 기록 (오래된 순서)")
response = (
    supabase.table("messages")
    .select("role, content")
    .eq("room", "py-test")
    .order("id")
    .execute()
)
for row in response.data:
    print(row["role"], ":", row["content"])

print("\n[2] py-test 방의 최근 2개")
response = (
    supabase.table("messages")
    .select("role, content")
    .eq("room", "py-test")
    .order("id", desc=True)
    .limit(2)
    .execute()
)
recent = response.data

print("가져온 순서 (최근이 먼저):")
for row in recent:
    print("  ", row["content"])

recent.reverse()

print("뒤집은 순서 (오래된 것이 먼저):")
for row in recent:
    print("  ", row["content"])

print("\n[3] 방1의 기록 (SQL로 만든 데이터)")
response = (
    supabase.table("messages")
    .select("role, content")
    .eq("room", "방1")
    .order("id")
    .execute()
)
messages = response.data

print("방1 메시지 수:", len(messages))
for row in messages:
    print(row["role"], ":", row["content"])

print("\n첫 메시지의 모양:", messages[0])