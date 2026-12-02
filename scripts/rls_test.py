# 사용자별 정책(RLS) 확인: 로그인 안 한 사람, 사용자 1, 사용자 2 (터미널 실습)

import tomllib
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthApiError

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

url = secrets["SUPABASE_URL"]
key = secrets["SUPABASE_PUBLISHABLE_KEY"]


def login_or_signup(email, password):
    client = create_client(url, key)
    try:
        response = client.auth.sign_in_with_password({"email": email, "password": password})
    except AuthApiError:
        response = client.auth.sign_up({"email": email, "password": password})
    return client, response.user.id


anon = create_client(url, key)
client1, id1 = login_or_signup("student1@example.com", "test1234")
client2, id2 = login_or_signup("student2@example.com", "test1234")

print("사용자 1 id:", id1)
print("사용자 2 id:", id2)
print("두 id가 다른가요?", id1 != id2)

print("\n[1] 로그인하지 않은 사람이 messages 조회")
response = anon.table("messages").select("*").execute()
print("보이는 행의 수:", len(response.data))

print("\n[2] 사용자 1이 자기 id로 저장")
row = {"room": "rls-test", "role": "user", "content": "사용자 1의 비밀 메시지", "user_id": id1}
response = client1.table("messages").insert(row).execute()
print("저장한 행의 수:", len(response.data))

print("\n[3] 사용자 2가 messages 조회")
response = client2.table("messages").select("*").execute()
print("보이는 행의 수:", len(response.data))

print("\n[4] 사용자 2가 사용자 1의 id로 저장 시도")
fake = {"room": "rls-test", "role": "user", "content": "남의 이름으로 저장", "user_id": id1}
try:
    client2.table("messages").insert(fake).execute()
    print("저장됐어요. (정책이 잘못되었어요)")
except APIError as e:
    print("막혔어요:", e.message)

print("\n[5] 사용자 2가 rls-test 방 삭제 시도")
response = client2.table("messages").delete().eq("room", "rls-test").execute()
print("지운 행의 수:", len(response.data))

print("\n[6] 사용자 1이 자기 메시지 조회 후 삭제")
response = client1.table("messages").select("content").execute()
print("보이는 행의 수:", len(response.data))
response = client1.table("messages").delete().eq("room", "rls-test").execute()
print("지운 행의 수:", len(response.data))