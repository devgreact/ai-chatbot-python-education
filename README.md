## 29. Python SDK로 저장 · 조회 · 삭제

> 브랜치: `29` / 학습 시간: 2.5시간

### 목표

- Python용 `supabase` 패키지를 설치하고 `create_client`로 Supabase에 연결합니다.
- RLS가 켜진 표에 키로 접근하면 **행이 0개로 보이는** 이유를 확인하고, 임시 정책으로 풉니다.
- `insert`(저장), `select`(조회), `delete`(삭제)를 Python으로 하고, SQL의 `INSERT`, `SELECT ... WHERE ... ORDER BY`, `DELETE`와 짝지어 이해합니다.
- 저장·조회·삭제를 `chatbot.py`의 함수 세 개(`db_save_message`, `db_load_messages`, `db_delete_room`)로 묶습니다.
- 대화 기록을 Supabase에 저장하는 터미널 챗봇을 만들고, **프로그램을 껐다 켜도 이전 대화를 기억하는지** 확인합니다.

### 핵심 개념

| 개념                                       | 설명                                                                                                                                                              |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `supabase` 패키지                          | Python에서 Supabase를 쓰게 해 주는 도구입니다. `pip install supabase`로 설치합니다.                                                                               |
| `create_client(주소, 키)`                  | Supabase와 연결된 **클라이언트**를 만듭니다. 이후 이 클라이언트로 요청을 보냅니다.                                                                                |
| `.table("표")`                             | SQL의 `FROM 표`입니다.                                                                                                                                            |
| `.select("열1, 열2")`                      | SQL의 `SELECT 열1, 열2`입니다. `"*"`는 모든 열입니다.                                                                                                             |
| `.eq("열", 값)`                            | SQL의 `WHERE 열 = 값`입니다. (`eq`는 equals)                                                                                                                      |
| `.order("id")` / `.order("id", desc=True)` | SQL의 `ORDER BY id ASC` / `DESC`입니다.                                                                                                                           |
| `.limit(n)`                                | SQL의 `LIMIT n`입니다.                                                                                                                                            |
| `.insert(딕셔너리)`                        | SQL의 `INSERT`입니다. 키가 열 이름입니다. 딕셔너리의 **리스트**를 넘기면 여러 행을 한 번에 넣습니다.                                                              |
| `.delete().eq(...)`                        | SQL의 `DELETE ... WHERE`입니다. **`.eq(...)`를 빼먹으면 표 전체가 대상**이 되는 실수입니다.                                                                       |
| `.execute()`                               | 이것을 해야 요청이 실제로 나갑니다.                                                                                                                               |
| `response.data`                            | 돌려받은 **행들의 리스트**이고, 행 하나는 딕셔너리입니다. `insert`, `delete`는 저장·삭제된 행을 돌려줍니다.                                                       |
| 메시지 모양                                | `.select("role, content")`로 가져온 행은 `{"role": ..., "content": ...}`라서 Claude에게 **그대로** 보낼 수 있습니다.                                              |
| 괄호 체인                                  | `( ... )`로 감싸고 줄마다 `.`로 시작하면 긴 체인을 읽기 쉽게 줄 바꿔 쓸 수 있습니다. 동작은 한 줄로 쓴 것과 같습니다.                                             |
| `리스트.reverse()`                         | 리스트의 순서를 그 자리에서 뒤집습니다. 최근 n개를 가져온 뒤 오래된 순서로 되돌릴 때 씁니다.                                                                      |
| `"키" in 딕셔너리`                         | 딕셔너리에 그 키가 있는지 확인합니다.                                                                                                                             |
| `sys.exit()`                               | 프로그램을 그 자리에서 끝냅니다. (`import sys`)                                                                                                                   |
| `APIError`                                 | `from postgrest.exceptions import APIError`로 가져오는 **DB 오류**입니다. Claude 오류인 `anthropic.APIError`와 따로 잡습니다.                                     |
| RLS 정책                                   | `create policy "이름" on 표 for select/insert/update/delete to 역할 using (조건) with check (조건)`. 동작마다 따로 만듭니다.                                      |
| `anon` 역할                                | 로그인하지 않은 요청입니다. 로그인한 요청은 `authenticated`입니다.                                                                                                |
| `using` / `with check`                     | `using`은 대상이 될 수 있는 행의 조건(조회·삭제), `with check`는 넣을 수 있는 새 행의 조건(추가)입니다. `true`는 항상 참, 즉 전부 허용입니다.                     |
| 임시 정책의 위험                           | `to anon using (true)`는 로그인하지 않은 모든 방문자에게 행을 읽게 합니다. 주소와 publishable 키를 아는 사람은 누구나 읽고 쓸 수 있게 되므로 **임시로만** 씁니다. |
| Publishable 키 / Secret 키                 | publishable은 RLS의 적용을 받고, secret은 RLS를 건너뛰며 백엔드 전용입니다. 이번에는 publishable 키를 계속 씁니다.                                                |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 29
git branch
```

예상 결과:

```text
On branch 28
nothing to commit, working tree clean
Switched to a new branch '29'
  01
  ...
  28
