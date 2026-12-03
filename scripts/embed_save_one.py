# 조각 하나를 임베딩해서 Supabase에 저장하고 읽어 보기 (터미널 실습)

import getpass
import json
import tomllib
from google import genai
from google.genai import errors, types
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import auth_sign_in, auth_sign_out, load_text_file, split_documents

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = genai.Client(api_key=secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

# 1. 로그인 (내 조각만 저장하고 읽을 수 있게)
email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    user_id = auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

print("로그인 성공")

# 2. 조각 하나 고르기
docs = [load_text_file("docs/shop_guide.txt")]
chunks = split_documents(docs, chunk_size=150, chunk_overlap=30)
chunk = chunks[1]

print("\n[저장할 조각]")
print(chunk.metadata)
print(chunk.page_content)

# 3. 임베딩
try:
    result = gemini.models.embed_content(
        model="gemini-embedding-001",
        contents=[chunk.page_content],
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=768,
        ),
    )
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
    raise SystemExit(1)

vector = result.embeddings[0].values
print("\n숫자 묶음 길이:", len(vector))

# 4. 저장
row = {
    "source": chunk.metadata["source"],
    "chunk": chunk.metadata["chunk"],
    "content": chunk.page_content,
    "embedding": vector,
}

try:
    supabase.table("doc_chunks").insert(row).execute()
except APIError as e:
    print("\n저장하지 못했어요:", e.message)
else:
    print("\n저장했어요.")

# 5. 읽어 보기
try:
    response = supabase.table("doc_chunks").select("id, source, chunk, content, embedding").execute()
except APIError as e:
    print("읽지 못했어요:", e.message)
else:
    print(f"\n[내가 저장한 조각: {len(response.data)}개]")
    for saved in response.data:
        embedding = saved["embedding"]
        if isinstance(embedding, str):
            embedding = json.loads(embedding)
        preview = saved["content"][:20].replace("\n", " ")
        print(f" - #{saved['id']} {saved['source']} 조각 {saved['chunk']} / 숫자 {len(embedding)}개 / {preview}...")

auth_sign_out(supabase)