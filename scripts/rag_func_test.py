# 함수로 정리한 문서 기반 답변을 확인하기 (터미널 실습)

import getpass
import tomllib
import anthropic
from google.genai import errors
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    answer_with_documents,
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
)

QUESTIONS = [
    "교환은 어떤 경우에 되나요?",
    "제주도는 배송비가 얼마인가요?",
    "주차장은 있나요?",
]

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
claude = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

try:
    for question in QUESTIONS:
        text, rows, input_tokens, output_tokens = answer_with_documents(
            gemini, supabase, claude, question
        )
        used = ", ".join(f"{row['source']} #{row['chunk']}" for row in rows)
        print(f"\n질문: {question}")
        print(f"[찾은 조각] {used}")
        print(f"[답변]\n{text}")
        print(f"(토큰: 입력 {input_tokens}, 출력 {output_tokens})")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)