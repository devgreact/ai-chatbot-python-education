## 36. Embedding과 pgvector

**브랜치:** `36`

### 목표

- 글을 **숫자 묶음(임베딩)**으로 바꾸고, 숫자 묶음끼리 **얼마나 비슷한지** 비교합니다.
- 35에서 나눈 문서 조각을 임베딩해서 Supabase(pgvector)에 **내 것만 보이게** 저장합니다.
- 같은 문서를 몇 번 다시 저장해도 **중복되지 않게** 만듭니다.

### 핵심 개념

| 개념                             | 쉬운 설명                                                                                                         |
| -------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| 임베딩(Embedding)                | 글의 **뜻**을 지도 위의 좌표(숫자 묶음)로 바꾼 것입니다. 뜻이 비슷하면 가까운 곳에 찍힙니다.                      |
| 차원(768)                        | 좌표의 숫자 개수입니다. 지도가 2차원이면 숫자 2개, 여기서는 768개입니다.                                          |
| 코사인 유사도                    | 두 화살표가 **같은 방향**을 보는 정도입니다. 1에 가까울수록 비슷합니다. 길이는 보지 않습니다.                     |
| task_type                        | 임베딩을 **문서용**(`RETRIEVAL_DOCUMENT`)으로 만들지 **질문용**(`RETRIEVAL_QUERY`)으로 만들지 알려 주는 값입니다. |
| pgvector                         | Supabase(Postgres)에 숫자 묶음을 저장하는 `vector` 타입과 비교 기능입니다.                                        |
| 멱등(여러 번 실행해도 같은 결과) | 삭제 후 저장하는 순서로 같은 문서를 몇 번 저장해도 조각이 늘어나지 않습니다.                                      |

중요한 점: 유사도 점수는 **절대 기준이 아닙니다.** 관련 없는 문서도 0.57~0.65 정도가 나왔습니다. 그래서 "몇 점 이상이면 관련 있음"이 아니라 **순위가 높은 몇 개(top-k)**를 고르는 방식으로 씁니다.

### 실습 1. 임베딩 만들어 보기 (`scripts/embed_basic.py`)

```bash
python scripts/embed_basic.py
```

글 2개를 보내 숫자 묶음 2개(각각 길이 768)를 받았습니다.

<<CODE:scripts/embed_basic.py>>

### 실습 2. 비슷한 문서 찾기 (`scripts/embed_compare.py`)

```bash
python scripts/embed_compare.py
```

문서 5개와 질문 5개를 임베딩해서, 각 질문에 가장 비슷한 문서를 골랐습니다. 결과는 **5개 중 5개 정답**이었습니다. (작은 시험이라서, 더 엄격한 평가는 37과 45에서 합니다.)

<<CODE:scripts/embed_compare.py>>

### 질문과 답변

**Q. Voyage 말고는 다른 것은 없나?**

A. 있습니다. Anthropic은 자체 임베딩 모델을 제공하지 않아서 다른 회사 서비스를 씁니다. 대표적으로 Voyage AI, Google Gemini, Cohere, OpenAI가 있고, 내 컴퓨터에서 직접 돌리는 오픈소스 모델도 있습니다. 서비스마다 무료 사용 범위와 카드 등록 요구 여부가 다르므로, 가입하기 전에 해당 서비스의 요금 안내를 확인합니다.

**Q. 실무 현장에서는 무엇을 많이 활용하는가?**

A. 특정 서비스가 압도적이라는 통계는 확인하지 못했습니다. 실무에서는 보통 ① 이미 쓰고 있는 클라우드나 계정, ② 한국어 검색 품질, ③ 가격, ④ 데이터가 어디에 보관되고 학습에 쓰이는지를 보고 고릅니다. 중요한 규칙은 **문서와 질문을 같은 모델로 임베딩해야 한다**는 것입니다. 모델이 다르면 숫자 묶음을 서로 비교할 수 없어서, 모델을 바꾸면 저장해 둔 문서도 모두 다시 임베딩해야 합니다.

**Q. 카드 결제 정보를 붙이지 않았으면 하는데?**

A. 그래서 Gemini의 **무료 등급**을 선택했습니다. 주의할 점이 두 가지 있습니다.

- 무료 등급에 보낸 내용은 Google 제품 개선에 쓰일 수 있습니다. 그래서 실습에는 **가상의 연습 문서**만 사용합니다. 실제 개인정보나 회사 문서는 보내지 않습니다.
- 무료 등급은 **구글 클라우드 프로젝트 단위**입니다. 이미 결제가 연결된 프로젝트에서 키를 만들면 유료로 사용됩니다. 그래서 새 프로젝트(`green-education-gemini`)를 만들어 그 프로젝트에서 키를 받았습니다. (프로젝트 이름은 영문, 숫자, 하이픈 등만 가능합니다.)

### 실습 3. 조각 하나 저장하기 (`scripts/embed_save_one.py`)

