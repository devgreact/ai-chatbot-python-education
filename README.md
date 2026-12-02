## 30. 로그인과 사용자별 RLS

> 브랜치: `30` / 학습 시간: 4시간

### 목표

- Supabase **Auth**로 이메일과 비밀번호 회원가입·로그인을 Python에서 합니다.
- `messages` 표에 `user_id` 열을 더하고, 브랜치 29의 **임시 정책**을 지운 뒤 **사용자별 정책**으로 바꿉니다.
- 로그인하지 않은 사람, 사용자 1, 사용자 2로 접근해서 **서로의 대화가 분리되는지** 직접 확인합니다.
- `chatbot.py`의 저장 함수에 `user_id`를 반영하고 로그인 함수 세 개를 추가합니다.
- 터미널 챗봇과 웹 앱(`streamlit_app.py`)에 로그인을 붙이고, 웹 앱의 대화를 DB에 저장·불러오게 합니다.
- Streamlit Community Cloud에 새 앱을 만들어 **배포 환경에서도 같은 동작인지** 확인합니다.

### 핵심 개념

| 개념                                | 설명                                                                                                    |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------- |
| Supabase Auth                       | 가입한 사용자를 관리하는 기능입니다. 사용자는 `auth.users` 표에 저장됩니다.                             |
| `auth.sign_up({...})`               | 회원가입입니다. 이메일과 비밀번호를 딕셔너리로 넘깁니다.                                                |
| `auth.sign_in_with_password({...})` | 이메일·비밀번호 로그인입니다.                                                                           |
| `auth.sign_out()`                   | 로그아웃입니다. 로그아웃하면 클라이언트는 다시 publishable 키로 요청합니다.                             |
| `response.user.id`                  | 사용자의 **id**(uuid)입니다. 저장할 때 `user_id`로 씁니다.                                              |
| `response.session`                  | 로그인 상태 정보입니다. 이메일 확인이 켜져 있으면 가입 직후에는 없을 수 있습니다.                       |
| 로그인 정보 자동 첨부               | 로그인하면 그 클라이언트의 이후 요청에 로그인 정보가 **자동으로** 붙습니다.                             |
| 사용자마다 클라이언트               | 한 클라이언트를 여러 사람이 함께 쓰면 로그인 상태가 섞입니다. 사람마다 따로 만듭니다.                   |
| `uuid`                              | `3f2a...`처럼 생긴 긴 id 형식입니다.                                                                    |
| `references auth.users`             | 이 열의 값은 **실제 가입한 사용자의 id**여야 합니다.                                                    |
| `not null`                          | 비워 둘 수 없는 열입니다.                                                                               |
| `create index`                      | 열로 찾는 속도를 높입니다. 정책이 비교하는 열에 만듭니다.                                               |
| `auth.uid()`                        | 지금 요청한 로그인 사용자의 id입니다. 로그인하지 않은 요청에서는 `null`이라 비교가 참이 되지 않습니다.  |
| `(select auth.uid())`               | 행마다 함수를 부르지 않고 한 번만 계산하게 하는 권장 모양입니다.                                        |
| `to authenticated`                  | 로그인한 요청에만 적용하는 정책입니다. `to`를 빼면 `anon`까지 포함됩니다.                               |
| `using` / `with check`              | `using`은 대상이 될 행의 조건(조회·삭제), `with check`는 넣을 새 행의 조건(추가)입니다.                 |
| `AuthError`                         | 로그인·가입 오류의 **공통 부모**입니다. `AuthApiError`와 `AuthInvalidCredentialsError`를 모두 잡습니다. |
| `st.form("이름")`                   | 입력칸 여러 개를 묶어서 버튼을 눌렀을 때 한꺼번에 보냅니다.                                             |
| `form_submit_button("글자")`        | 폼 안의 버튼입니다. 눌렀으면 `True`입니다.                                                              |
| `type="password"`                   | 입력한 글자를 가립니다.                                                                                 |
| `st.stop()`                         | 그 줄에서 화면 그리기를 멈춥니다. 로그인 전에는 챗봇 화면이 나타나지 않습니다.                          |
| `try / except / else`               | `else`는 오류가 나지 않았을 때만 실행됩니다.                                                            |
| `st.session_state.pop("키", None)`  | 키를 지웁니다. 키가 없어도 오류가 나지 않습니다.                                                        |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 30
git branch
```

예상 결과:

```text
On branch 29
nothing to commit, working tree clean
Switched to a new branch '30'
  01
  ...
  29
* 30
  main
