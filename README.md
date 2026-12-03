## 37. 유사도 검색과 답변 만들기

**브랜치:** `37`

### 목표

- 질문을 임베딩해서 Supabase에 저장된 조각 중 **가장 가까운 조각**을 찾습니다.
- 찾은 조각을 Claude에게 **참고 자료**로 건네, 문서에 근거한 답변을 만듭니다.
- 검색과 답변 흐름을 `chatbot.py`의 함수로 정리합니다.

### 핵심 개념

| 개념                 | 쉬운 설명                                                                                                                          |
| -------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| 코사인 거리 `<=>`    | 두 숫자 묶음의 방향 차이입니다. 0에 가까울수록 비슷합니다.                                                                         |
| 유사도               | `1 - 코사인 거리`입니다. 1에 가까울수록 비슷합니다.                                                                                |
| SQL 함수 + `rpc`     | `.select().eq()`로는 "가장 가까운 줄"을 표현할 수 없어서, Supabase 안에 검색 함수를 만들고 파이썬에서 `supabase.rpc()`로 부릅니다. |
| top-k                | 가까운 순서로 위에서 k개만 고르는 방식입니다. 점수 기준(threshold) 대신 순위를 씁니다.                                             |
| `security invoker`   | 함수를 부른 사용자의 권한으로 실행됩니다. RLS가 그대로 적용되어 내 조각만 검색됩니다.                                              |
| 참고 자료(reference) | 찾은 조각을 `[출처: 파일 #번호]`와 함께 이어 붙여 Claude에게 건네는 글입니다.                                                      |

### 실습 1. 검색 함수 만들기 (Supabase SQL Editor)

```sql
create or replace function public.match_doc_chunks (
  query_embedding extensions.vector(768),
  match_count integer default 3
)
returns table (
  id bigint,
  source text,
  chunk integer,
  content text,
  similarity double precision
)
language sql
stable
security invoker
set search_path = ''
as $$
  select
    c.id,
    c.source,
    c.chunk,
    c.content,
    1 - (c.embedding operator(extensions.<=>) query_embedding) as similarity
  from public.doc_chunks as c
  order by c.embedding operator(extensions.<=>) query_embedding
  limit least(match_count, 20);
$$;
```

- `set search_path = ''`: 이름을 찾는 기본 위치를 비웁니다. 그래서 `public.doc_chunks`, `extensions.vector`처럼 위치를 붙여 씁니다.
- `least(match_count, 20)`: 실수로 큰 수를 줘도 최대 20개까지만 가져옵니다.

확인 SQL입니다. 결과 값은 실행 환경에 따라 달라지므로 형태만 적습니다.

```sql
select proname, prosecdef from pg_proc where proname = 'match_doc_chunks';
```

`prosecdef`가 `false`면 `security invoker`입니다.

```sql
select id, source, chunk, similarity
from public.match_doc_chunks(
  (select embedding from public.doc_chunks
   where source = 'docs/shop_guide.txt' and chunk = 2 limit 1),
  3
);
```

자기 자신(`shop_guide.txt #2`)이 1등이고 점수가 약 1이며, 아래로 갈수록 작아집니다. SQL Editor는 관리자 권한이라 RLS를 건너뜁니다. 로그인한 파이썬에서는 내 조각만 검색됩니다.

### 실습 2. 파이썬에서 검색하기 (`scripts/search_basic.py`)

```bash
python -m scripts.search_basic
```

```python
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
```

실제 결과입니다.