Supabase에서 먼저 아래 SQL을 실행해 표를 만들었습니다. `user_id`를 넣어 **내 것만 보이게**(RLS) 하는 방식은 30과 같습니다.

```sql
create extension if not exists vector with schema extensions;

create table public.doc_chunks (
  id bigint generated always as identity primary key,
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  source text not null,
  chunk integer not null,
  content text not null,
  embedding extensions.vector(768) not null,
  created_at timestamptz not null default now(),
  unique (user_id, source, chunk)
);

alter table public.doc_chunks enable row level security;

create policy "own_select" on public.doc_chunks for select to authenticated using (auth.uid() = user_id);
create policy "own_insert" on public.doc_chunks for insert to authenticated with check (auth.uid() = user_id);
create policy "own_delete" on public.doc_chunks for delete to authenticated using (auth.uid() = user_id);
```

```bash
python -m scripts.embed_save_one
```

조각 하나를 저장하고 읽어 왔습니다. 같은 조각을 한 번 더 저장하면 `unique` 규칙 때문에 중복 오류가 납니다.

<<CODE:scripts/embed_save_one.py>>

### 실습 4. 조각 전체 저장 (`scripts/embed_save_all.py`)

순서는 **임베딩 → 옛 조각 삭제 → 새 조각 저장**입니다. 임베딩이 실패해도 옛 조각이 지워지지 않게 하기 위해서입니다.

```bash
python -m scripts.embed_save_all
```

결과: 문서 2개 → 조각 8개 → 숫자 묶음 8개(길이 768) → 저장 8개. 다시 실행해도 8개입니다.

```python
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

email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

print("로그인 성공")

docs = load_text_folder("docs")
chunks = split_documents(docs, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
print(f"문서 {len(docs)}개 -> 조각 {len(chunks)}개")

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

try:
    for source in sources:
        supabase.table("doc_chunks").delete().eq("source", source).execute()
    print("옛 조각 삭제:", ", ".join(sources))

    supabase.table("doc_chunks").insert(rows).execute()
except APIError as e:
    print("저장하지 못했어요:", e.message)
    raise SystemExit(1)

print(f"저장했어요: {len(rows)}개")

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
```

```text
로그인 성공
문서 2개 -> 조각 8개
임베딩 완료: 숫자 묶음 8개, 길이 768
옛 조각 삭제: docs/membership.txt, docs/shop_guide.txt
저장했어요: 8개

[내가 저장한 조각: 8개]
 - docs/membership.txt #1 (73글자)
 - docs/membership.txt #2 (82글자)
 - docs/membership.txt #3 (66글자)
 - docs/shop_guide.txt #1 (127글자)
 - docs/shop_guide.txt #2 (104글자)
 - docs/shop_guide.txt #3 (120글자)
 - docs/shop_guide.txt #4 (106글자)
 - docs/shop_guide.txt #5 (112글자)
```

- Windows의 `\`는 `/`로 바꿔서 저장합니다. 어느 컴퓨터에서 저장해도 같은 이름이 됩니다.

### 실습 5. 함수로 정리하기 (`chatbot.py`, `scripts/embed_func_test.py`)

`chatbot.py` 맨 위에 `from google import genai`, `from google.genai import types`를 추가하고, 맨 아래에 세 함수를 추가했습니다. 질문 임베딩에도 같은 `embed_texts`를 씁니다. (37에서 사용)

```python
EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSIONS = 768
EMBED_BATCH_SIZE = 100


def create_gemini_client(api_key):
    # Gemini 연결 객체를 만듭니다.
    return genai.Client(api_key=api_key)


def embed_texts(client, texts, task_type):
    # 글자 목록을 숫자 묶음 목록으로 바꿉니다. (돌려주는 값: 글자 하나당 숫자 묶음 하나)
    # task_type: 문서는 "RETRIEVAL_DOCUMENT", 질문은 "RETRIEVAL_QUERY"
    vectors = []
    for start in range(0, len(texts), EMBED_BATCH_SIZE):
        batch = texts[start : start + EMBED_BATCH_SIZE]
        result = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=EMBEDDING_DIMENSIONS,
            ),
        )
        vectors.extend(item.values for item in result.embeddings)
    return vectors


def save_chunks(gemini, supabase, chunks):
    # 조각을 임베딩해서 저장합니다. 같은 문서의 옛 조각은 지우고 새로 저장합니다.
    # 로그인한 상태의 supabase를 받아야 합니다. (돌려주는 값: 저장한 개수)
    if not chunks:
        return 0

    # 임베딩을 먼저 합니다. 실패해도 옛 조각은 지워지지 않습니다.
    vectors = embed_texts(gemini, [chunk.page_content for chunk in chunks], "RETRIEVAL_DOCUMENT")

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

    for source in sources:
        supabase.table("doc_chunks").delete().eq("source", source).execute()
    supabase.table("doc_chunks").insert(rows).execute()
    return len(rows)