* 29
  main
```

### 실습 2. `supabase` 설치와 첫 연결

```bash
pip install supabase
pip list | grep -iE "^(supabase|postgrest) "
```

`requirements.txt`에 추가합니다. **터미널의 `echo`로 추가하지 마세요.** 마지막 줄 끝에 줄바꿈이 없으면 `langchain-anthropicsupabase`처럼 붙어 버립니다. VSCode에서 새 줄로 추가합니다.

```bash
code requirements.txt
```

결과는 이렇게 4줄이어야 합니다.

```text
streamlit
anthropic
langchain-anthropic
supabase
```

프로젝트 최상위 폴더에 `db_connect.py`를 만듭니다.

```python
# Supabase 첫 연결: messages 표 조회 (터미널 실습)

import tomllib
from supabase import create_client

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

response = supabase.table("messages").select("*").execute()

print("가져온 행의 수:", len(response.data))
print("가져온 데이터:", response.data)
```

```bash
python db_connect.py
```

예상 결과 (RLS가 켜져 있고 정책이 없는 상태):

```text
가져온 행의 수: 0
가져온 데이터: []
```

- **연결은 성공했습니다.** 오류 없이 빈 리스트가 돌아온 것이 그 증거입니다.
- Table Editor에서는 분명히 5행이 보였는데 0행인 이유는 RLS입니다. [Supabase 문서](https://supabase.com/docs/guides/database/postgres/row-level-security)에 따르면 RLS가 켜져 있고 정책이 없으면 publishable 키에는 데이터가 돌아오지 않습니다. 대시보드는 관리자라서 보였고, 키로 접근하는 프로그램에는 아직 권한을 주지 않았기 때문입니다. 이 상태가 **안전한 기본값**입니다.
- 확인에 쓴 `supabase` 패키지 버전은 2.34.1이고, 선생님 컴퓨터(Python 3.12)에서의 설치 결과는 버전이 다를 수 있습니다.

### 실습 3. 접근 방식 정하기: 임시 정책 + publishable 키

Python이 읽고 쓰게 하는 방법은 두 가지였습니다.

|      | A. 임시 정책 + publishable 키                                                                     | B. secret 키를 서버에서 사용                                                               |
| ---- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| 방법 | `anon`에게 조회·추가·삭제를 허용하는 정책을 만듭니다.                                             | secret 키는 RLS를 건너뛰어 정책 없이 바로 동작합니다.                                      |
| 장점 | 정책을 직접 만들어 보는 연습이 되고, 브랜치 30의 로그인(사용자별 정책)으로 자연스럽게 이어집니다. | 정책 작성이 필요 없습니다.                                                                 |
| 단점 | 주소와 publishable 키를 아는 누구나 읽고 쓸 수 있어 **임시로만** 써야 합니다.                     | 권한이 가장 높은 키라 유출 시 위험이 크고, 브랜치 30에서 publishable 키로 되돌려야 합니다. |

**결정: A를 선택했습니다.** [API 키 문서](https://supabase.com/docs/guides/api/api-keys)는 secret 키를 백엔드 전용으로 두고 브라우저, 배포하는 앱, 소스 관리(Git)에 넣지 말라고 경고합니다. 정책 문법은 [RLS 문서](https://supabase.com/docs/guides/database/postgres/row-level-security)를 따랐습니다. 동작(조회, 추가, 삭제)마다 정책을 따로 만들어야 하고, 고치기(`update`)는 쓰지 않아서 허용하지 않습니다.

Supabase 대시보드의 SQL Editor에서 실행합니다.

```sql
create policy "temp_anon_select"
on messages for select
to anon
using ( true );

