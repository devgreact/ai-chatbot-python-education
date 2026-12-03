# 찾은 조각을 자료로 붙여서 Claude에게 답변 받기 (터미널 실습)

import getpass
import tomllib
import anthropic
from google.genai import errors
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    add_message,
    ask_claude,
    auth_sign_in,
    auth_sign_out,
    build_system_prompt,
    create_gemini_client,
    embed_texts,
)

QUESTIONS = [
    "환불은 며칠 안에 되나요?",
    "배송은 얼마나 걸려요?",
    "등급이 올라가면 어떤 혜택이 있나요?",
    "주차장은 있나요?",
]
TOP_K = 3
BASE_PROMPT = (
    "당신은 초록상점 안내 도우미입니다. 자료를 바탕으로 짧고 친절하게 답합니다. "
    "답변 마지막 줄에 근거로 쓴 출처를 (출처: 파일이름 #번호) 형태로 적습니다."
)

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
claude = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])


def search(question_vector, count):
    # 질문의 숫자 묶음과 가까운 조각을 count개 찾습니다. (돌려주는 값: 줄 목록)
    response = supabase.rpc(
        "match_doc_chunks",
        {"query_embedding": question_vector, "match_count": count},
    ).execute()
    return response.data


def build_reference(rows):
    # 찾은 조각들을 출처가 붙은 참고 자료 글 하나로 합칩니다.
    parts = []
    for row in rows:
        parts.append(f"[출처: {row['source']} #{row['chunk']}]\n{row['content']}")
    return "\n\n".join(parts)


# 1. 질문 전부를 한 번에 임베딩
try:
    question_vectors = embed_texts(gemini, QUESTIONS, "RETRIEVAL_QUERY")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
    raise SystemExit(1)

# 2. 로그인
email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

# 3. 질문마다 검색 -> 자료 만들기 -> Claude 답변
try:
    for question, vector in zip(QUESTIONS, question_vectors):
        rows = search(vector, TOP_K)
        reference = build_reference(rows)
        system_prompt = build_system_prompt(BASE_PROMPT, reference=reference)

        messages = []
        add_message(messages, "user", question)
        text, input_tokens, output_tokens = ask_claude(claude, messages, system_prompt)

        used = ", ".join(f"{row['source']} #{row['chunk']}" for row in rows)
        print(f"\n질문: {question}")
        print(f"[찾은 조각] {used}")
        print(f"[답변]\n{text}")
        print(f"(토큰: 입력 {input_tokens}, 출력 {output_tokens})")
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)