```

### 질문과 답변

**Q. 잠시 과정이 무엇이 남았지?**

A. 현재 브랜치 30 안에서는 이메일 확인 설정, Python 회원가입·로그인, `user_id` 열, 사용자별 정책, 두 사용자 확인, 함수 정리, 웹 앱 연결, 배포 확인, README가 남아 있었습니다. 전체로는 브랜치 01~29를 마쳤고, 이후는 다음과 같습니다.

| 구간  | 내용                                                                                              |
| ----- | ------------------------------------------------------------------------------------------------- |
| 31~34 | Structured Output, Generative UI, Tool Calling, 여러 도구·오류 처리                               |
| 35~39 | RAG 개념과 문서 처리, Embedding+pgvector, 유사도 검색·답변, 출처·검색 실패 처리, Multimodal(선택) |
| 40~43 | Workflow+LangGraph, 분기·반복, AI Agent, Sub-Agent                                                |
| 44~46 | LangSmith, Evaluation·Guardrails, MCP(시연)                                                       |
| 47~49 | 기획, 구현 I·II                                                                                   |
| 50~51 | 점검·시연 준비, 배포·시연                                                                         |

미리 정할 것은 수강생 API 키 배포 방식(브랜치 51 전), Embedding 제공자(브랜치 36 전)입니다.

### 실습 2. 로그인 방식 정하기와 이메일 확인 끄기

| 선택        | 결정                                                                                                                                                                                                                                                   |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 로그인 방식 | **이메일 + 비밀번호**. 추가 설정이 거의 없고 Python 코드로 바로 실습할 수 있습니다. (이메일 링크는 메일 수신과 리다이렉트 설정이, 소셜 로그인은 외부 서비스 앱 등록이 필요합니다.)                                                                     |
| 이메일 확인 | **실습 동안만 끄기**. [Supabase 문서](https://supabase.com/docs/guides/auth/passwords)에 따르면 호스팅된 프로젝트는 이메일 확인이 기본으로 켜져 있습니다. 켜져 있으면 가입 후 메일의 링크를 눌러야 하는데, 실습용 가짜 주소는 메일을 받을 수 없습니다. |

1. Supabase 대시보드에서 프로젝트를 엽니다.
2. **Authentication**에서 로그인 방식 설정(**Sign In / Providers** 또는 **Providers**)의 **Email**을 엽니다.
3. **Confirm email** 스위치를 끄고 **Save**를 누릅니다.

메뉴 이름은 대시보드 개편에 따라 조금 다를 수 있습니다.

> **주의:** 이 설정은 실습용입니다. 실제 서비스를 열기 전에 다시 켤지 브랜치 51에서 정합니다.

### 실습 3. Python으로 회원가입과 로그인

프로젝트 최상위 폴더에 `auth_test.py`를 만듭니다.

```python
# 회원가입, 로그아웃, 로그인 (터미널 실습)

import tomllib
from supabase import create_client
from supabase_auth.errors import AuthApiError

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

email = "student1@example.com"
password = "test1234"

try:
    response = supabase.auth.sign_up({"email": email, "password": password})
    print("가입 성공:", response.user.email)
    print("사용자 id:", response.user.id)
    print("로그인 상태 정보가 있나요?", response.session is not None)
except AuthApiError as e:
    print("가입 실패:", e)

supabase.auth.sign_out()
print("로그아웃했어요.")

try:
    response = supabase.auth.sign_in_with_password({"email": email, "password": password})
    print("로그인 성공:", response.user.email)
    print("같은 사용자 id인가요?", response.user.id)
except AuthApiError as e:
    print("로그인 실패:", e)
```

```bash
python auth_test.py
```

예상 결과(`id`는 다릅니다):

```text
가입 성공: student1@example.com
사용자 id: 3f2a...(긴 문자열)
로그인 상태 정보가 있나요? True
로그아웃했어요.
로그인 성공: student1@example.com
같은 사용자 id인가요? 3f2a...(위와 같은 문자열)
```

- **한 번만** 실행합니다. 같은 이메일로 다시 실행하면 가입 단계에서 실패할 수 있습니다.
- `로그인 상태 정보가 있나요?`가 `False`면 이메일 확인이 아직 켜져 있다는 뜻일 수 있습니다.
- `user`, `session` 속성 이름은 설치된 패키지(2.34.1)에서 확인했습니다. 서버에 실제로 가입하는 결과는 위 예상으로 적었습니다.
- 대시보드 **Authentication → Users**에서 가입한 사용자를 볼 수 있습니다.
- 이 예제의 `except AuthApiError`는 **서버가 거절한 경우**만 잡습니다. 이메일이나 비밀번호가 비어 있을 때 나는 오류는 못 잡는다는 점은 아래 **자주 발생하는 오류**와 실습 8~9에서 다룹니다.

### 실습 4. `user_id` 열 추가

사용자별 정책은 "이 행의 주인이 요청한 사람과 같은가"를 비교합니다. 그러려면 행마다 주인의 id를 적어 둘 열이 필요합니다.

기존 행은 주인이 없어서 `not null` 열을 추가할 수 없고, 사용자별 정책 아래에서는 아무에게도 보이지 않습니다. 모두 실습용 데이터라 지웁니다. 아래 `DELETE`는 **표 전체**를 지우는 의도적인 경우이고, 지우기 전에 `SELECT`로 먼저 확인합니다. SQL Editor에서 **하나씩** 실행합니다.

```sql
SELECT id, room, role, content FROM messages ORDER BY id ASC;
```

```sql
DELETE FROM messages;
```

```sql
ALTER TABLE messages
ADD COLUMN user_id uuid NOT NULL REFERENCES auth.users;

