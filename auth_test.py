# 회원가입, 로그아웃, 로그인 (터미널 실습)

import tomllib
from supabase import create_client
from supabase_auth.errors import AuthApiError

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

email = "student1@example.com"
password = "test1234"

try:
    response = supabase.auth.sign_up({"email": email, "password": password})
    print("가입 성공:", response.user.email)
    print("사용자 id:", response.user.id)
    print("로그인 상태 정보가 있나요?", response.session is not None)
except AuthApiError as e:
    print("가입 실패:", e)

supabase.auth.sign_out()
print("로그아웃했어요.")

try:
    response = supabase.auth.sign_in_with_password({"email": email, "password": password})
    print("로그인 성공:", response.user.email)
    print("같은 사용자 id인가요?", response.user.id)
except AuthApiError as e:
    print("로그인 실패:", e)