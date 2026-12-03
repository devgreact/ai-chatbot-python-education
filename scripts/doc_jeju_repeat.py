# 같은 질문을 3번 반복해서 답이 안정적인지 확인하기 (터미널 실습)

import getpass
import tomllib
import anthropic
from google.genai import errors
from langchain_anthropic import ChatAnthropic
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    answer_with_sources,
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
    format_sources,
    make_doc_llm,
)

QUESTION = "제주도는 배송비가 얼마인가요?"
REPEAT = 3

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)
doc_llm = make_doc_llm(llm)

email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

try:
    for turn in range(1, REPEAT + 1):
        result = answer_with_sources(gemini, supabase, doc_llm, QUESTION)
        print(f"\n[{turn}번째] 상태: {result['status']}")
        print(result["answer"])
        print(format_sources(result["sources"]))
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)