CREATE INDEX messages_user_id_idx ON messages (user_id);
```

확인합니다. **`table_schema = 'public'`을 꼭 넣습니다.**

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = 'messages'
ORDER BY ordinal_position;
```

예상 결과: 6행.

| column_name | data_type                | is_nullable |
| ----------- | ------------------------ | ----------- |
| id          | bigint                   | NO          |
| created_at  | timestamp with time zone | NO          |
| room        | text                     | YES         |
| role        | text                     | YES         |
| content     | text                     | YES         |
| user_id     | uuid                     | NO          |

스키마를 지정하지 않으면 Supabase 내부의 `realtime.messages`(`payload`, `event`, `private` 등)까지 섞여 17행이 나옵니다. 이름이 같은 표가 여러 스키마에 있을 수 있기 때문입니다.

> 이 단계부터 브랜치 29의 `db_chat.py`와 옛 `db_save_message`는 `user_id`가 없어서 저장에 실패합니다. 실습 7~8에서 고칩니다.

### 실습 5. 임시 정책을 지우고 사용자별 정책 만들기

[RLS 문서](https://supabase.com/docs/guides/database/postgres/row-level-security)에 따르면 `to`를 빼면 `public`, 즉 `anon`까지 포함되므로 항상 역할을 적습니다. 또 `auth.uid()`는 `(select auth.uid())`로 감싸 쓰면 행마다 부르지 않고 한 번만 계산합니다.

```sql
drop policy "temp_anon_select" on messages;
drop policy "temp_anon_insert" on messages;
drop policy "temp_anon_delete" on messages;
```

```sql
create policy "own_select"
on messages for select
to authenticated
using ( (select auth.uid()) = user_id );

create policy "own_insert"
on messages for insert
to authenticated
with check ( (select auth.uid()) = user_id );

create policy "own_delete"
on messages for delete
to authenticated
using ( (select auth.uid()) = user_id );
```

고치기(`update`)는 쓰지 않으므로 정책을 만들지 않습니다.

```sql
SELECT policyname, cmd, roles FROM pg_policies WHERE tablename = 'messages';
```

예상 결과: 3행.

| policyname | cmd    | roles           |
| ---------- | ------ | --------------- |
| own_select | SELECT | {authenticated} |
| own_insert | INSERT | {authenticated} |
| own_delete | DELETE | {authenticated} |

이제 **로그인하지 않은 요청은 이 표에서 아무것도 보지 못합니다.** 브랜치 29의 임시 정책 위험이 해소되었습니다.

### 실습 6. 두 사용자로 분리 확인

패키지 코드에서 확인한 내용: 로그인하면 클라이언트가 그 사용자의 로그인 정보를 **이후 모든 요청에 자동으로 붙이고**, 로그아웃하면 다시 publishable 키로 돌아갑니다. 그래서 **사용자마다 클라이언트를 따로** 만듭니다.

프로젝트 최상위 폴더에 `rls_test.py`를 만듭니다. 사용자 2가 없으면 스스로 가입하므로 여러 번 실행해도 됩니다.

```python
# 사용자별 정책(RLS) 확인: 로그인 안 한 사람, 사용자 1, 사용자 2 (터미널 실습)

import tomllib
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthApiError

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

url = secrets["SUPABASE_URL"]
key = secrets["SUPABASE_PUBLISHABLE_KEY"]


def login_or_signup(email, password):
    client = create_client(url, key)
    try:
        response = client.auth.sign_in_with_password({"email": email, "password": password})
    except AuthApiError:
        response = client.auth.sign_up({"email": email, "password": password})
    return client, response.user.id


anon = create_client(url, key)
client1, id1 = login_or_signup("student1@example.com", "test1234")
client2, id2 = login_or_signup("student2@example.com", "test1234")

print("사용자 1 id:", id1)
print("사용자 2 id:", id2)
print("두 id가 다른가요?", id1 != id2)

print("\n[1] 로그인하지 않은 사람이 messages 조회")
response = anon.table("messages").select("*").execute()
print("보이는 행의 수:", len(response.data))

print("\n[2] 사용자 1이 자기 id로 저장")
row = {"room": "rls-test", "role": "user", "content": "사용자 1의 비밀 메시지", "user_id": id1}
response = client1.table("messages").insert(row).execute()
print("저장한 행의 수:", len(response.data))

print("\n[3] 사용자 2가 messages 조회")
response = client2.table("messages").select("*").execute()
print("보이는 행의 수:", len(response.data))

print("\n[4] 사용자 2가 사용자 1의 id로 저장 시도")
fake = {"room": "rls-test", "role": "user", "content": "남의 이름으로 저장", "user_id": id1}
try:
    client2.table("messages").insert(fake).execute()
    print("저장됐어요. (정책이 잘못되었어요)")
except APIError as e:
    print("막혔어요:", e.message)

print("\n[5] 사용자 2가 rls-test 방 삭제 시도")
response = client2.table("messages").delete().eq("room", "rls-test").execute()
print("지운 행의 수:", len(response.data))

print("\n[6] 사용자 1이 자기 메시지 조회 후 삭제")
response = client1.table("messages").select("content").execute()
print("보이는 행의 수:", len(response.data))
response = client1.table("messages").delete().eq("room", "rls-test").execute()
print("지운 행의 수:", len(response.data))
```

```bash
python rls_test.py
```

예상 결과(`id`는 다릅니다):

```text
사용자 1 id: 3f2a...
사용자 2 id: 9c71...
두 id가 다른가요? True

[1] 로그인하지 않은 사람이 messages 조회
보이는 행의 수: 0

[2] 사용자 1이 자기 id로 저장
저장한 행의 수: 1

[3] 사용자 2가 messages 조회
보이는 행의 수: 0

[4] 사용자 2가 사용자 1의 id로 저장 시도
막혔어요: new row violates row-level security policy for table "messages"

[5] 사용자 2가 rls-test 방 삭제 시도
지운 행의 수: 0

[6] 사용자 1이 자기 메시지 조회 후 삭제
보이는 행의 수: 1
지운 행의 수: 1
```

핵심은 [3], [4], [5]입니다. 사용자 2에게는 사용자 1의 행이 보이지 않고, 남의 이름으로 저장하지 못하고, 남의 행을 지우지도 못합니다. [5]에서 오류가 아니라 `0`이 나오는 것은 "조건에 맞는 행이 **보이지 않는** 것"이라서 정상입니다. [4]의 오류 문구는 서버 버전에 따라 조금 다를 수 있습니다.

### 실습 7. `chatbot.py`와 함수 테스트

`user_id`가 `not null`이라서 저장할 때 반드시 같이 넘겨야 합니다. 조회·삭제 함수는 **고치지 않습니다.** 정책이 내 행만 보이게 해 주기 때문입니다.

**① 기존 `db_save_message`를 아래로 통째로 바꿉니다.**

```python
def db_save_message(supabase, user_id, room, role, content):
    row = {"user_id": user_id, "room": room, "role": role, "content": content}
    response = supabase.table("messages").insert(row).execute()
    return response.data[0]["id"]
```

**② 파일 맨 끝에 추가합니다.**

```python
def auth_sign_up(supabase, email, password):
    response = supabase.auth.sign_up({"email": email, "password": password})
    return response.user.id


def auth_sign_in(supabase, email, password):
    response = supabase.auth.sign_in_with_password({"email": email, "password": password})
    return response.user.id


def auth_sign_out(supabase):
    supabase.auth.sign_out()
```

`auth_` 함수는 사용자 **id**를 돌려줍니다. 실패(`AuthError`)는 함수 안에서 잡지 않고 부르는 쪽에서 잡습니다. 그래야 화면에 맞는 안내를 보여 줄 수 있습니다.

`db_functions_test.py`를 전체 교체합니다.

```python
# db_ 함수와 auth_ 함수 테스트 (터미널 실습)

import tomllib
from supabase import create_client
from chatbot import (
    auth_sign_in,
    auth_sign_out,
    db_delete_room,
    db_load_messages,
    db_save_message,
)

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

user_id = auth_sign_in(supabase, "student1@example.com", "test1234")
print("로그인한 사용자 id:", user_id)

room = "func-test"

db_save_message(supabase, user_id, room, "user", "함수로 저장한 질문")
db_save_message(supabase, user_id, room, "assistant", "함수로 저장한 답")

messages = db_load_messages(supabase, room)
print("불러온 메시지 수:", len(messages))
print(messages)

deleted = db_delete_room(supabase, room)
print("지운 메시지 수:", deleted)

print("지운 뒤 메시지 수:", len(db_load_messages(supabase, room)))

auth_sign_out(supabase)
print("로그아웃 뒤 조회:", len(db_load_messages(supabase, room)))
```

```bash
python db_functions_test.py
```

예상 결과:

```text
로그인한 사용자 id: 3f2a...
불러온 메시지 수: 2
[{'role': 'user', 'content': '함수로 저장한 질문'}, {'role': 'assistant', 'content': '함수로 저장한 답'}]
지운 메시지 수: 2
지운 뒤 메시지 수: 0
로그아웃 뒤 조회: 0
```

마지막 줄은 로그아웃하면 다시 로그인하지 않은 요청이 되어 정책 때문에 아무것도 보이지 않는다는 확인입니다.

### 실습 8. 터미널 챗봇에 로그인 연결

`db_chat.py`를 전체 교체합니다. 이메일이나 비밀번호가 비어 있을 때 나는 오류도 잡도록 **`AuthError`**로 잡습니다.

```python
# 로그인하는 터미널 챗봇 (대화 기록을 Supabase에 저장, 사용자별로 분리)

import sys
import tomllib
import anthropic
from postgrest.exceptions import APIError
from langchain_anthropic import ChatAnthropic
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    add_message,
    ask_chain,
    auth_sign_in,
    auth_sign_out,
    auth_sign_up,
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

print("1. 로그인  2. 회원가입")
choice = input("선택 (1 또는 2): ").strip()
email = input("이메일: ").strip()
password = input("비밀번호 (6자 이상): ").strip()

try:
    if choice == "2":
        user_id = auth_sign_up(supabase, email, password)
    else:
        user_id = auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인(가입)에 실패했어요:", e)
    sys.exit()

print("로그인했어요:", email)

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
        db_save_message(supabase, user_id, room, "user", question)
        db_save_message(supabase, user_id, room, "assistant", answer)
    except APIError as e:
        print("(경고) DB 저장에 실패했어요. 이 대화는 다음에 불러오지 못할 수 있어요:", e)

auth_sign_out(supabase)
print(f"\n로그아웃하고 마칩니다. 이 방의 메시지 개수: {len(messages)}")
```

세 번 실행합니다.

1. `student1@example.com`으로 로그인 → 방1 → `안녕, 내 이름은 지민이야.` → `종료`
2. `student2@example.com`으로 로그인 → 방1 → `내 이름이 뭐라고 했지?` → `종료`. 같은 `방1`인데 **이전 대화가 0개**로 불러와지고, Claude는 이름을 모릅니다.
3. 사용자 1로 다시 로그인 → 방1 → 이전 대화 2개가 보이고, `/새대화`는 **사용자 1의 2개만** 지웁니다.

SQL Editor는 관리자라서 모든 사용자의 행이 보입니다. 사용자 2의 `방1` 행이 남아 있는지 확인할 수 있습니다.

```sql
SELECT user_id, room, role, content FROM messages ORDER BY id ASC;
```

### 실습 9. 웹 앱에 로그인과 DB 연결

웹 앱에서는 세 가지를 지킵니다.

1. Supabase 클라이언트를 `st.session_state`에 넣어 **방문자마다 하나씩** 만듭니다. 모두가 함께 쓰면 한 사람의 로그인 상태가 다른 사람에게도 적용될 수 있습니다.
2. 로그인하지 않았으면 로그인 화면만 보이고 `st.stop()`으로 멈춥니다.
3. 로그아웃하면 화면의 대화(`messages`)를 `pop`으로 **삭제**합니다. 빈 리스트로 바꾸면 다음 로그인 때 DB에서 다시 불러오지 않습니다.

대화방 이름은 상수 `ROOM = "web"`입니다. 터미널 챗봇의 방과 섞이지 않습니다. 답이 **성공한 뒤에만** 저장하고, 기록을 지우면 DB의 `web` 방도 지웁니다. 입력이 비었을 때는 서버에 묻기 전에 안내하고, 인증 오류는 `AuthError`로 잡습니다.

`streamlit_app.py`의 최종 전체 코드입니다.

```python
from langchain_anthropic import ChatAnthropic
import anthropic
import streamlit as st
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    add_message,
    ask_chain_stream,
    ask_claude_stream,
    auth_sign_in,
    auth_sign_out,
    auth_sign_up,
    build_system_prompt,
    calculate_cost,
    db_delete_room,
    db_load_messages,
    db_save_message,
    limit_messages,
    personas,
)

st.set_page_config(page_title="AI Chat Studio", page_icon="💬")

ROOM = "web"

client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=st.secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

st.title("AI Chat Studio Python")
st.caption("Claude와 대화하는 챗봇입니다. 아래 입력창에 메시지를 입력해 대화를 시작해 보세요.")

# 방문자마다 Supabase 클라이언트를 하나씩 만듭니다. (모두가 함께 쓰면 로그인 상태가 섞입니다.)
if "supabase" not in st.session_state:
    st.session_state["supabase"] = create_client(
        st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_PUBLISHABLE_KEY"]
    )
supabase = st.session_state["supabase"]

if "user_id" not in st.session_state:
    st.session_state["user_id"] = None

if "email" not in st.session_state:
    st.session_state["email"] = ""

# 로그인하지 않았으면 로그인 화면만 보여 주고 여기서 멈춥니다.
if st.session_state["user_id"] is None:
    st.subheader("로그인")

    with st.form("login_form"):
        login_email = st.text_input("이메일")
        login_password = st.text_input("비밀번호 (6자 이상)", type="password")
        col_login, col_signup = st.columns(2)
        login_clicked = col_login.form_submit_button("로그인")
        signup_clicked = col_signup.form_submit_button("회원가입")

    if login_clicked or signup_clicked:
        if login_email.strip() == "" or login_password == "":
            st.error("이메일과 비밀번호를 모두 입력해 주세요.")
        else:
            try:
                if signup_clicked:
                    new_user_id = auth_sign_up(supabase, login_email.strip(), login_password)
                else:
                    new_user_id = auth_sign_in(supabase, login_email.strip(), login_password)
            except AuthError as e:
                st.error(f"로그인(가입)에 실패했어요: {e}")
            else:
                st.session_state["user_id"] = new_user_id
                st.session_state["email"] = login_email.strip()
                st.rerun()

    st.stop()

# 로그인한 뒤 처음 한 번, 내 대화 기록을 DB에서 불러옵니다.
if "messages" not in st.session_state:
    try:
        st.session_state["messages"] = db_load_messages(supabase, ROOM)
    except APIError as e:
        st.session_state["messages"] = []
        st.warning(f"기록을 불러오지 못했어요: {e}")

if "total_cost" not in st.session_state:
    st.session_state["total_cost"] = 0

if "total_input" not in st.session_state:
    st.session_state["total_input"] = 0

if "total_output" not in st.session_state:
    st.session_state["total_output"] = 0

with st.sidebar:
    st.caption(f"로그인: {st.session_state['email']}")

    if st.button("로그아웃"):
        auth_sign_out(supabase)
        st.session_state["user_id"] = None
        st.session_state["email"] = ""
        st.session_state.pop("messages", None)
        st.session_state["total_cost"] = 0
        st.session_state["total_input"] = 0
        st.session_state["total_output"] = 0
        st.rerun()

    st.header("챗봇 성격")
    persona_name = st.selectbox("성격을 고르세요", list(personas))

    engine = st.selectbox("엔진", ["Anthropic SDK", "LangChain"])

    limit_on = st.checkbox("기록 제한 사용", value=True)
    if limit_on:
        max_pairs = st.slider("보낼 최근 대화 수 (질문·답 쌍)", 1, 10, 3)
    else:
        max_pairs = None

    st.header("내 정보와 자료")
    user_name = st.text_input("내 이름 (선택)")
    reference = st.text_area("참고 자료 (선택)", height=150)
    st.caption(f"자료 글자 수: {len(reference)}")

    if len(reference) > 3000:
        st.warning("자료가 길면 질문할 때마다 비용이 커져요. 꼭 필요한 내용만 남겨 주세요.")

# 지난 대화를 먼저 그립니다.
for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

prompt = st.chat_input("메시지를 입력하세요")

# 새 질문은 지난 대화 아래에서 처리합니다.
if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        add_message(st.session_state["messages"], "user", question)

        with st.chat_message("user"):
            st.write(question)

        system_prompt = build_system_prompt(
            personas[persona_name], user_name.strip(), reference.strip()
        )
        usage = {}
        answer = ""
        error_message = ""

        try:
            with st.chat_message("assistant"):

                to_send = limit_messages(st.session_state.messages, max_pairs)

                if engine == "LangChain":
                    stream = ask_chain_stream(llm, to_send, system_prompt, usage=usage)
                else:
                    stream = ask_claude_stream(client, to_send, system_prompt, usage=usage)

                answer = st.write_stream(stream)

        except anthropic.AuthenticationError:
            error_message = "키가 올바르지 않아요. secrets.toml의 키를 확인해 주세요."
        except anthropic.NotFoundError:
            error_message = "모델 이름을 찾을 수 없어요. 모델 이름을 확인해 주세요."
        except anthropic.BadRequestError as e:
            error_message = f"요청이 잘못되었거나 사용 한도에 도달했어요. ({e.message})"
        except anthropic.APIConnectionError:
            error_message = "서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요."
        except anthropic.APIStatusError as e:
            error_message = f"API 오류가 발생했어요. 상태 코드: {e.status_code}"

        if error_message != "":
            st.session_state["messages"].pop()
            st.error(error_message + " 방금 질문은 취소되었습니다.")
        elif answer == "":
            st.session_state["messages"].pop()
            st.warning("답이 비어 있어요. 방금 질문은 취소되었습니다.")
        else:
            add_message(st.session_state["messages"], "assistant", answer)

            try:
                db_save_message(supabase, st.session_state["user_id"], ROOM, "user", question)
                db_save_message(supabase, st.session_state["user_id"], ROOM, "assistant", answer)
            except APIError as e:
                st.warning(f"DB 저장에 실패했어요. 이 대화는 다음에 불러오지 못할 수 있어요: {e}")

            cost = calculate_cost(usage["input_tokens"], usage["output_tokens"])
            st.session_state["total_cost"] = st.session_state["total_cost"] + cost
            st.session_state["total_input"] = st.session_state["total_input"] + usage["input_tokens"]
            st.session_state["total_output"] = st.session_state["total_output"] + usage["output_tokens"]

with st.sidebar:
    st.header("대화 정보")

    if st.button("대화 기록 지우기"):
        try:
            db_delete_room(supabase, ROOM)
        except APIError as e:
            st.error(f"기록을 지우지 못했어요: {e}")
        else:
            st.session_state["messages"] = []
            st.session_state["total_cost"] = 0
            st.session_state["total_input"] = 0
            st.session_state["total_output"] = 0
            st.rerun()

    col1, col2 = st.columns(2)
    col1.metric("메시지 개수", len(st.session_state["messages"]))
    col2.metric("누적 비용", f"${st.session_state['total_cost']:.8f}")

    st.write(f"누적 입력 Token: {st.session_state['total_input']}")
    st.write(f"누적 출력 Token: {st.session_state['total_output']}")
    st.caption("새로고침(F5)하면 로그인이 풀립니다. 대화는 저장되어 있어서 다시 로그인하면 불러옵니다.")
```

```bash
streamlit run streamlit_app.py
```

확인 순서와 예상 결과:

1. 처음에는 **로그인** 화면만 보입니다.
2. `student1@example.com`으로 로그인하면 챗봇 화면과 사이드바 맨 위의 `로그인: student1@example.com`, **로그아웃** 버튼이 보입니다.
3. 메시지를 보내면 답이 나오고, 같은 내용이 DB의 `web` 방에 저장됩니다.
4. F5로 새로고침하면 로그인 화면으로 돌아가고, 다시 로그인하면 3번의 대화가 보입니다.
5. 로그아웃 후 `student2@example.com`으로 로그인하면 대화가 비어 있습니다.
6. **대화 기록 지우기**를 누르면 화면과 DB의 `web` 방이 모두 지워집니다.

이 앱의 로그인·저장·불러오기·지우기 흐름을 가짜 로그인·DB 함수로 시험해서 확인했습니다. 실제 Supabase와 Claude에 연결한 결과는 위 예상입니다.

> **`AuthError`로 바꾼 이유:** 처음에는 `AuthApiError`만 잡았는데, 이메일이나 비밀번호가 비어 있으면 패키지가 서버에 보내기 전에 `AuthInvalidCredentialsError`를 내며, 이 오류는 `AuthApiError`가 아니라서 잡히지 않고 빨간 오류 화면이 떴습니다. 두 오류의 공통 부모가 `AuthError`입니다.

### 실습 10. 배포 확인

배포 환경에도 Supabase 값이 필요합니다. 키는 Git에 올리지 않으므로 Streamlit Community Cloud의 설정에 입력합니다. 공식 문서([앱 설정](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app/app-settings), [Secrets 관리](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management))의 안내입니다.

- 새로 배포할 때는 **Advanced settings**의 Secrets 칸에 로컬 `secrets.toml`의 내용을 붙여넣고 Save를 누릅니다.
- 배포된 앱의 비밀 값은 앱 설정(Settings)의 **Secrets** 탭에서 고칩니다.
- 문서에서 이미 배포된 앱의 **브랜치를 바꾸는 방법**과 **Secrets 저장 후 재시작이 필요한지**는 확인하지 못했습니다.

이번에는 기존 브랜치 24 앱을 그대로 두고 **브랜치 30으로 새 앱**을 만들었습니다.

1. `.streamlit/secrets.toml`의 내용 전체를 복사합니다. (항목: `ANTHROPIC_API_KEY`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`)
2. share.streamlit.io에서 **Create app**: Repository `devgreact/ai-chatbot-python-education`, Branch `30`, Main file path `streamlit_app.py`.
3. **Advanced settings**: Python 3.12, Secrets 칸에 1번 내용을 붙여넣고 Save → Deploy.
4. 배포 주소에서 실습 9의 확인 순서 1~5를 확인합니다.

> **주의:** Secrets 화면은 캡처해서 공유하지 않습니다. 키가 그대로 보입니다.

### 자주 발생하는 오류

| 증상                                                                                           | 원인과 해결                                                                                                                                                                 |
| ---------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `AuthInvalidCredentialsError: You must provide either an email or phone number and a password` | 이메일 또는 비밀번호가 비어 있습니다. 입력을 확인하고, 코드에서는 `AuthApiError`가 아니라 `AuthError`로 잡습니다. 폼 안에서는 비밀번호를 입력한 뒤 `Enter`로 제출해 봅니다. |
| `Email not confirmed`                                                                          | 실습 2의 **Confirm email**이 꺼지지 않았습니다.                                                                                                                             |
| 가입 후 `session`이 `None`                                                                     | 이메일 확인이 켜져 있습니다.                                                                                                                                                |
| `column "user_id" contains null values`                                                        | `DELETE FROM messages;`를 먼저 하지 않았습니다.                                                                                                                             |
| `information_schema` 결과가 17행                                                               | `table_schema = 'public'` 조건이 없어서 `realtime.messages` 같은 다른 스키마의 같은 이름 표까지 나왔습니다.                                                                 |
| `policy ... already exists` / `does not exist`                                                 | 이미 만들었거나 이미 지웠습니다. `pg_policies`로 현재 정책을 확인합니다.                                                                                                    |
| 로그인하지 않았는데 행이 보임                                                                  | 임시 정책(`temp_anon_...`)이 남아 있습니다.                                                                                                                                 |
| 사용자 2에게 사용자 1의 행이 보임                                                              | 임시 정책이 남았거나 `to authenticated`가 빠진 정책이 있습니다.                                                                                                             |
| `new row violates row-level security policy`                                                   | 다른 사용자의 id를 넘겼거나 로그인하지 않았습니다.                                                                                                                          |
| `TypeError: db_save_message() missing 1 required positional argument`                          | `user_id` 인자가 빠졌습니다. 인자 순서는 `supabase, user_id, room, role, content`입니다.                                                                                    |
| 웹 앱에서 다른 사람의 대화가 남아 보임                                                         | 로그아웃할 때 `messages`를 `pop`으로 지우지 않았습니다.                                                                                                                     |
| 배포 앱에서 `KeyError: 'SUPABASE_URL'`                                                         | Cloud Secrets에 항목이 빠졌거나 이름이 다릅니다.                                                                                                                            |
| 배포 시 `This repository does not exist` 등                                                    | 저장소 접근 권한(Linked accounts)과 브랜치 이름을 확인합니다.                                                                                                               |

### 확인 문제

**문제 1.** 사용자별 정책을 만들려면 `messages` 표에 왜 `user_id` 열이 필요합니까?

<details>
<summary>정답 보기</summary>

정책이 "이 행의 주인이 요청한 로그인 사용자와 같은가"를 `auth.uid()`와 행의 `user_id`로 비교하기 때문입니다. 행마다 주인의 id가 적혀 있어야 비교할 수 있습니다.

</details>

**문제 2.** 정책에서 `to authenticated`를 빼면 어떻게 됩니까?

<details>
<summary>정답 보기</summary>

`to`가 없는 정책은 `public`에 적용되어 로그인하지 않은 `anon`까지 포함됩니다. 그래서 항상 역할을 적습니다. (`auth.uid()`가 `null`이라 비교가 참이 되지는 않지만, 정책의 대상 범위가 넓어지는 것 자체가 위험한 습관입니다.)

</details>

**문제 3.** `using`과 `with check`는 각각 언제 쓰고, 조회·추가·삭제 정책에는 어느 것을 씁니까?

<details>
<summary>정답 보기</summary>

`using`은 **이미 있는 행**이 대상이 될 수 있는 조건이고, `with check`는 **새로 넣을 행**이 만족해야 하는 조건입니다. 조회와 삭제는 `using`, 추가는 `with check`를 씁니다.

</details>

**문제 4.** 사용자 2가 사용자 1의 방을 `delete`했더니 오류 없이 `0`개가 지워졌다고 나옵니다. 왜 그렇습니까?

<details>
<summary>정답 보기</summary>

정책 때문에 사용자 2에게는 사용자 1의 행이 **보이지 않으므로** 삭제 대상 자체가 0개이기 때문입니다. 오류가 아니라 "내 행 중 조건에 맞는 것이 없음"입니다.

</details>

**문제 5.** 웹 앱에서 Supabase 클라이언트를 모든 방문자가 함께 쓰면 왜 문제가 됩니까? 어떻게 해결했습니까?

<details>
<summary>정답 보기</summary>

로그인하면 그 클라이언트의 이후 모든 요청에 로그인 정보가 붙기 때문에, 한 사람이 로그인한 상태가 다른 방문자의 요청에도 적용될 수 있습니다. 클라이언트를 `st.session_state`에 넣어 **방문자마다 하나씩** 만들어 해결했습니다.

</details>

**문제 6.** 이메일을 비워 두고 로그인했더니 `AuthInvalidCredentialsError`로 빨간 오류 화면이 떴습니다. `except AuthApiError`로는 왜 잡히지 않았고, 어떻게 고칩니까?

<details>
<summary>정답 보기</summary>

`AuthInvalidCredentialsError`는 `AuthApiError`가 아니라 `AuthError`의 다른 자식 오류이기 때문입니다. 둘의 공통 부모인 `AuthError`로 잡고, 빈 입력은 서버에 묻기 전에 먼저 걸러서 안내합니다.

</details>

### 핵심 정리

- 사용자 관리는 Supabase Auth가 하고, Python에서는 `sign_up`, `sign_in_with_password`, `sign_out`으로 다룹니다. 로그인하면 그 클라이언트의 요청에 로그인 정보가 자동으로 붙습니다.
- 사용자별 분리는 `user_id` 열과 `auth.uid()` 비교 정책으로 합니다. 정책에는 `to authenticated`를 명시하고 `(select auth.uid())`로 감쌉니다.
- 임시 정책(`to anon using (true)`)은 지우고, 조회·추가·삭제 정책을 따로 만들었습니다. 조회·삭제 코드는 바꾸지 않아도 내 행만 다룹니다.
- 로그인하지 않은 요청과 다른 사용자는 행이 보이지 않고, 남의 이름으로 저장하거나 남의 행을 지울 수 없습니다.
- 웹 앱에서는 방문자마다 클라이언트를 따로 만들고, 로그아웃하면 화면의 대화를 지웁니다. 로그인·가입 오류는 `AuthError`로 잡습니다.
- 이메일 확인은 실습 동안만 껐습니다. 실제 서비스 전에 다시 켤지는 브랜치 51에서 정합니다.
- 다음 브랜치(31)는 Structured Output입니다.
