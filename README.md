## 27. DB 개념 + Supabase

> 브랜치: `27` / 학습 시간: 2시간

### 목표

- 파일(`chat_history.json`)에 대화를 저장할 때 생기는 문제(동시에 저장하면 한쪽이 덮어써져 사라짐)를 직접 재현해 봅니다.
- DB(데이터베이스)의 기본 단어인 표(table), 행(row), 열(column)을 이해하고, 대화 기록이 어떤 표가 되는지 그려 봅니다.
- Supabase 계정과 프로젝트를 만들고, 화면(Table Editor)에서 `messages` 표를 만듭니다.
- 행을 직접 넣어 보고, 필터로 **방1의 행만** 골라 봅니다.
- Supabase 연결 정보(프로젝트 주소, publishable 키)를 `.streamlit/secrets.toml`에 안전하게 보관하고 형식을 점검합니다.

### 핵심 개념

| 개념                              | 설명                                                                                                                                       |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| 파일 저장의 한계                  | 파일은 통째로 읽고 통째로 씁니다. 두 사람이 같은 시각에 읽어 각자 더한 뒤 저장하면 나중에 저장한 쪽이 먼저 저장한 쪽을 덮어씁니다.         |
| DB(데이터베이스)                  | 데이터를 표로 정리해 저장하는 별도의 서버입니다. 필요한 행만 읽고 쓰고, 동시 요청도 알아서 처리합니다.                                     |
| 표(table)                         | 같은 종류의 데이터 묶음입니다. 엑셀 시트와 비슷합니다. 예: `messages`                                                                      |
| 열(column)                        | 표의 세로 칸(항목 이름)입니다. 예: `room`, `role`, `content`                                                                               |
| 행(row)                           | 표의 가로 한 줄(데이터 하나)입니다. 예: 메시지 하나                                                                                        |
| 기본 키(primary key)              | 행 하나를 구별하는 번호표입니다. `id` 열이 맡습니다.                                                                                       |
| `bigint` / `text` / `timestamptz` | 큰 정수 / 글 / 시각의 타입입니다. `id`는 `bigint`, `created_at`은 `timestamptz`, 우리가 추가한 열은 `text`입니다.                          |
| Supabase                          | 데이터베이스(Postgres)를 웹 화면으로 쓸 수 있게 해 주는 서비스입니다.                                                                      |
| Table Editor                      | Supabase 화면에서 표를 만들고 행을 넣고 보는 도구입니다.                                                                                   |
| RLS (행 수준 보안)                | 표에 켜 두면 **정책(policy)을 추가하기 전까지** 키로 접근하는 요청에 행이 하나도 안 나옵니다. Table Editor는 표를 만들 때 자동으로 켭니다. |
| Publishable 키                    | `sb_publishable_...` 모양입니다. 권한이 낮고 RLS의 적용을 받습니다.                                                                        |
| Secret 키                         | `sb_secret_...` 모양입니다. 권한이 높고 RLS를 건너뜁니다. **백엔드 전용이고 Git에는 절대 넣지 않습니다.**                                  |
| `os.remove("파일 이름")`          | 파일을 지웁니다. `import os`로 가져옵니다.                                                                                                 |
| `딕셔너리.get("이름", 기본값)`    | 그 이름이 있으면 값을, 없으면 기본값을 돌려줍니다. 없어도 오류가 나지 않습니다.                                                            |
| `글.endswith("끝")`               | 글이 그 끝말로 **끝나면** `True`입니다. (`startswith`의 반대편)                                                                            |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 27
git branch
```

예상 결과:

```text
On branch 26
nothing to commit, working tree clean
Switched to a new branch '27'
  01
  ...
  26
* 27
  main
```

### 실습 2. 파일 저장의 문제: 두 사람이 동시에 저장하면

Claude를 호출하지 않으므로 비용이 들지 않습니다. 프로젝트 최상위 폴더에 `file_problem.py`를 만듭니다.

```python
# 파일 저장의 문제: 두 사람이 동시에 저장하면 한쪽이 사라진다

import json
import os

file_name = "demo_history.json"


def read_file():
    with open(file_name, "r", encoding="utf-8") as file:
        return json.load(file)


def write_file(data):
    with open(file_name, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False)


write_file([])

data_a = read_file()
data_b = read_file()

data_a.append({"user": "A", "text": "안녕하세요"})
data_b.append({"user": "B", "text": "반갑습니다"})

write_file(data_a)
write_file(data_b)

result = read_file()

