# 기존 함수, 직선 그래프, 갈림길 그래프를 같은 질문으로 비교하기 (터미널 실습)
# 실행: python -m scripts.graph_rag_branch_test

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
    build_rag_graph_routed,
    create_gemini_client,
    format_sources,
    make_doc_llm,
)

# (질문, 엄격 비교 여부). 엄격 비교는 세 방식의 상태가 모두 같아야 통과입니다.
# 엄격하지 않은 질문은 Claude의 답이 바뀔 수 있어서 결과만 보여 줍니다.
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
straight = build_rag_graph(gemini, supabase, doc_llm)
routed = build_rag_graph_routed(gemini, supabase, doc_llm)


def line(name, result):
    sources_text = format_sources(result["sources"]) or "출처 없음"
    print(f" {name}: {result['status']} / {sources_text} / 토큰 {result['input_tokens']}, {result['output_tokens']}")


try:
    print("[1] 로그인 전: 셋 다 no_data여야 합니다")
    question = "환불은 며칠 안에 되나요?"
    statuses = [
        answer_with_sources(gemini, supabase, doc_llm, question)["status"],
        answer_with_graph(straight, question)["status"],
        answer_with_graph(routed, question)["status"],
    ]
    print(" 기존 / 직선 / 갈림길:", statuses)
    passed = 1 if statuses == ["no_data", "no_data", "no_data"] else 0
    total = 1

    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    print("\n[2] 로그인 후: 질문마다 세 방식을 비교")
    for question, strict in CASES:
        old = answer_with_sources(gemini, supabase, doc_llm, question)
        mid = answer_with_graph(straight, question)
        new = answer_with_graph(routed, question)
        print(f"\n질문: {question}")
        line("기존  ", old)
        line("직선  ", mid)
        line("갈림길", new)
        if strict:
            total += 1
            if old["status"] == mid["status"] == new["status"]:
                passed += 1
                print(" 판정: 통과 (상태 모두 같음)")
            else:
                print(" 판정: 실패 (상태가 서로 다름)")
        else:
            print(" 판정: 참고용 (Claude 답이 바뀔 수 있어 합격 여부를 매기지 않아요)")

    print(f"\n엄격 비교 통과: {passed}/{total}")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)