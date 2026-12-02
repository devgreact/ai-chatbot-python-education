# Supabase 첫 연결: messages 표 조회 (터미널 실습)

import tomllib
from supabase import create_client

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

response = supabase.table("messages").select("*").execute()

print("가져온 행의 수:", len(response.data))
print("가져온 데이터:", response.data)