print("A가 1개, B가 1개를 저장했으니 2개여야 합니다.")
print("실제 저장된 메시지 수:", len(result))

for item in result:
    print(item["user"], ":", item["text"])

os.remove(file_name)
print("실습 파일을 지웠어요.")
```

```bash
python file_problem.py
```

실행 결과(같은 코드를 실행해 확인한 출력):

```text
A가 1개, B가 1개를 저장했으니 2개여야 합니다.
실제 저장된 메시지 수: 1
B : 반갑습니다
실습 파일을 지웠어요.
```

- A와 B가 **같은 시각에 파일을 읽어서**(`data_a`, `data_b`) 각자 한 줄씩 더한 뒤 차례로 통째로 저장했습니다. 나중에 저장한 B가 먼저 저장한 A의 내용을 지웠습니다.
- 실행 중간에 멈춰서 `demo_history.json`이 남으면 `git status`에 보이니 직접 지웁니다.

| 항목               | 파일(`chat_history.json`)                               | DB(데이터베이스)                                      |
| ------------------ | ------------------------------------------------------- | ----------------------------------------------------- |
| 저장·읽기          | 파일 **통째로** 읽고 통째로 씀                          | 필요한 **행만** 읽고 씀                               |
| 여럿이 동시에 씀   | 위처럼 덮어써서 내용이 사라질 수 있음                   | 동시 요청을 DB가 알아서 처리함                        |
| 사용자·대화방 구분 | 직접 구조를 설계해야 함                                 | 열(column)로 구분해 골라 읽음                         |
| 배포했을 때        | `.gitignore`에 넣어 둔 파일이라 배포 서버에는 아예 없음 | 인터넷의 별도 서버에 있어 어디서든 같은 데이터를 읽음 |

우리 대화 기록은 이런 `messages` 표가 됩니다. `room` 열이 브랜치 25의 `session_id`에 해당하고, "방1의 행만 가져와라"가 `get_history`가 하던 일입니다.

| id  | room | role      | content                    |
| --- | ---- | --------- | -------------------------- |
| 1   | 방1  | user      | 안녕, 내 이름은 지민이야.  |
| 2   | 방1  | assistant | 안녕하세요, 지민 님!       |
| 3   | 방2  | user      | 영어 단어 apple 뜻이 뭐야? |

### 실습 3. Supabase 가입과 프로젝트 만들기

브라우저에서 진행합니다. 아래 내용은 [Supabase 요금제 페이지](https://supabase.com/pricing)와 공식 문서 예시를 확인한 것이고(2026년 12월 기준), 화면은 직접 열어 본 것이 아니라 버튼 이름이 조금 다를 수 있습니다.

- 무료 플랜은 월 $0이고, 활성 프로젝트는 최대 2개, 프로젝트당 데이터베이스 크기는 500MB입니다. 무료 프로젝트는 1주일 동안 활동이 없으면 일시 정지(pause)되고, 필요할 때 다시 켤 수 있습니다.
- 프로젝트를 만들 때는 이름, **데이터베이스 비밀번호**, 지역을 정합니다. 비밀번호는 프로젝트를 만든 뒤 대시보드가 다시 보여 주지 않으므로 **만들 때 따로 적어 둡니다.** (채팅, 코드, README, Git에는 넣지 않습니다.)

1. `https://supabase.com/dashboard`에서 가입(GitHub 계정으로 가입 가능)하거나 로그인합니다.
2. 조직(Organization)이 없으면 이름을 정해 만듭니다. 나중에 바꿀 수 있습니다.
3. **New project**를 누르고 입력합니다.

| 항목              | 값                                             |
| ----------------- | ---------------------------------------------- |
| Name              | `ai-chat-studio`                               |
| Database Password | 직접 만든 길고 안전한 비밀번호                 |
| Region            | 한국과 가까운 지역 (목록에 서울이 있으면 서울) |
| 요금제            | 무료(Free, $0)                                 |

4. **Create new project**를 누르고 준비가 끝날 때까지 기다립니다.

### 실습 4. `messages` 표 만들기

