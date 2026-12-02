# Supabase에서 한 방의 메시지 지우기 (터미널 실습)

import tomllib
from supabase import create_client

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

response = supabase.table("messages").delete().eq("room", "py-test").execute()
print("지운 행의 수:", len(response.data))

response = supabase.table("messages").select("*").eq("room", "py-test").execute()
print("지운 뒤 py-test 방의 행의 수:", len(response.data))