# 함수로 옮긴 임베딩 저장을 두 번 실행해서 중복이 없는지 확인하기 (터미널 실습)

import getpass
import tomllib
from google.genai import errors
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
    embed_texts,
    load_text_folder,
    save_chunks,
    split_documents,
)

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

# 1. embed_texts 단독 확인
vectors = embed_texts(gemini, ["환불은 며칠 안에 되나요?"], "RETRIEVAL_QUERY")
print(f"질문 임베딩: {len(vectors)}개, 길이 {len(vectors[0])}")

# 2. 로그인
email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

# 3. 같은 저장을 두 번 실행
chunks = split_documents(load_text_folder("docs"), chunk_size=150, chunk_overlap=30)

try:
    for turn in (1, 2):
        saved = save_chunks(gemini, supabase, chunks)
        response = supabase.table("doc_chunks").select("id").execute()
        print(f"{turn}번째 저장: {saved}개 저장, 테이블 전체 {len(response.data)}개")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except APIError as e:
    print("Supabase 오류가 났어요:", e.message)

auth_sign_out(supabase)