create policy "temp_anon_insert"
on messages for insert
to anon
with check ( true );

create policy "temp_anon_delete"
on messages for delete
to anon
using ( true );
```

정책이 생겼는지 확인합니다.

```sql
SELECT policyname, cmd, roles FROM pg_policies WHERE tablename = 'messages';
```

예상 결과: 3행.

| policyname       | cmd    | roles  |
| ---------------- | ------ | ------ |
| temp_anon_select | SELECT | {anon} |
| temp_anon_insert | INSERT | {anon} |
| temp_anon_delete | DELETE | {anon} |

```bash
python db_connect.py
```

예상 결과: `가져온 행의 수: 5`. 2단계에서 `0`이던 행 수가 바뀝니다. 행은 `id`, `created_at`, `room`, `role`, `content`를 키로 가진 딕셔너리로 오고 순서는 보장되지 않습니다.

> **주의: 이 정책은 임시입니다.** 이 정책이 있는 동안 프로젝트 주소와 publishable 키를 아는 사람은 누구나 `messages`를 읽고 쓸 수 있습니다. 키를 어디에도 공개하지 않고, 표에 개인정보나 민감한 내용을 넣지 않습니다. **브랜치 30에서 이 정책을 지우고 사용자별 정책으로 바꿉니다.**

되돌리는 SQL(지금은 실행하지 않습니다):

```sql
drop policy "temp_anon_select" on messages;
drop policy "temp_anon_insert" on messages;
drop policy "temp_anon_delete" on messages;
```

| 증상                        | 원인과 해결                                                                                             |
| --------------------------- | ------------------------------------------------------------------------------------------------------- |
| 여전히 `0`행                | 정책 3개가 만들어졌는지 확인 쿼리로 보고, `to anon`이 빠지지 않았는지 확인합니다.                       |
| `42501` 오류                | 문서에 따르면 권한(grant)은 정책보다 먼저 검사되어, 권한이 없으면 정책과 상관없이 `42501`로 실패합니다. |
| `policy ... already exists` | 같은 이름의 정책이 이미 있습니다. 그대로 두고 진행합니다.                                               |

### 실습 4. `insert`: Python에서 저장

| SQL                                                                         | Python (`supabase`)                                                                       |
| --------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| `INSERT INTO messages (room, role, content) VALUES ('방1', 'user', '안녕')` | `.table("messages").insert({"room": "방1", "role": "user", "content": "안녕"}).execute()` |

- `insert`에 넘기는 것은 딕셔너리이고 **키가 열 이름**입니다. `id`와 `created_at`은 적지 않습니다.
- 저장하면 돌아오는 `response.data`에 저장된 행(자동으로 채워진 `id`, `created_at` 포함)이 들어 있습니다. 이 패키지의 `insert`가 기본으로 저장된 행을 돌려주도록 되어 있는 것은 코드에서 확인했습니다.
- 연습 행은 `room`을 `py-test`로 해서 기존 데이터와 섞이지 않게 했습니다. **한 번만** 실행합니다. 다시 실행하면 같은 행이 또 저장됩니다.

프로젝트 최상위 폴더에 `db_insert.py`를 만듭니다.

```python
# Supabase에 메시지 저장하기 (터미널 실습)

import tomllib
from supabase import create_client

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

new_row = {"room": "py-test", "role": "user", "content": "파이썬에서 저장한 첫 메시지"}
response = supabase.table("messages").insert(new_row).execute()

saved = response.data[0]
print("저장한 행:", saved)
print("자동으로 붙은 id:", saved["id"])
print("created_at도 자동으로 붙었나요?", "created_at" in saved)

rows = [
    {"room": "py-test", "role": "assistant", "content": "두 번째 메시지"},
    {"room": "py-test", "role": "user", "content": "세 번째 메시지"},
]
response2 = supabase.table("messages").insert(rows).execute()

