# 그래프 버전과 기존 함수(answer_with_sources) 비교하기 (터미널 실습)
# 실행: python -m scripts.graph_rag_test

import getpass
import tomllib

import anthropic
from google.genai import errors
from langchain_anthropic import ChatAnthropic
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (
    answer_with_graph,
    answer_with_sources,
    auth_sign_in,
    auth_sign_out,
    build_rag_graph,
    create_gemini_client,
    format_sources,
    make_doc_llm,
)

# (질문, 엄격 비교 여부). 엄격 비교는 두 방식의 상태가 같아야 통과입니다.
# 엄격하지 않은 질문은 Claude가 매번 다르게 답할 수 있어서 결과만 보여 줍니다.
CASES = [
    ("오늘 서울 날씨는 어때요?", True),
    ("교환은 어떤 경우에 되나요?", True),
    ("주차장은 있나요?", False),
    ("제주도는 배송비가 얼마인가요?", False),
]

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)
doc_llm = make_doc_llm(llm)
graph = build_rag_graph(gemini, supabase, doc_llm)

try:
    print("[1] 로그인 전: 둘 다 no_data여야 합니다")
    old = answer_with_sources(gemini, supabase, doc_llm, "환불은 며칠 안에 되나요?")
    new = answer_with_graph(graph, "환불은 며칠 안에 되나요?")
    print(f" 기존: {old['status']} / 그래프: {new['status']}")
    passed = 1 if (old["status"] == "no_data" and new["status"] == "no_data") else 0
    total = 1

    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    print("\n[2] 로그인 후: 질문마다 두 방식을 비교")
    for question, strict in CASES:
        old = answer_with_sources(gemini, supabase, doc_llm, question)
        new = answer_with_graph(graph, question)
        old_sources = format_sources(old["sources"]) or "(없음)"
        new_sources = format_sources(new["sources"]) or "(없음)"
        print(f"\n질문: {question}")
        print(f" 기존:   {old['status']} / 출처 {old_sources} / 토큰 {old['input_tokens']}, {old['output_tokens']}")
        print(f" 그래프: {new['status']} / 출처 {new_sources} / 토큰 {new['input_tokens']}, {new['output_tokens']}")
        if strict:
            total += 1
            if old["status"] == new["status"]:
                passed += 1
                print(" 판정: 통과 (상태 같음)")
            else:
                print(" 판정: 실패 (상태 다름)")
        else:
            print(" 판정: 참고용 (Claude 답이 매번 다를 수 있어 합격 여부를 매기지 않아요)")

    print(f"\n엄격 비교 통과: {passed}/{total}")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)