```text
질문 5개 -> 숫자 묶음 5개
로그인 전 검색 결과: 0개
이메일: student1@example.com
비밀번호:

질문: 환불은 며칠 안에 되나요?
 1. 0.716  docs/shop_guide.txt #1  초록상점 이용 안내  1. 환불 규정 상품을 받은 날부...
 2. 0.673  docs/shop_guide.txt #3  3. 교환 안내 상품이 불량이거나 잘못 배송된 경우에는...
 3. 0.638  docs/shop_guide.txt #4  4. 적립금 안내 구매 금액의 1%가 적립금으로 쌓입니...

질문: 배송은 얼마나 걸려요?
 1. 0.738  docs/shop_guide.txt #2  2. 배송 안내 주문 후 평일 기준 2일 안에 출고됩니...
 2. 0.669  docs/membership.txt #2  2. 등급 혜택 최근 6개월 동안 100,000원 이상...
 3. 0.661  docs/shop_guide.txt #3  3. 교환 안내 상품이 불량이거나 잘못 배송된 경우에는...

질문: 멤버십에 어떻게 가입하나요?
 1. 0.745  docs/membership.txt #1  초록상점 멤버십 안내  1. 가입 방법 회원가입 후 첫...
 2. 0.650  docs/membership.txt #2  2. 등급 혜택 최근 6개월 동안 100,000원 이상...
 3. 0.626  docs/shop_guide.txt #4  4. 적립금 안내 구매 금액의 1%가 적립금으로 쌓입니...

질문: 등급이 올라가면 어떤 혜택이 있나요?
 1. 0.771  docs/membership.txt #2  2. 등급 혜택 최근 6개월 동안 100,000원 이상...
 2. 0.721  docs/membership.txt #3  3. 등급 유지 우수 등급은 매달 1일에 다시 계산합니...
 3. 0.705  docs/membership.txt #1  초록상점 멤버십 안내  1. 가입 방법 회원가입 후 첫...

질문: 고객센터는 몇 시까지 운영하나요?
 1. 0.795  docs/shop_guide.txt #5  5. 고객센터 안내 고객센터는 평일 오전 10시부터 오...
 2. 0.644  docs/shop_guide.txt #1  초록상점 이용 안내  1. 환불 규정 상품을 받은 날부...
 3. 0.618  docs/shop_guide.txt #2  2. 배송 안내 주문 후 평일 기준 2일 안에 출고됩니...
```

- 5개 질문 모두 1등이 정답 문서입니다.
- **로그인 전 검색 결과 0개**: RLS 덕분에 로그인하지 않으면 내 조각이 보이지 않습니다.
- 배송 질문의 2등은 관계없는 멤버십 문서인데 0.669입니다. 점수는 절대 기준이 되지 못하고 순위로 골라야 합니다.

### 실습 3. 찾은 조각으로 Claude 답변 만들기 (`scripts/rag_answer.py`)

`build_system_prompt(..., reference=...)`가 25단계부터 있어서, 자료를 넣으면 "자료에 없는 내용은 추측하지 말고 '자료에 없어서 알 수 없어요.'라고 답한다"는 지시가 자동으로 붙습니다.

```bash
python -m scripts.rag_answer
```

```python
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
```

실제 결과입니다.