print("한꺼번에 저장한 행의 수:", len(response2.data))
```

```bash
python db_insert.py
```

예상 결과(`id`와 시각은 다를 수 있습니다):

```text
저장한 행: {'id': 7, 'created_at': '2026-...', 'room': 'py-test', 'role': 'user', 'content': '파이썬에서 저장한 첫 메시지'}
자동으로 붙은 id: 7
created_at도 자동으로 붙었나요? True
한꺼번에 저장한 행의 수: 2
```

`id`가 6이 아니라 7 이상인 것은 28단계에서 `id` 6을 만들었다가 지웠기 때문입니다. SQL Editor에서 확인합니다.

```sql
SELECT id, room, role, content FROM messages WHERE room = 'py-test' ORDER BY id ASC;
```

예상 결과: 3행. 전체 행은 8개가 됩니다.

| 증상                                         | 원인과 해결                                                                  |
| -------------------------------------------- | ---------------------------------------------------------------------------- |
| `new row violates row-level security policy` | `temp_anon_insert` 정책이 없거나 `to anon`이 빠졌습니다.                     |
| 열이 없다는 취지의 오류                      | 딕셔너리 키(`room`, `role`, `content`)의 철자를 확인합니다.                  |
| `IndexError: list index out of range`        | `response.data`가 비어 있습니다. 조회 정책(`temp_anon_select`)을 확인합니다. |

### 실습 5. `select`: 방 기록 불러오기

| SQL                    | Python (`supabase`)        |
| ---------------------- | -------------------------- |
| `SELECT role, content` | `.select("role, content")` |
| `WHERE room = '방1'`   | `.eq("room", "방1")`       |
| `ORDER BY id ASC`      | `.order("id")`             |
| `ORDER BY id DESC`     | `.order("id", desc=True)`  |
| `LIMIT 2`              | `.limit(2)`                |

- 위 체인이 만드는 요청이 위 표의 의미와 같은지 코드에서 확인했습니다. (예: `.eq("room", "py-test").order("id")` → `room=eq.py-test`, `order=id.asc`)
- `.order("id", desc=True).limit(2)`는 **최근 것이 먼저** 옵니다. Claude에게 보낼 때는 오래된 것이 먼저여야 하므로 `.reverse()`로 뒤집습니다.

프로젝트 최상위 폴더에 `db_select.py`를 만듭니다.

```python
# Supabase에서 대화 기록 불러오기 (터미널 실습)

import tomllib
from supabase import create_client

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

print("[1] py-test 방의 기록 (오래된 순서)")
response = (
    supabase.table("messages")
    .select("role, content")
    .eq("room", "py-test")
    .order("id")
    .execute()
)
for row in response.data:
    print(row["role"], ":", row["content"])

print("\n[2] py-test 방의 최근 2개")
response = (
    supabase.table("messages")
    .select("role, content")
    .eq("room", "py-test")
    .order("id", desc=True)
    .limit(2)
    .execute()
)
recent = response.data

print("가져온 순서 (최근이 먼저):")
for row in recent:
    print("  ", row["content"])

recent.reverse()

print("뒤집은 순서 (오래된 것이 먼저):")
for row in recent:
    print("  ", row["content"])

print("\n[3] 방1의 기록 (SQL로 만든 데이터)")
response = (
    supabase.table("messages")
    .select("role, content")
    .eq("room", "방1")
    .order("id")
    .execute()
)
messages = response.data

print("방1 메시지 수:", len(messages))
for row in messages:
    print(row["role"], ":", row["content"])

print("\n첫 메시지의 모양:", messages[0])
```

```bash
python db_select.py
```

예상 결과:

```text
[1] py-test 방의 기록 (오래된 순서)
user : 파이썬에서 저장한 첫 메시지
assistant : 두 번째 메시지
user : 세 번째 메시지

[2] py-test 방의 최근 2개
가져온 순서 (최근이 먼저):
   세 번째 메시지
   두 번째 메시지
뒤집은 순서 (오래된 것이 먼저):
   두 번째 메시지
   세 번째 메시지

[3] 방1의 기록 (SQL로 만든 데이터)
방1 메시지 수: 4
user : 안녕, 내 이름은 지민이야.
assistant : 안녕하세요, 지민 님!
user : 내 이름이 뭐지?
assistant : 지민 님이라고 하셨어요.