```

```bash
python -m scripts.embed_func_test
```

```python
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

vectors = embed_texts(gemini, ["환불은 며칠 안에 되나요?"], "RETRIEVAL_QUERY")
print(f"질문 임베딩: {len(vectors)}개, 길이 {len(vectors[0])}")

email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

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
```

```text
질문 임베딩: 1개, 길이 768
이메일: ...
비밀번호:
1번째 저장: 8개 저장, 테이블 전체 8개
2번째 저장: 8개 저장, 테이블 전체 8개
```

### 자주 발생하는 오류

| 증상                                       | 원인과 해결                                                                                            |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------ |
| `Gemini 호출 중 오류 ... 429 ...`          | 무료 한도 초과입니다. 1분 뒤 다시 실행합니다.                                                          |
| `저장하지 못했어요: ... duplicate key ...` | 같은 `(user_id, source, chunk)`가 이미 있습니다. 먼저 같은 `source`의 옛 조각을 지우고 저장합니다.     |
| `... violates row-level security policy`   | 로그인하지 않았거나 정책이 빠졌습니다.                                                                 |
| 조각이 한 문서당 한 줄씩 더 많음           | `docs\x.txt`처럼 역슬래시 이름으로 저장된 줄이 남았습니다. `source`를 `/`로 통일하고 옛 줄을 지웁니다. |
| `ImportError: cannot import name ...`      | `chatbot.py`의 함수나 import가 빠졌습니다. 저장했는지 확인합니다.                                      |
| 차원 오류 (`expected 768 dimensions`)      | 표는 768인데 다른 길이로 만들었습니다. `output_dimensionality=768`을 확인합니다.                       |
| 점수가 모두 비슷해서 기준을 못 정하겠음    | 정상입니다. 점수 기준 대신 순위(top-k)로 고릅니다.                                                     |

### 확인 문제

1. 임베딩이란 무엇인가요?
<details><summary>정답</summary>글의 뜻을 숫자 묶음(좌표)으로 바꾼 것입니다. 뜻이 비슷한 글은 비슷한 숫자 묶음이 됩니다.</details>

2. 문서와 질문을 임베딩할 때 `task_type`을 다르게 주는 이유는 무엇인가요?
<details><summary>정답</summary>문서는 검색 대상(`RETRIEVAL_DOCUMENT`), 질문은 검색하는 쪽(`RETRIEVAL_QUERY`)이라, 각각에 맞게 만들어야 검색이 잘 맞기 때문입니다.</details>

3. 모델을 바꾸면 저장된 문서 임베딩을 모두 다시 만들어야 하는 이유는 무엇인가요?
<details><summary>정답</summary>모델마다 숫자 묶음의 의미가 달라서 서로 비교할 수 없기 때문입니다. 문서와 질문은 같은 모델로 만들어야 합니다.</details>

4. 저장할 때 임베딩을 삭제보다 먼저 하는 이유는 무엇인가요?
<details><summary>정답</summary>임베딩(Gemini 호출)이 실패했을 때 옛 조각이 이미 지워져 데이터가 사라지는 일을 막기 위해서입니다.</details>

5. 유사도 점수로 "0.7 이상이면 관련 있음"처럼 기준을 정하면 안 되는 이유는 무엇인가요?
<details><summary>정답</summary>관련 없는 문서도 0.57~0.65 정도가 나와서 점수가 절대 기준이 되지 못합니다. 순위가 높은 몇 개를 고르는 방식이 안전합니다.</details>

6. `doc_chunks` 표에 `user_id`와 RLS 정책을 넣은 이유는 무엇인가요?
<details><summary>정답</summary>로그인한 사용자가 자기가 저장한 조각만 읽고 쓰고 지우게 하기 위해서입니다. 다른 사용자의 조각은 보이지 않습니다.</details>

### 핵심 정리

- 임베딩은 글을 좌표로 바꾼 것이고, 가까울수록(코사인 유사도가 클수록) 뜻이 비슷합니다.
- Anthropic에는 임베딩 모델이 없어서 Gemini(`gemini-embedding-001`, 768차원)를 씁니다.
- 문서는 `RETRIEVAL_DOCUMENT`, 질문은 `RETRIEVAL_QUERY`로 만들고, 둘은 같은 모델이어야 합니다.
- Supabase `vector(768)` 열에 저장하고, `user_id`와 RLS로 내 것만 보이게 합니다.
- 저장은 임베딩 → 옛 조각 삭제 → 새 조각 저장 순서라서 여러 번 실행해도 중복되지 않습니다.
- 다음 37에서는 질문과 가까운 조각을 SQL 함수로 찾아 Claude에게 넘깁니다.

참고: [Gemini API 임베딩 문서](https://ai.google.dev/gemini-api/docs/embeddings), [Supabase: Vector columns](https://supabase.com/docs/guides/ai/vector-columns)