```text
이메일: student1@example.com
비밀번호:

질문: 환불은 며칠 안에 되나요?
[찾은 조각] docs/shop_guide.txt #1, docs/shop_guide.txt #3, docs/shop_guide.txt #4
[답변]
환불 신청은 상품을 받은 날부터 14일 안에 할 수 있고, 신청 후 3영업일 안에 환불 금액을 돌려드립니다. 포장을 뜯지 않은 상품만 환불되며, 신청은 고객센터 채팅으로만 받고 있어요.

(출처: docs/shop_guide.txt #1)
(토큰: 입력 602, 출력 127)

질문: 배송은 얼마나 걸려요?
[찾은 조각] docs/shop_guide.txt #2, docs/membership.txt #2, docs/shop_guide.txt #3
[답변]
주문 후 평일 기준 2일 안에 출고됩니다. 다만 자료에는 출고 후 실제 도착까지 걸리는 기간은 나와 있지 않아서, 정확한 도착 예정일은 알 수 없어요.

(출처: docs/shop_guide.txt #2)
(토큰: 입력 541, 출력 107)

질문: 등급이 올라가면 어떤 혜택이 있나요?
[찾은 조각] docs/membership.txt #2, docs/membership.txt #3, docs/membership.txt #1
[답변]
우수 등급이 되면 적립금이 2%로 늘고, 배송비가 항상 무료입니다. 우수 등급은 최근 6개월 동안 10만 원 이상 구매해야 받을 수 있고, 매달 1일에 다시 계산됩니다.

(출처: docs/membership.txt #2, #3)
(토큰: 입력 468, 출력 116)

질문: 주차장은 있나요?
[찾은 조각] docs/shop_guide.txt #5, docs/shop_guide.txt #2, docs/membership.txt #1
[답변]
죄송하지만 자료에 없어서 알 수 없어요. 매장 주차장 여부는 고객센터에 직접 문의해 주세요.

고객센터 운영 시간은 평일 오전 10시부터 오후 5시까지이며, 점심시간(낮 12시~오후 1시)과 주말·공휴일에는 운영하지 않아요. 현재 시각은 2026년 12월 3일 10시 32분(목요일)이라 지금은 운영 시간 전이에요. 오늘 오전 10시 이후에 연락하시거나, 채팅 문의는 다음 영업일에 답변드려요.

(출처: docs/shop_guide.txt #5)
(토큰: 입력 524, 출력 237)
```

답변의 숫자를 `grep`으로 문서와 대조했고 모두 일치했습니다. (환불 14일·3영업일·포장·채팅, 평일 2일 출고, 6개월·100,000원·적립금 2%·배송비 무료·매달 1일, 문서에 "주차" 없음)

주의할 점입니다.

- 배송 질문에서 관계없는 `membership #2`가 찾아졌지만 Claude는 그것을 쓰지 않았습니다.
- **주차장 질문**은 "자료에 없다"고 답했지만, 묻지 않은 고객센터 시간을 덧붙이고 주차장 답과 무관한 조각을 출처로 달았습니다. 검색은 관련이 없어도 가장 가까운 조각을 항상 가져오기 때문입니다. 38에서 코드로 처리합니다.

### 실습 4. 함수로 정리하기 (`chatbot.py`, `scripts/rag_func_test.py`)

`chatbot.py` 맨 아래에 추가했습니다. 새 import는 없고, 이미 있는 `embed_texts`, `build_system_prompt`, `add_message`, `ask_claude`를 씁니다.

```python
RAG_TOP_K = 3
RAG_BASE_PROMPT = (
    "당신은 초록상점 안내 도우미입니다. 자료를 바탕으로 짧고 친절하게 답합니다. "
    "답변 마지막 줄에 근거로 쓴 출처를 (출처: 파일이름 #번호) 형태로 적습니다."
)


def search_chunks(supabase, query_vector, count=RAG_TOP_K):
    # 질문의 숫자 묶음과 가까운 조각을 count개 찾습니다. (돌려주는 값: 줄 목록)
    # 로그인한 상태의 supabase를 받아야 합니다.
    response = supabase.rpc(
        "match_doc_chunks",
        {"query_embedding": query_vector, "match_count": count},
    ).execute()
    return response.data


def build_reference(rows):
    # 찾은 조각들을 출처가 붙은 참고 자료 글 하나로 합칩니다.
    parts = []
    for row in rows:
        parts.append(f"[출처: {row['source']} #{row['chunk']}]\n{row['content']}")
    return "\n\n".join(parts)


def answer_with_documents(gemini, supabase, claude, question, top_k=RAG_TOP_K):
    # 문서를 찾아서 근거로 답합니다.
    # 돌려주는 값: (답변 글, 찾은 조각 목록, 입력 토큰, 출력 토큰)
    query_vector = embed_texts(gemini, [question], "RETRIEVAL_QUERY")[0]
    rows = search_chunks(supabase, query_vector, top_k)
    system_prompt = build_system_prompt(RAG_BASE_PROMPT, reference=build_reference(rows))

    messages = []
    add_message(messages, "user", question)
    text, input_tokens, output_tokens = ask_claude(claude, messages, system_prompt)
    return text, rows, input_tokens, output_tokens
```