첫 메시지의 모양: {'role': 'user', 'content': '안녕, 내 이름은 지민이야.'}
```

- `[3]`의 방1은 28단계에서 SQL Editor로 만든 데이터입니다. 같은 DB를 SQL로도 Python으로도 다룹니다.
- 마지막 줄이 브랜치 25의 메시지 딕셔너리와 똑같은 모양이라서 불러온 리스트를 `ask_chain(llm, messages, ...)`에 그대로 넘길 수 있습니다.

### 실습 6. `delete`와 `db_` 함수

| SQL                                           | Python (`supabase`)                                           |
| --------------------------------------------- | ------------------------------------------------------------- |
| `DELETE FROM messages WHERE room = 'py-test'` | `.table("messages").delete().eq("room", "py-test").execute()` |

**`.eq(...)`를 빼먹지 마세요.** 지운 행이 `response.data`로 돌아오므로 `len(response.data)`가 지운 행의 수입니다.

프로젝트 최상위 폴더에 `db_delete.py`를 만듭니다. **한 번만** 실행합니다.

```python
# Supabase에서 한 방의 메시지 지우기 (터미널 실습)

import tomllib
from supabase import create_client

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

response = supabase.table("messages").delete().eq("room", "py-test").execute()
print("지운 행의 수:", len(response.data))

response = supabase.table("messages").select("*").eq("room", "py-test").execute()
print("지운 뒤 py-test 방의 행의 수:", len(response.data))
```

```bash
python db_delete.py
```

예상 결과:

```text
지운 행의 수: 3
지운 뒤 py-test 방의 행의 수: 0
```

```sql
SELECT COUNT(*) FROM messages;
```

예상 결과: `5` (방1: 4행, 방2: 1행)

저장·조회·삭제를 `chatbot.py` **맨 끝**에 함수로 묶습니다. 기존 코드는 건드리지 않습니다. 이름은 파일에 저장하는 기존 `save_messages`, `load_messages`와 헷갈리지 않게 `db_`를 앞에 붙였습니다. 함수는 `supabase` 클라이언트를 **인자로 받아서**(`llm`, `client`를 받던 `ask_...` 함수들과 같은 방식) `chatbot.py`에 `import`를 더하지 않아도 됩니다.

```python
def db_save_message(supabase, room, role, content):
    row = {"room": room, "role": role, "content": content}
    response = supabase.table("messages").insert(row).execute()
    return response.data[0]["id"]


def db_load_messages(supabase, room):
    response = (
        supabase.table("messages")
        .select("role, content")
        .eq("room", room)
        .order("id")
        .execute()
    )
    return response.data


def db_delete_room(supabase, room):
    response = supabase.table("messages").delete().eq("room", room).execute()
    return len(response.data)
```

- `db_save_message`는 저장하고 새 행의 `id`를, `db_load_messages`는 방의 기록을 **오래된 순서**로(브랜치 25의 메시지 모양 그대로), `db_delete_room`은 **지운 행의 수**를 돌려줍니다.

프로젝트 최상위 폴더에 `db_functions_test.py`를 만듭니다. 테스트용 방(`func-test`)에 저장한 뒤 스스로 지워서 흔적을 남기지 않습니다.

```python
# db_ 함수 세 개 테스트 (터미널 실습)

import tomllib
from supabase import create_client
from chatbot import db_save_message, db_load_messages, db_delete_room

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

room = "func-test"

db_save_message(supabase, room, "user", "함수로 저장한 질문")
db_save_message(supabase, room, "assistant", "함수로 저장한 답")

messages = db_load_messages(supabase, room)
print("불러온 메시지 수:", len(messages))
print(messages)

deleted = db_delete_room(supabase, room)
print("지운 메시지 수:", deleted)

