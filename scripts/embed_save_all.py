# 문서 조각을 전부 임베딩해서 Supabase에 저장하기 (터미널 실습)

import getpass
import tomllib
from google import genai
from google.genai import errors, types
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import auth_sign_in, auth_sign_out, load_text_folder, split_documents

CHUNK_SIZE = 150
CHUNK_OVERLAP = 30

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = genai.Client(api_key=secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

# 1. 로그인
email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

print("로그인 성공")

# 2. 문서를 읽고 조각으로 나누기
docs = load_text_folder("docs")
chunks = split_documents(docs, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
print(f"문서 {len(docs)}개 -> 조각 {len(chunks)}개")

# 3. 조각 전부를 한 번에 임베딩 (저장하기 전에 먼저 합니다)
try:
    result = gemini.models.embed_content(
        model="gemini-embedding-001",
        contents=[chunk.page_content for chunk in chunks],
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=768,
        ),
    )
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
    raise SystemExit(1)

vectors = [item.values for item in result.embeddings]
print(f"임베딩 완료: 숫자 묶음 {len(vectors)}개, 길이 {len(vectors[0])}")

# 4. 저장할 줄 만들기 (Windows의 \ 를 / 로 통일해서 어느 컴퓨터에서나 같은 이름이 되게 합니다)
rows = []
sources = []
for chunk, vector in zip(chunks, vectors):
    source = chunk.metadata["source"].replace("\\", "/")
    if source not in sources:
        sources.append(source)
    rows.append(
        {
            "source": source,
            "chunk": chunk.metadata["chunk"],
            "content": chunk.page_content,
            "embedding": vector,
        }
    )

# 5. 같은 문서의 옛 조각을 지우고 새로 저장
try:
    for source in sources:
        supabase.table("doc_chunks").delete().eq("source", source).execute()
    print("옛 조각 삭제:", ", ".join(sources))

    supabase.table("doc_chunks").insert(rows).execute()
except APIError as e:
    print("저장하지 못했어요:", e.message)
    raise SystemExit(1)

print(f"저장했어요: {len(rows)}개")

# 6. 읽어서 확인
try:
    response = (
        supabase.table("doc_chunks")
        .select("source, chunk, content")
        .order("source")
        .order("chunk")
        .execute()
    )
except APIError as e:
    print("읽지 못했어요:", e.message)
else:
    print(f"\n[내가 저장한 조각: {len(response.data)}개]")
    for saved in response.data:
        print(f" - {saved['source']} #{saved['chunk']} ({len(saved['content'])}글자)")

auth_sign_out(supabase)