```bash
python -m scripts.rag_func_test
```

```python
# 함수로 정리한 문서 기반 답변을 확인하기 (터미널 실습)

import getpass
import tomllib
import anthropic
from google.genai import errors
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    answer_with_documents,
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
)

QUESTIONS = [
    "교환은 어떤 경우에 되나요?",
    "제주도는 배송비가 얼마인가요?",
    "주차장은 있나요?",
]

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
claude = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

try:
    for question in QUESTIONS:
        text, rows, input_tokens, output_tokens = answer_with_documents(
            gemini, supabase, claude, question
        )
        used = ", ".join(f"{row['source']} #{row['chunk']}" for row in rows)
        print(f"\n질문: {question}")
        print(f"[찾은 조각] {used}")
        print(f"[답변]\n{text}")
        print(f"(토큰: 입력 {input_tokens}, 출력 {output_tokens})")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)
```

실제 결과입니다.

```text
이메일: student1@example.com
비밀번호:

질문: 교환은 어떤 경우에 되나요?
[찾은 조각] docs/shop_guide.txt #3, docs/shop_guide.txt #1, docs/shop_guide.txt #4
[답변]
상품이 불량이거나 잘못 배송된 경우에 받은 날부터 30일 안에 교환할 수 있어요. 이때 배송비는 초록상점이 부담합니다. 단순 변심으로 교환하실 경우에는 왕복 배송비 6,000원을 고객님이 부담하셔야 합니다.

(출처: docs/shop_guide.txt #3)
(토큰: 입력 603, 출력 136)

질문: 제주도는 배송비가 얼마인가요?
[찾은 조각] docs/shop_guide.txt #2, docs/shop_guide.txt #3, docs/membership.txt #2
[답변]
제주도는 기본 배송비 3,000원에 추가 2,000원이 붙어 **총 5,000원**입니다. 다만 30,000원 이상 구매하면 기본 배송비는 무료이며, 이 경우 제주 추가 배송비 2,000원이 붙는지는 자료에 없어서 알 수 없어요.

(출처: docs/shop_guide.txt #2)
(토큰: 입력 544, 출력 492)

질문: 주차장은 있나요?
[찾은 조각] docs/shop_guide.txt #5, docs/shop_guide.txt #2, docs/membership.txt #1
[답변]
자료에 없어서 알 수 없어요. 주차장 관련 내용은 제공된 안내 자료에 포함되어 있지 않습니다. 정확한 정보는 고객센터에 문의해 주세요.

(출처: 해당 없음)
(토큰: 입력 524, 출력 89)
```

- 같은 "주차장" 질문에 5단계에서는 덧붙임과 오해를 부르는 출처가 있었고 이번에는 없었습니다. **같은 질문도 실행마다 답이 달라질 수 있습니다.**
- 제주도 질문은 문서에 있는 내용과 없는 내용을 구분해서 답했습니다.

### 질문과 답변

이번 브랜치에서는 별도 질문이 없었습니다. 대신 실습 중 확인한 점은 위 각 실습의 설명에 적었습니다.

### 자주 발생하는 오류