print("지운 뒤 메시지 수:", len(db_load_messages(supabase, room)))
```

```bash
python db_functions_test.py
```

예상 결과:

```text
불러온 메시지 수: 2
[{'role': 'user', 'content': '함수로 저장한 질문'}, {'role': 'assistant', 'content': '함수로 저장한 답'}]
지운 메시지 수: 2
지운 뒤 메시지 수: 0
```

| 증상                                                | 원인과 해결                                                     |
| --------------------------------------------------- | --------------------------------------------------------------- |
| `ImportError: cannot import name 'db_save_message'` | `chatbot.py` 끝에 함수를 추가하지 않았거나 저장하지 않았습니다. |
| 삭제 결과가 `0`인데 행이 남아 있음                  | 삭제 정책(`temp_anon_delete`)이 없거나 `to anon`이 빠졌습니다.  |

### 실습 7. 껐다 켜도 기억하는 터미널 챗봇

지금까지의 기억(브랜치 25의 `histories`)은 프로그램을 끄면 사라졌습니다. 이번에는 대화가 끝날 때마다 DB에 저장하고, 프로그램을 켤 때 DB에서 불러옵니다.

1. 시작할 때: `db_load_messages`로 방의 기록을 불러옵니다.
2. 질문할 때: 기록의 최근 5쌍만 `limit_messages`(브랜치 26)로 골라 Claude에게 보냅니다.
3. 답이 **성공하면** 질문과 답을 `db_save_message`로 DB에 저장합니다. 실패하면 저장하지 않아서 DB에 질문만 남는 일이 없습니다.
4. `/새대화`: `db_delete_room`으로 그 방의 기록을 DB에서 지웁니다.

DB 오류는 `APIError`(`postgrest.exceptions`)로, Claude 오류는 `anthropic.APIError`로 따로 잡습니다. 이름은 같지만 어느 패키지의 것인지 앞에 붙은 이름으로 구별됩니다. 프로젝트 최상위 폴더에 `db_chat.py`를 만듭니다.

```python
# 껐다 켜도 기억하는 터미널 챗봇 (대화 기록을 Supabase에 저장)

import sys
import tomllib
import anthropic
from postgrest.exceptions import APIError
from langchain_anthropic import ChatAnthropic
from supabase import create_client
from chatbot import (
    add_message,
    ask_chain,
    build_system_prompt,
    db_delete_room,
    db_load_messages,
    db_save_message,
    limit_messages,
    personas,
)

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

system_prompt = build_system_prompt(personas["간결한 도우미"])

room = input("대화방 이름 (그냥 엔터를 치면 방1): ").strip()
if room == "":
    room = "방1"

try:
    messages = db_load_messages(supabase, room)
except APIError as e:
    print("기록을 불러오지 못했어요:", e)
    sys.exit()

print(f"'{room}' 방에서 이전 대화 {len(messages)}개를 불러왔어요.")
for message in messages[-2:]:
    print("  (이전)", message["role"], ":", message["content"])

print("끝내려면 '종료', 이 방의 기록을 지우려면 '/새대화'를 입력하세요.")

