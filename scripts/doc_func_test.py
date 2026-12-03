# 출처와 검색 실패 처리를 합친 함수를 확인하기 (터미널 실습)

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

QUESTIONS = [
    "교환은 어떤 경우에 되나요?",
    "제주도는 배송비가 얼마인가요?",
    "주차장은 있나요?",
    "오늘 서울 날씨는 어때요?",
]


def show(question, result):
    print(f"\n질문: {question}")
    print(f"[상태] {result['status']}")
    print(f"[답변] {result['answer']}")
    sources_text = format_sources(result["sources"])
    if sources_text != "":
        print(sources_text)
    print(f"(토큰: 입력 {result['input_tokens']}, 출력 {result['output_tokens']})")


with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)
doc_llm = make_doc_llm(llm)

try:
    # 1. 로그인 전: 검색 결과가 없어야 하고, Claude는 불리지 않습니다.
    result = answer_with_sources(gemini, supabase, doc_llm, "환불은 며칠 안에 되나요?")
    print("[로그인 전]", result["status"], "-", result["answer"])

    # 2. 로그인
    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    # 3. 질문마다 답변
    for question in QUESTIONS:
        show(question, answer_with_sources(gemini, supabase, doc_llm, question))
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)