| 증상                                                                  | 원인과 해결                                                                         |
| --------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| `검색하지 못했어요: Could not find the function ... match_doc_chunks` | 실습 1의 SQL을 실행하지 않았거나 이름이 다릅니다. SQL Editor에서 다시 만듭니다.     |
| `operator does not exist`                                             | `operator(extensions.<=>)` 부분의 철자와 괄호를 확인합니다.                         |
| 로그인 후에도 검색 결과 0개                                           | 36단계 저장이 비어 있습니다. `python -m scripts.embed_func_test`로 다시 저장합니다. |
| 로그인 전에도 검색 결과가 보임                                        | RLS 정책 또는 함수의 `security invoker` 설정을 확인합니다.                          |
| `NameError: name 'RAG_TOP_K' is not defined`                          | 상수를 함수보다 위에 적어야 합니다.                                                 |
| `Claude 호출 중 오류 ... authentication`                              | `secrets.toml`의 `ANTHROPIC_API_KEY`를 확인합니다.                                  |
| 답변에 문서에 없는 내용이 섞임                                        | 찾은 조각과 답변을 함께 보고 프롬프트를 조정합니다. 근본 해결은 38에서 합니다.      |
| `Gemini 호출 중 오류 ... 429`                                         | 무료 한도 초과입니다. 1분 뒤 다시 실행합니다.                                       |

### 확인 문제

1. 거리와 유사도는 어떤 관계인가요?
<details><summary>정답</summary>유사도 = 1 - 코사인 거리입니다. 거리가 작을수록 유사도가 큽니다.</details>

2. 가까운 조각 찾기를 `.select().eq()`가 아니라 SQL 함수와 `rpc`로 하는 이유는 무엇인가요?
<details><summary>정답</summary>"가장 가까운 줄"을 찾는 거리 계산은 `.select().eq()`로 표현할 수 없어서, 거리 계산을 하는 함수를 Supabase 안에 만들어 두고 `supabase.rpc()`로 부릅니다.</details>

3. 검색 함수를 `security invoker`로 두는 이유는 무엇인가요?
<details><summary>정답</summary>함수를 부른 사용자의 권한으로 실행되어 RLS가 적용되기 때문입니다. 다른 사용자의 조각은 검색되지 않습니다.</details>

4. 점수 기준(예: 0.7 이상) 대신 top-k를 쓰는 이유는 무엇인가요?
<details><summary>정답</summary>관련 없는 조각도 0.6대 점수가 나와 점수가 절대 기준이 되지 못하기 때문입니다. 순위가 높은 몇 개를 고르는 방식이 안전합니다.</details>

5. 문서에 답이 없는 질문에도 조각 3개가 찾아지는 이유는 무엇인가요?
<details><summary>정답</summary>검색은 관련 여부와 상관없이 가장 가까운 조각을 항상 가져오기 때문입니다. 답이 없는지는 Claude가 참고 자료를 보고 판단하며, 이 판단과 출처 표시는 실행마다 달라질 수 있어서 38에서 코드로 보완합니다.</details>

6. 참고 자료에 `[출처: 파일 #번호]`를 붙이는 이유는 무엇인가요?
<details><summary>정답</summary>Claude가 어느 조각을 근거로 답했는지 밝힐 수 있게 하고, 사용자가 원문을 확인할 수 있게 하기 위해서입니다.</details>

### 핵심 정리

- 질문은 `RETRIEVAL_QUERY`로 임베딩하고, 저장된 조각과 코사인 거리로 비교합니다.
- Supabase에 `match_doc_chunks` 함수를 만들고 `supabase.rpc()`로 부릅니다. `security invoker`라서 RLS가 적용됩니다.
- 점수가 아니라 순위(top-k)로 조각을 고릅니다.
- 찾은 조각을 `[출처: ...]`가 붙은 참고 자료로 `build_system_prompt(reference=...)`에 넣으면 문서에 근거한 답변을 얻습니다.
- 검색은 관련이 없어도 항상 조각을 가져오고, 답변의 덧붙임과 출처는 실행마다 달라질 수 있습니다. 38에서 코드로 처리합니다.
- 흐름은 `search_chunks`, `build_reference`, `answer_with_documents` 함수로 정리했습니다.

참고: [Supabase: Vector columns](https://supabase.com/docs/guides/ai/vector-columns), [pgvector](https://github.com/pgvector/pgvector), [Gemini API 임베딩 문서](https://ai.google.dev/gemini-api/docs/embeddings)