while True:
    question = input(f"\n[{room}] 나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    if question == "/새대화":
        try:
            deleted = db_delete_room(supabase, room)
        except APIError as e:
            print("기록을 지우지 못했어요:", e)
            continue
        messages = []
        print(f"'{room}' 방의 기록 {deleted}개를 지웠어요. 새 대화를 시작합니다.")
        continue

    add_message(messages, "user", question)
    to_send = limit_messages(messages, 5)

    try:
        answer, in_tokens, out_tokens = ask_chain(llm, to_send, system_prompt)
    except anthropic.APIError as e:
        messages.pop()
        print("오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    add_message(messages, "assistant", answer)
    print("Claude:", answer)
    print(f"(보낸 메시지 {len(to_send)}개, 입력 {in_tokens} Token, 출력 {out_tokens} Token)")

    try:
        db_save_message(supabase, room, "user", question)
        db_save_message(supabase, room, "assistant", answer)
    except APIError as e:
        print("(경고) DB 저장에 실패했어요. 이 대화는 다음에 불러오지 못할 수 있어요:", e)

print(f"\n대화를 마칩니다. 이 방의 메시지 개수: {len(messages)}")
```

프로그램을 **세 번 따로** 실행합니다.

**첫 번째 실행: 말하고 끄기.** 방 이름 `db-chat` → `안녕, 내 이름은 지민이야.` → `종료`

```text
'db-chat' 방에서 이전 대화 0개를 불러왔어요.
...
[db-chat] 나: 안녕, 내 이름은 지민이야.
Claude: (두 문장 이내의 인사)
(보낸 메시지 1개, 입력 NNN Token, 출력 NN Token)

[db-chat] 나: 종료

대화를 마칩니다. 이 방의 메시지 개수: 2
```

**두 번째 실행: 프로그램을 새로 켜서 기억하는지 확인.** 방 이름 `db-chat` → `내 이름이 뭐라고 했지?` → `종료`

```text
'db-chat' 방에서 이전 대화 2개를 불러왔어요.
  (이전) user : 안녕, 내 이름은 지민이야.
  (이전) assistant : (이전 인사)
...
[db-chat] 나: 내 이름이 뭐라고 했지?
Claude: (지민이라는 답)
(보낸 메시지 3개, 입력 NNN Token, 출력 NN Token)
```

프로그램을 **완전히 껐다가 다시 켰는데도** 이름을 맞힙니다. 기록이 변수가 아니라 DB에 있기 때문입니다.

**세 번째 실행: 새 대화.** 방 이름 `db-chat` → `/새대화` → `내 이름이 뭐라고 했지?` → `종료`

```text
'db-chat' 방에서 이전 대화 4개를 불러왔어요.
...
[db-chat] 나: /새대화
'db-chat' 방의 기록 4개를 지웠어요. 새 대화를 시작합니다.

[db-chat] 나: 내 이름이 뭐라고 했지?
Claude: (이름을 모른다는 취지의 답)
```

세 번째 실행에서 마지막 질문과 답이 다시 저장되어 `db-chat` 방에 2행이 남아 있습니다. 한 번 더 실행해서 방 이름 `db-chat`, `/새대화`, `종료`를 입력하면 지워집니다. SQL Editor로 확인합니다.

```sql
SELECT COUNT(*) FROM messages;
```

예상 결과: `5` (방1: 4행, 방2: 1행)

| 증상                                    | 원인과 해결                                                                                                                  |
| --------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `기록을 불러오지 못했어요: ...` 후 종료 | 조회 정책과 키를 확인합니다. `python check_supabase_secrets.py`로 키 형식도 확인합니다.                                      |
| `(경고) DB 저장에 실패했어요`           | 추가 정책(`temp_anon_insert`)이 없거나 연결 문제입니다.                                                                      |
| 두 번째 실행에서 이전 대화가 `0개`      | 방 이름을 다르게 입력했거나(철자, 공백) 저장이 안 되었습니다. `SELECT * FROM messages WHERE room = 'db-chat';`로 확인합니다. |

이번 브랜치에서 문법 오류가 없는지는 확인했지만, 서버와 Claude에 실제로 연결한 결과는 위 예상 결과로 적었습니다. 웹 화면(`streamlit_app.py`)에 연결하는 일은 브랜치 30(로그인·RLS)에서 사용자 구분과 함께 합니다.

### 자주 발생하는 오류

| 증상                                                        | 원인과 해결                                                                                             |
| ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `ModuleNotFoundError: No module named 'supabase'`           | 가상환경이 꺼져 있거나 설치하지 않았습니다. 프롬프트의 `(.venv)`와 `pip install supabase`를 확인합니다. |
| `KeyError: 'SUPABASE_URL'`                                  | `secrets.toml`에 항목이 없거나 이름이 다릅니다. `python check_supabase_secrets.py`를 실행해 봅니다.     |
| 연결 오류, 키 오류                                          | 주소나 키를 잘못 복사했거나 프로젝트가 일시 정지되었을 수 있습니다. 대시보드에서 확인합니다.            |
| 행이 `0`개로 나옴                                           | 해당 동작의 정책이 없습니다. `pg_policies` 확인 쿼리로 정책 3개를 확인합니다.                           |
| `new row violates row-level security policy`                | 추가 정책(`temp_anon_insert`)이 없거나 `to anon`이 빠졌습니다.                                          |
| `42501`                                                     | 권한(grant)이 정책보다 먼저 검사됩니다. 오류 내용을 확인합니다.                                         |
| `ImportError: cannot import name 'db_save_message'`         | `chatbot.py` 끝에 함수를 추가하지 않았거나 저장하지 않았습니다.                                         |
| `requirements.txt`에 `langchain-anthropicsupabase`처럼 붙음 | `echo`로 추가해서 줄바꿈이 빠졌습니다. VSCode에서 새 줄로 고칩니다.                                     |
| 삭제했는데 다른 방의 행도 사라짐                            | `.eq("room", ...)`를 빼먹었습니다. `.delete()`에는 항상 `.eq(...)`를 붙입니다.                          |
| 같은 행이 여러 번 저장됨                                    | `db_insert.py`를 여러 번 실행했습니다. `.delete().eq("room", "py-test")`로 지웁니다.                    |
| `IndexError: list index out of range`                       | `response.data`가 비어 있습니다. 조회 정책이나 저장 여부를 확인합니다.                                  |

### 확인 문제

**문제 1.** RLS가 켜져 있고 정책이 없는 표를 publishable 키로 `select` 했더니 오류 없이 빈 리스트가 돌아왔습니다. 왜 그렇습니까?

<details>
<summary>정답 보기</summary>

RLS가 켜져 있고 정책이 없으면 publishable 키로 접근한 요청에는 데이터가 하나도 돌아오지 않기 때문입니다. 연결과 키는 정상이고, 대시보드에서 행이 보이는 것은 관리자로 보고 있어서입니다. 정책을 만들어 권한을 주어야 합니다.

</details>

**문제 2.** 아래 SQL을 `supabase`로 바꿔 보세요.

```sql
SELECT role, content FROM messages WHERE room = '방1' ORDER BY id DESC LIMIT 2;
```

<details>
<summary>정답 보기</summary>

```python
response = (
    supabase.table("messages")
    .select("role, content")
    .eq("room", "방1")
    .order("id", desc=True)
    .limit(2)
    .execute()
)
```

</details>

**문제 3.** `.order("id", desc=True).limit(3)`으로 가져온 최근 3개를 Claude에게 보내려면 무엇을 해야 합니까?

<details>
<summary>정답 보기</summary>

최근 것이 먼저 오므로 `리스트.reverse()`로 **오래된 순서로 뒤집어서** 보냅니다. 대화는 오래된 것부터 보내야 하기 때문입니다.

</details>

**문제 4.** `.select("role, content")`로 가져온 `response.data`를 변환 없이 `ask_chain`에 넘길 수 있는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

행이 `{"role": ..., "content": ...}` 딕셔너리로 오고, 이것이 브랜치 25부터 쓰던 메시지 모양과 똑같기 때문입니다.

</details>

**문제 5.** `supabase.table("messages").delete().execute()`처럼 `.eq(...)` 없이 실행하면 어떻게 됩니까?

<details>
<summary>정답 보기</summary>

`WHERE`가 없는 `DELETE`와 같아서 조건에 맞는 행이 아니라 **표의 모든 행**이 대상이 됩니다. (정책이 허용하는 행 범위 안에서.) 항상 `.eq(...)` 같은 조건을 붙입니다.

</details>

**문제 6.** 이번 브랜치에서 임시 정책 `to anon using (true)`를 쓴 것의 위험은 무엇이며, 언제 바꿉니까?

<details>
<summary>정답 보기</summary>

프로젝트 주소와 publishable 키를 아는 사람은 누구나 `messages` 표를 읽고 쓸 수 있게 됩니다. 그래서 임시로만 쓰고, 키를 공개하지 않으며, 표에 민감한 내용을 넣지 않습니다. 브랜치 30에서 로그인을 붙이면서 이 정책을 지우고 사용자별 정책으로 바꿉니다.

</details>

### 핵심 정리

- `supabase` 패키지의 `create_client(주소, 키)`로 연결하고, `.table().select().eq().order().limit().execute()`처럼 SQL을 쪼갠 모양으로 씁니다. `.execute()`를 해야 요청이 나가고, 결과는 `response.data`(행 딕셔너리의 리스트)입니다.
- RLS가 켜져 있고 정책이 없으면 키로 접근해도 행이 0개로 돌아옵니다. 이것이 안전한 기본값이고, 정책으로 필요한 만큼만 권한을 줍니다.
- 이번에는 `anon`에게 조회·추가·삭제를 허용하는 **임시 정책**과 publishable 키를 선택했습니다. secret 키는 RLS를 건너뛰는 백엔드 전용이라 쓰지 않았습니다. 임시 정책은 브랜치 30에서 사용자별 정책으로 바꿉니다.
- `insert`는 딕셔너리(키 = 열 이름)로 저장하고, `delete`에는 항상 `.eq(...)`를 붙입니다.
- `.select("role, content")`로 가져온 행은 메시지 모양 그대로라서 Claude에게 바로 보낼 수 있습니다. 최근 n개는 `desc=True` + `limit`로 가져온 뒤 `.reverse()`로 뒤집습니다.
- 저장·조회·삭제는 `chatbot.py`의 `db_save_message`, `db_load_messages`, `db_delete_room`으로 묶고, `supabase` 클라이언트를 인자로 받습니다.
- DB에 저장하면 프로그램을 껐다 켜도 기억합니다. 답이 성공한 뒤에만 저장해서 질문만 남는 일을 막습니다.
- 다음 브랜치(30)에서는 로그인과 RLS(사용자별 정책)를 배웁니다. (강사 제공)