표를 만드는 순서는 [Supabase 표 문서](https://supabase.com/docs/guides/database/tables)에 나옵니다.

1. 프로젝트를 열고 왼쪽 메뉴에서 **Table Editor**를 엽니다.
2. **New table**을 누르고 이름에 `messages`를 입력합니다.
3. `id`와 `created_at`은 에디터가 만든 그대로 둡니다. (`id`는 `bigint` 기본 키로 행마다 고유한 번호가 붙고, `created_at`은 `timestamptz`로 행이 만들어진 시각입니다.)
4. 열 세 개를 추가합니다. (`Add column`)

| 열        | 타입   | 들어갈 값               | 대응하는 것          |
| --------- | ------ | ----------------------- | -------------------- |
| `room`    | `text` | `방1`                   | `session_id`         |
| `role`    | `text` | `user` 또는 `assistant` | `message["role"]`    |
| `content` | `text` | 메시지 글               | `message["content"]` |

5. **Save**를 누릅니다.
6. 열이 `id`, `created_at`, `room`, `role`, `content` **다섯 개**인지 확인합니다. 아직 행은 없어서 비어 있는 것이 정상입니다.

보안 설정(RLS)은 끄지 않고 그대로 둡니다. 문서에 따르면 대시보드의 Table Editor는 만드는 표에 RLS를 자동으로 켭니다. RLS가 켜지면 정책(policy)을 추가하기 전까지 키로 접근하는 요청에 행이 하나도 돌려지지 않습니다. 그래서 안전하게 시작하지만, 브랜치 29에서 Python으로 읽고 쓸 때 그에 맞는 설정이 필요합니다.

### 실습 5. 행 넣고 방1만 골라 보기

Table Editor에서 `messages` 표를 열고 **Insert row**로 아래 3행을 하나씩 넣고 **Save**를 누릅니다. `id`와 `created_at`은 비워 둡니다. 저장하면 번호와 시각이 저절로 채워집니다.

| room | role      | content                    |
| ---- | --------- | -------------------------- |
| 방1  | user      | 안녕, 내 이름은 지민이야.  |
| 방1  | assistant | 안녕하세요, 지민 님!       |
| 방2  | user      | 영어 단어 apple 뜻이 뭐야? |

1. 표에 행이 **3개** 보이고 `id`, `created_at`이 저절로 채워져 있는지 확인합니다.
2. 표 위쪽의 **Filter**에서 `room` 열이 `방1`과 같다(equals)는 조건을 적용합니다.
3. 행이 **2개**(방1의 user, assistant)만 보여야 합니다. 이것이 브랜치 25의 `get_history(histories, "방1")`이 하던 일(방 번호로 그 방의 기록만 꺼내기)을 DB가 해 주는 모습입니다. 필터를 지우면 다시 3개가 보입니다.

- 열 머리글의 메뉴에서 정렬(sort)도 할 수 있습니다.
- 대시보드에서 모든 행이 보이는 것은 **관리자**로 보고 있기 때문입니다. 키를 쓰는 프로그램은 RLS 정책을 만들기 전에는 행을 못 봅니다.

### 실습 6. 연결 정보를 안전하게 보관하기

[Supabase API 키 문서](https://supabase.com/docs/guides/api/api-keys)에 따르면 키는 두 종류입니다.

| 키          | 모양                 | 권한 | 사용 위치                                        |
| ----------- | -------------------- | ---- | ------------------------------------------------ |
| Publishable | `sb_publishable_...` | 낮음 | 브라우저, 모바일 앱, CLI 같은 클라이언트 쪽 코드 |
| Secret      | `sb_secret_...`      | 높음 | 서버, Edge Functions, 작업 같은 백엔드 코드      |

- Publishable 키는 RLS의 적용을 받고, Secret 키는 RLS를 건너뜁니다.
- Secret 키는 브라우저, 배포하는 앱, 소스 관리(Git)에 절대 넣지 않습니다.
- 옛 키인 `anon`, `service_role`(`eyJ`로 시작)도 있지만 2027년 초 사용 중단 계획이 있다고 하니 새 키를 씁니다.
- **지금은 publishable 키만 보관합니다.** 어떤 키를 쓸지와 RLS 정책은 브랜치 29, 30에서 정합니다. Secret 키는 그때까지 복사하지 않습니다.

1. Supabase 대시보드에서 프로젝트를 열고 위쪽의 **Connect**를 누릅니다. 프로젝트 URL과 publishable 키가 나옵니다. (Settings > API Keys에서도 키를 볼 수 있습니다.)
2. 터미널에서 파일을 엽니다.

```bash
code .streamlit/secrets.toml
```

3. 기존 `ANTHROPIC_API_KEY = "..."` 줄은 그대로 두고, 맨 끝에 아래 두 줄을 추가합니다. 따옴표 안의 값은 복사한 실제 값으로 바꾸고 `Ctrl+S`로 저장합니다.

```toml
SUPABASE_URL = "https://여기에-프로젝트-주소.supabase.co"
SUPABASE_PUBLISHABLE_KEY = "sb_publishable_여기에-키"
```

프로젝트 최상위 폴더에 `check_supabase_secrets.py`를 만듭니다. 값을 출력하지 않고 형식만 검사합니다.

```python
# Supabase 연결 정보의 형식 점검 (값은 출력하지 않음)

import tomllib

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

url = secrets.get("SUPABASE_URL", "")
key = secrets.get("SUPABASE_PUBLISHABLE_KEY", "")

if url == "":
    print("SUPABASE_URL: 비어 있어요. secrets.toml에 추가해 주세요.")
elif url.startswith("https://") and url.endswith(".supabase.co"):
    print("SUPABASE_URL: OK")
else:
    print("SUPABASE_URL: 형식이 이상해요. https://...supabase.co 모양이어야 합니다.")

if key == "":
    print("SUPABASE_PUBLISHABLE_KEY: 비어 있어요. secrets.toml에 추가해 주세요.")
elif key.startswith("sb_secret_"):
    print("SUPABASE_PUBLISHABLE_KEY: 위험! secret 키입니다. 지금은 publishable 키를 넣어 주세요.")
elif key.startswith("sb_publishable_"):
    print("SUPABASE_PUBLISHABLE_KEY: OK (publishable 키 형식)")
else:
    print("SUPABASE_PUBLISHABLE_KEY: 형식을 알 수 없어요. sb_publishable_ 로 시작하는 키인지 확인해 주세요.")
```

```bash
python check_supabase_secrets.py
git status
```

예상 결과(가짜 값으로 네 가지 경우를 실행해 확인했습니다):

```text
SUPABASE_URL: OK
SUPABASE_PUBLISHABLE_KEY: OK (publishable 키 형식)
```

`git status`에는 `.streamlit/secrets.toml`이 **나오지 않아야** 합니다. 키 값을 채팅이나 README에 붙여넣지 않습니다. 배포한 앱(Community Cloud)에서 쓰려면 그 앱의 Secrets에도 같은 두 줄을 넣어야 하고, 이는 브랜치 29에서 합니다.

### 자주 발생하는 오류

| 증상                                            | 원인과 해결                                                                                                                                                            |
| ----------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 프로젝트를 만들 때 한도에 걸림                  | 무료 플랜은 활성 프로젝트가 2개까지입니다. 쓰지 않는 프로젝트를 정리하거나 일시 정지해야 합니다. 교육용은 다른 프로젝트와 데이터가 섞이지 않게 새 프로젝트로 만듭니다. |
| 데이터베이스 비밀번호를 잊어버림                | 만든 뒤에는 화면에 다시 보이지 않습니다. 문서에 따르면 대시보드에서 직접 다시 정할 수 있습니다.                                                                        |
| 프로젝트가 멈춰 있음                            | 무료 프로젝트는 1주일 동안 활동이 없으면 일시 정지됩니다. 대시보드에서 다시 켭니다.                                                                                    |
| Table Editor에서 열이 다섯 개가 아님            | `id`, `created_at`은 자동으로 만들어집니다. 우리가 추가할 열은 `room`, `role`, `content` 세 개(모두 `text`)입니다.                                                     |
| 행을 넣었는데 `id`, `created_at`이 비어 있음    | 두 열을 에디터가 만든 그대로 두지 않고 바꿨을 수 있습니다. 표를 지우고 다시 만듭니다.                                                                                  |
| 방1 필터 결과가 비어 있음                       | `room` 값에 공백이 섞였을 수 있습니다. 행의 `room` 값이 정확히 `방1`인지 확인합니다.                                                                                   |
| `check_supabase_secrets.py`에서 `비어 있어요`   | `secrets.toml`에 두 줄을 추가하지 않았거나 이름이 다릅니다. `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` 철자를 확인합니다.                                              |
| `위험! secret 키입니다`                         | `sb_secret_...` 키를 넣었습니다. publishable 키(`sb_publishable_...`)로 바꿉니다.                                                                                      |
| `git status`에 `.streamlit/secrets.toml`이 보임 | `.gitignore`에 `.streamlit/secrets.toml`이 없거나, 이미 추적 중이었던 파일입니다. 커밋하지 말고 알려 주세요.                                                           |
| `FileNotFoundError: .streamlit/secrets.toml`    | 프로젝트 최상위 폴더에서 실행하지 않았습니다. `cd`로 프로젝트 폴더로 이동합니다.                                                                                       |

### 확인 문제

**문제 1.** 두 사람이 같은 시각에 파일을 읽어 각자 한 줄씩 더하고 저장하면, 왜 한 줄만 남습니까?

<details>
<summary>정답 보기</summary>

파일은 통째로 읽고 통째로 덮어쓰기 때문입니다. 둘 다 "기존 내용"에서 출발해 자기 한 줄만 더한 파일을 만들었으므로, 나중에 저장한 쪽이 먼저 저장한 쪽의 내용을 덮어씁니다. DB는 필요한 행만 추가하고 동시 요청을 알아서 처리합니다.

</details>

**문제 2.** DB에서 표(table), 행(row), 열(column)은 각각 무엇입니까? `messages` 표를 예로 설명해 보세요.

<details>
<summary>정답 보기</summary>

표는 같은 종류의 데이터 묶음(`messages`), 열은 표의 세로 칸인 항목 이름(`room`, `role`, `content` 등), 행은 표의 가로 한 줄인 데이터 하나(메시지 하나)입니다.

</details>

**문제 3.** `id`와 `created_at` 열은 행을 넣을 때 직접 입력하지 않아도 되는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

에디터가 자동으로 채워지는 열로 만들었기 때문입니다. `id`는 기본 키로 행마다 고유한 번호가 붙고, `created_at`은 행이 만들어진 시각이 들어갑니다.

</details>

**문제 4.** Publishable 키와 Secret 키의 차이는 무엇입니까? 어느 쪽을 Git에 넣으면 안 됩니까?

<details>
<summary>정답 보기</summary>

Publishable 키(`sb_publishable_...`)는 권한이 낮고 RLS의 적용을 받으며 클라이언트 쪽에도 쓸 수 있습니다. Secret 키(`sb_secret_...`)는 권한이 높고 RLS를 건너뛰며 백엔드 전용입니다. **Secret 키는 브라우저, 배포하는 앱, Git에 절대 넣으면 안 됩니다.** 이번 브랜치에서는 `secrets.toml`에 publishable 키만 보관했고, `secrets.toml`은 `.gitignore`로 Git에서 제외됩니다.

</details>

**문제 5.** RLS가 켜진 표에서 정책(policy)이 없으면 키로 접근한 프로그램은 어떻게 됩니까? 대시보드에서는 왜 행이 보였습니까?

<details>
<summary>정답 보기</summary>

정책을 추가하기 전까지 키로 접근한 요청에는 행이 하나도 돌려지지 않습니다. 대시보드에서 행이 보인 것은 관리자로 보고 있기 때문입니다. 브랜치 29에서 Python으로 읽고 쓰려면 그에 맞는 설정이 필요합니다.

</details>

**문제 6.** Supabase 무료 플랜의 제한 세 가지를 말해 보세요.

<details>
<summary>정답 보기</summary>

활성 프로젝트는 최대 2개, 프로젝트당 데이터베이스 크기는 500MB, 무료 프로젝트는 1주일 동안 활동이 없으면 일시 정지됩니다. 일시 정지된 프로젝트는 다시 켤 수 있습니다.

</details>

### 핵심 정리

- 파일 저장은 통째로 읽고 쓰기 때문에 여러 명이 동시에 저장하면 한쪽이 덮어써져 사라질 수 있습니다. DB는 필요한 행만 읽고 쓰고, 동시 요청도 처리합니다.
- DB는 데이터를 표로 저장합니다. 표는 열(항목)과 행(데이터 하나)으로 이루어지고, `id` 기본 키가 행을 구별합니다.
- 대화 기록은 `messages` 표(`id`, `created_at`, `room`, `role`, `content`)로 저장합니다. `room`은 `session_id`, 방1의 행만 고르는 것은 `get_history`의 일입니다.
- Supabase 무료 플랜은 활성 프로젝트 2개, 500MB, 1주일 비활동 시 일시 정지입니다. 데이터베이스 비밀번호는 만들 때 따로 적어 둡니다.
- Table Editor로 표를 만들고, Insert row로 행을 넣고, Filter로 조건에 맞는 행만 봅니다. 표에는 RLS가 자동으로 켜집니다.
- 키는 Publishable(권한 낮음)과 Secret(권한 높음, 백엔드 전용)이 있고, Secret 키는 Git에 절대 넣지 않습니다. 연결 정보는 `.streamlit/secrets.toml`에 보관하고 `st.secrets`로 읽습니다.
- 다음 브랜치(28)에서는 SQL(표를 다루는 명령어)을 배웁니다. 브랜치 29에서 Python으로 저장·조회·삭제를 합니다.
