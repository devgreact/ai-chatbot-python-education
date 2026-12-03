# 질문과 가까운 문서 조각 찾기 (터미널 실습)

import getpass
import tomllib
from google.genai import errors
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import auth_sign_in, auth_sign_out, create_gemini_client, embed_texts

QUESTIONS = [
    "환불은 며칠 안에 되나요?",
    "배송은 얼마나 걸려요?",
    "멤버십에 어떻게 가입하나요?",
    "등급이 올라가면 어떤 혜택이 있나요?",
    "고객센터는 몇 시까지 운영하나요?",
]
TOP_K = 3

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])


def search(question_vector, count):
    # 질문의 숫자 묶음과 가까운 조각을 count개 찾습니다. (돌려주는 값: 줄 목록)
    response = supabase.rpc(
        "match_doc_chunks",
        {"query_embedding": question_vector, "match_count": count},
    ).execute()
    return response.data


# 1. 질문 전부를 한 번에 임베딩 (질문용 task_type)
try:
    question_vectors = embed_texts(gemini, QUESTIONS, "RETRIEVAL_QUERY")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
    raise SystemExit(1)

print(f"질문 {len(QUESTIONS)}개 -> 숫자 묶음 {len(question_vectors)}개")

# 2. 로그인 전에 검색해 보기 (내 조각이 아니므로 보이지 않아야 합니다)
try:
    before = search(question_vectors[0], TOP_K)
except APIError as e:
    print("검색하지 못했어요:", e.message)
    raise SystemExit(1)

print(f"로그인 전 검색 결과: {len(before)}개")

# 3. 로그인
email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

# 4. 질문마다 가까운 조각 찾기
try:
    for question, vector in zip(QUESTIONS, question_vectors):
        print(f"\n질문: {question}")
        for number, row in enumerate(search(vector, TOP_K), start=1):
            preview = row["content"].replace("\n", " ")[:30]
            print(f" {number}. {row['similarity']:.3f}  {row['source']} #{row['chunk']}  {preview}...")
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)