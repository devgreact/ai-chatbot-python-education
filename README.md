## 28. SQL

> 브랜치: `28` / 학습 시간: 2시간

### 목표

- Supabase **SQL Editor**를 열고 SQL을 실행합니다.
- `SELECT`로 원하는 열과 행만, 원하는 순서로 조회합니다. (`WHERE`, `ORDER BY`, `LIMIT`)
- `INSERT`로 행을 추가하고, `UPDATE`로 고치고, `DELETE`로 지웁니다.
- `WHERE`를 빼먹으면 어떤 일이 생기는지 **연습용 복사본 표**에서 안전하게 확인합니다.
- `COUNT`와 `GROUP BY`로 방별 메시지 수 같은 요약을 구합니다.
- 이번 브랜치는 브라우저에서만 진행하고 Python 파일은 만들지 않습니다. 브랜치 29에서 같은 일을 Python으로 합니다.

### 핵심 개념

| 개념                                  | 설명                                                                                                                                    |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| SQL                                   | DB에게 "이 표에서 이런 행을 가져와라/넣어라/고쳐라/지워라"라고 말하는 명령어입니다.                                                     |
| SQL Editor                            | Supabase 화면에서 SQL을 입력하고 실행하는 곳입니다. 왼쪽 메뉴 **SQL Editor** → **New query** → 입력 → **Run**(또는 `Ctrl+Enter`)입니다. |
| 세미콜론 `;`                          | SQL 명령 하나의 끝을 알립니다.                                                                                                          |
| 대문자 관례                           | `SELECT`, `FROM` 같은 명령어 단어는 대문자로 씁니다. (소문자도 동작하지만 읽기 쉽게 하려는 관례입니다.)                                 |
| `--` 주석                             | `--`로 시작하는 줄은 설명이라 실행되지 않습니다. 파이썬의 `#`과 같습니다.                                                               |
| `SELECT 열 FROM 표`                   | 표에서 열을 골라 보여 줍니다. `*`는 모든 열입니다.                                                                                      |
| `WHERE 조건`                          | 조건에 맞는 행만 고릅니다.                                                                                                              |
| `=` (하나)                            | SQL에서 "같다"입니다. 파이썬의 `==`와 다릅니다.                                                                                         |
| 작은따옴표 `'글'`                     | SQL의 글 값은 작은따옴표로 감쌉니다. 큰따옴표를 쓰지 않습니다.                                                                          |
| `AND`                                 | 두 조건을 모두 만족하는 행만 고릅니다.                                                                                                  |
| `ORDER BY 열 ASC/DESC`                | 그 열 기준으로 정렬합니다. `ASC`는 작은 것부터(생략하면 `ASC`), `DESC`는 큰 것부터입니다.                                               |
| `LIMIT 숫자`                          | 앞에서 그 숫자만큼만 가져옵니다.                                                                                                        |
| `INSERT INTO 표 (열들) VALUES (값들)` | 행을 추가합니다. 열 순서와 값 순서가 맞아야 하고, 자동으로 채워지는 `id`, `created_at`은 적지 않습니다.                                 |
| `''` (작은따옴표 두 번)               | 글 안의 작은따옴표를 쓰는 방법입니다. `I'm`은 `'I''m'`으로 적습니다.                                                                    |
| `UPDATE 표 SET 열 = 값 WHERE 조건`    | 조건에 맞는 행의 값을 바꿉니다.                                                                                                         |
| `DELETE FROM 표 WHERE 조건`           | 조건에 맞는 행을 지웁니다.                                                                                                              |
| **`WHERE`를 빼먹으면**                | `UPDATE`와 `DELETE`는 **표의 모든 행**이 대상이 됩니다. 가장 흔하고 무서운 SQL 실수입니다.                                              |
| 안전 습관                             | 고치거나 지우기 전에 **같은 `WHERE`로 `SELECT`를 먼저** 실행해 어떤 행이 걸리는지 확인합니다.                                           |
| `COUNT(*)`                            | 행이 몇 개인지 셉니다. 파이썬의 `len`과 비슷합니다.                                                                                     |
| `GROUP BY 열`                         | 그 열의 값이 같은 행끼리 묶어서 묶음마다 계산합니다.                                                                                    |
| `AS 이름`                             | 결과 열에 별명을 붙입니다.                                                                                                              |
| `CREATE TABLE 표 AS SELECT ...`       | 조회 결과를 새 표로 복사합니다.                                                                                                         |
| `DROP TABLE 표`                       | 표 **자체**를 없앱니다. 이름을 정확히 확인하고 씁니다.                                                                                  |
| RLS 켜기                              | SQL로 만든 표는 `ALTER TABLE 표 ENABLE ROW LEVEL SECURITY;`로 보안을 직접 켭니다.                                                       |

### 확인 방법에 대한 안내

이 섹션의 SQL들은 같은 데이터로 SQLite에서 실행해 결과를 확인했습니다. 이 브랜치에서 쓰는 기본 문법은 Supabase의 Postgres와 같지만, Supabase 화면에서 직접 실행한 결과는 아닙니다. `ALTER TABLE ... ENABLE ROW LEVEL SECURITY`는 Postgres 전용 명령이라 직접 실행해 확인하지 못했습니다. `id`는 중간에 건너뛸 수 있고 결과 열의 이름 표시는 화면에서 조금 다를 수 있습니다.

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 28
git branch
```

예상 결과:

```text
On branch 27
nothing to commit, working tree clean
Switched to a new branch '28'
  01
  ...
  27
* 28
  main
```

### 실습 2. SQL Editor 열고 첫 조회

[Supabase 문서](https://supabase.com/docs/guides/database/functions)의 안내에 따라 SQL Editor를 엽니다. SQL Editor로 가서 New query를 누르고 SQL을 입력한 뒤 Run을 누릅니다. `Ctrl+Enter`로도 실행됩니다.

```sql
-- messages 표의 모든 행, 모든 열 보기
SELECT * FROM messages;
```

예상 결과: 27단계에서 넣은 3행이 나오고, 열은 `id`, `created_at`, `room`, `role`, `content` 다섯 개입니다.

| id  | created_at | room | role      | content                    |
| --- | ---------- | ---- | --------- | -------------------------- |
| 1   | (시각)     | 방1  | user      | 안녕, 내 이름은 지민이야.  |
| 2   | (시각)     | 방1  | assistant | 안녕하세요, 지민 님!       |
| 3   | (시각)     | 방2  | user      | 영어 단어 apple 뜻이 뭐야? |

- `SELECT`는 "골라서 보여 줘", `*`는 "모든 열", `FROM messages`는 "`messages` 표에서"입니다.
- 표 이름을 틀리게 쓰면(`SELECT * FROM message;`) 표가 존재하지 않는다는 취지의 오류가 납니다. 오류가 나는 것을 확인한 뒤 `messages`로 고쳐 실행합니다.

### 실습 3. 골라서 조회하기

쿼리를 **하나씩** 실행합니다. (여러 개를 한꺼번에 쓰면 마지막 결과만 보일 수 있습니다.) 키워드는 항상 `SELECT → FROM → WHERE → ORDER BY → LIMIT` 순서로 씁니다.

**쿼리 1. 열 고르기**

```sql
SELECT room, role, content FROM messages;
```

예상 결과: 3행, 열은 `room`, `role`, `content` 세 개만 나옵니다.

**쿼리 2. 방1의 행만 (WHERE)**

```sql
SELECT * FROM messages WHERE room = '방1';
```

예상 결과: 2행(`id` 1, 2). 브랜치 25의 `get_history(histories, "방1")`이 하던 일입니다.

**쿼리 3. 조건 두 개 (AND)**

```sql
SELECT * FROM messages WHERE room = '방1' AND role = 'user';
```

예상 결과: 1행(`id` 1).

**쿼리 4. 최신순 정렬 (ORDER BY ... DESC)**

```sql
SELECT * FROM messages ORDER BY id DESC;
```

예상 결과: 3행이 `id` 3, 2, 1 순서로 나옵니다.

**쿼리 5. 최근 2개만 (ORDER BY + LIMIT)**

```sql
SELECT * FROM messages ORDER BY id DESC LIMIT 2;
```

예상 결과: 2행(`id` 3, 2). 브랜치 26의 `messages[-n:]`(최근 n개)과 같은 일입니다.

**쿼리 6. 방1에서 가장 최근 1개**

```sql
SELECT * FROM messages WHERE room = '방1' ORDER BY id DESC LIMIT 1;
```

예상 결과: 1행(`id` 2, 방1의 assistant `안녕하세요, 지민 님!`).

- 브랜치 29에서 기록을 불러올 때는 "방1의 행을 오래된 순서(`ORDER BY id ASC`)로 가져온다"가 기본 모양입니다. 대화는 오래된 것부터 Claude에게 보내야 하기 때문입니다.

### 실습 4. INSERT: 행 추가

```sql
INSERT INTO 표이름 (열1, 열2, 열3) VALUES ('값1', '값2', '값3');
```

- 열 이름 순서와 값 순서가 맞아야 하고, `id`와 `created_at`은 적지 않습니다. 자동으로 채워지는 열이기 때문입니다.

**쿼리 1. 행 하나 넣기**

```sql
INSERT INTO messages (room, role, content)
VALUES ('방1', 'user', '내 이름이 뭐라고 했지?');
```

**쿼리 2. 방1의 기록을 오래된 순서로 보기**

```sql
SELECT id, room, role, content FROM messages WHERE room = '방1' ORDER BY id ASC;
```

예상 결과: 3행.

| id  | room | role      | content                   |
| --- | ---- | --------- | ------------------------- |
| 1   | 방1  | user      | 안녕, 내 이름은 지민이야. |
| 2   | 방1  | assistant | 안녕하세요, 지민 님!      |
| 4   | 방1  | user      | 내 이름이 뭐라고 했지?    |

**쿼리 3. 행 두 개 한꺼번에 넣기 (작은따옴표 포함)**

```sql
INSERT INTO messages (room, role, content) VALUES
  ('방1', 'assistant', '지민 님이라고 하셨어요.'),
  ('방3', 'user', 'I''m fine, thanks.');
```

글 안의 작은따옴표는 두 번(`''`) 씁니다. 값을 감싸는 작은따옴표와 구별하려는 규칙입니다.

**쿼리 4. 전체 확인**

```sql
SELECT id, room, role, content FROM messages ORDER BY id ASC;
```

예상 결과: 6행.

| id  | room | role      | content                    |
| --- | ---- | --------- | -------------------------- |
| 1   | 방1  | user      | 안녕, 내 이름은 지민이야.  |
| 2   | 방1  | assistant | 안녕하세요, 지민 님!       |
| 3   | 방2  | user      | 영어 단어 apple 뜻이 뭐야? |
| 4   | 방1  | user      | 내 이름이 뭐라고 했지?     |
| 5   | 방1  | assistant | 지민 님이라고 하셨어요.    |
| 6   | 방3  | user      | I'm fine, thanks.          |

- 브랜치 29에서 Python이 하는 "메시지 저장"은 결국 이 `INSERT`와 같은 일입니다. `room`, `role`, `content`를 넣고 `id`, `created_at`은 DB가 채웁니다.

### 실습 5. UPDATE, DELETE와 WHERE의 중요성

```sql
UPDATE 표이름 SET 열 = '새 값' WHERE 조건;
DELETE FROM 표이름 WHERE 조건;
```

**`WHERE`가 없으면 표의 모든 행이 대상**입니다. 고치거나 지우기 전에 **같은 `WHERE`로 `SELECT`를 먼저** 실행해 어떤 행이 걸리는지 확인합니다. 행 하나를 정확히 가리킬 때는 기본 키인 `id`를 씁니다.

#### 1. 고치기

```sql
SELECT id, content FROM messages WHERE id = 4;
```

예상 결과: 1행(`내 이름이 뭐라고 했지?`). 그다음 고칩니다.

```sql
UPDATE messages SET content = '내 이름이 뭐지?' WHERE id = 4;
```

```sql
SELECT id, content FROM messages WHERE id = 4;
```

예상 결과: `내 이름이 뭐지?`로 바뀐 1행.

#### 2. 지우기

```sql
SELECT id, room FROM messages WHERE id = 6;
```

예상 결과: 1행(`id` 6, `방3`). 이 행을 지웁니다.

```sql
DELETE FROM messages WHERE id = 6;
```

```sql
SELECT id, room, role, content FROM messages ORDER BY id ASC;
```

예상 결과: **5행**(`id` 1~5)이 남습니다.

| id  | room | role      | content                    |
| --- | ---- | --------- | -------------------------- |
| 1   | 방1  | user      | 안녕, 내 이름은 지민이야.  |
| 2   | 방1  | assistant | 안녕하세요, 지민 님!       |
| 3   | 방2  | user      | 영어 단어 apple 뜻이 뭐야? |
| 4   | 방1  | user      | 내 이름이 뭐지?            |
| 5   | 방1  | assistant | 지민 님이라고 하셨어요.    |

#### 3. `WHERE`를 빼먹으면? (연습용 복사본에서)

진짜 표는 건드리지 않고 **복사본 표**에서 실수를 일부러 재현합니다.

**3-A. 복사본 만들기** (두 줄을 함께 실행)

```sql
CREATE TABLE practice_messages AS SELECT * FROM messages;
ALTER TABLE practice_messages ENABLE ROW LEVEL SECURITY;
```

- 첫 줄은 `messages`의 내용을 그대로 복사한 `practice_messages` 표를 만듭니다.
- 둘째 줄은 이 표의 보안(RLS)을 켭니다. [Supabase 표 문서](https://supabase.com/docs/guides/database/tables)에 따르면 SQL로 만든 표는 RLS를 직접 켜야 하고, 켜기 전에는 publishable 키를 가진 누구나 그 표를 읽고 쓸 수 있기 때문입니다. 연습용이어도 켜 두는 습관을 들입니다.

```sql
SELECT * FROM practice_messages;
```

예상 결과: 5행.

**3-B. `WHERE` 없이 지우기**

```sql
DELETE FROM practice_messages;
```

경고 창이 뜰 수도 있습니다. 연습용 표이니 확인하고 진행합니다.

```sql
SELECT * FROM practice_messages;
```

```sql
SELECT * FROM messages;
```

예상 결과: `practice_messages`는 **0행**(전부 사라짐), 진짜 `messages`는 **그대로 5행**입니다.

**3-C. 복사본 정리**

```sql
DROP TABLE practice_messages;
```

예상 결과: Table Editor에서 `practice_messages`가 사라지고 `messages`만 남습니다. `DROP TABLE`은 표 **자체**를 없애는 명령이라 이름을 정확히 확인하고 씁니다.

- 브랜치 29에서 Python이 "기록 삭제"를 할 때도 이 `DELETE`와 같은 일을 하고, 이때도 `WHERE`(어느 방의 기록인지)가 핵심입니다.

### 실습 6. COUNT와 GROUP BY

지금 `messages` 표에는 5행(방1: 4행, 방2: 1행, assistant 2행, user 3행)이 있습니다. 쿼리를 하나씩 실행합니다.

**쿼리 1. 전체 몇 개?**

```sql
SELECT COUNT(*) FROM messages;
```

예상 결과: `5` (열 이름은 `count`로 보일 수 있습니다.)

**쿼리 2. 방1은 몇 개? (WHERE와 함께)**

```sql
SELECT COUNT(*) FROM messages WHERE room = '방1';
```

예상 결과: `4`. 브랜치 26에서 `len(messages)`로 세던 일을 DB가 해 주는 것입니다.

**쿼리 3. 방별 메시지 수 (GROUP BY)**

```sql
SELECT room, COUNT(*) FROM messages GROUP BY room ORDER BY room;
```

예상 결과:

| room | count |
| ---- | ----- |
| 방1  | 4     |
| 방2  | 1     |

`room` 값이 같은 행끼리 묶고 묶음마다 행의 수를 셌습니다. `GROUP BY`만 쓰면 순서가 보장되지 않아서 `ORDER BY room`을 붙였습니다. `GROUP BY`를 쓰면 `SELECT`에는 묶는 열과 `COUNT(*)` 같은 계산만 쓸 수 있습니다.

**쿼리 4. 별명 붙이기 (AS)**

```sql
SELECT room, COUNT(*) AS message_count FROM messages GROUP BY room ORDER BY room;
```

예상 결과: 쿼리 3과 같은 내용이고 숫자 열의 이름이 `message_count`로 보입니다.

**쿼리 5. 많은 방부터 정렬**

```sql
SELECT room, COUNT(*) AS message_count FROM messages GROUP BY room ORDER BY message_count DESC;
```

예상 결과: `방1`(4), `방2`(1) 순서. 별명을 `ORDER BY`에 쓸 수 있습니다.

**쿼리 6. 도전: role별로 세기**

```sql
SELECT role, COUNT(*) AS message_count FROM messages GROUP BY role ORDER BY role;
```

예상 결과:

| role      | message_count |
| --------- | ------------- |
| assistant | 2             |
| user      | 3             |

이제 SQL의 기본 여섯 가지(`SELECT`, `WHERE`, `ORDER BY`/`LIMIT`, `INSERT`, `UPDATE`/`DELETE`, `COUNT`/`GROUP BY`)를 모두 써 보았습니다. 브랜치 29에서 Python이 하는 일(저장 = `INSERT`, 방 기록 조회 = `SELECT ... WHERE room = ... ORDER BY id`, 삭제 = `DELETE ... WHERE room = ...`)은 모두 이 SQL이 바탕입니다.

### 자주 발생하는 오류

| 증상                                           | 원인과 해결                                                                                       |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| 표가 존재하지 않는다는 오류                    | 표 이름의 철자가 다릅니다. 우리 표는 `messages`(끝에 `s`)입니다.                                  |
| 열이 존재하지 않는다는 오류                    | 열 이름의 철자를 확인합니다. (`room`, `role`, `content`, `id`, `created_at`)                      |
| 문법 오류(syntax error)                        | 키워드 순서(`SELECT → FROM → WHERE → ORDER BY → LIMIT`), 쉼표, 따옴표, 괄호를 확인합니다.         |
| `WHERE room = "방1"`에서 오류                  | SQL의 글 값은 **작은따옴표**입니다. `'방1'`로 씁니다.                                             |
| `WHERE room == '방1'`에서 오류                 | SQL의 "같다"는 `=` 하나입니다.                                                                    |
| `INSERT`에서 값이 엉뚱한 열에 들어감           | 열 이름 순서와 값 순서가 서로 맞지 않습니다. 순서를 맞춥니다.                                     |
| `'I'm fine'`에서 오류                          | 글 안의 작은따옴표는 두 번(`''`) 씁니다. `'I''m fine'`                                            |
| 여러 쿼리를 한꺼번에 썼는데 결과가 하나만 보임 | 마지막 결과만 보일 수 있습니다. 하나씩 실행합니다.                                                |
| `UPDATE`/`DELETE`가 모든 행에 적용됨           | `WHERE`를 빼먹었습니다. 고치거나 지우기 전에 같은 `WHERE`로 `SELECT`를 먼저 실행해 확인합니다.    |
| `GROUP BY` 오류                                | `SELECT`에는 묶는 열과 `COUNT(*)` 같은 계산만 쓸 수 있습니다. 묶지 않는 다른 열은 쓸 수 없습니다. |
| 행을 넣을 때 `id`가 3 다음에 건너뜀            | 정상입니다. 번호는 건너뛸 수 있습니다.                                                            |

### 확인 문제

**문제 1.** `DELETE FROM messages;`를 `WHERE` 없이 실행하면 어떻게 됩니까? 이런 실수를 막는 습관은 무엇입니까?

<details>
<summary>정답 보기</summary>

`messages` 표의 **모든 행**이 지워집니다. 습관은 지우거나 고치기 전에 **같은 `WHERE`로 `SELECT`를 먼저** 실행해서 어떤 행이 걸리는지 눈으로 확인하는 것입니다. 연습할 때는 복사본 표에서 해 봅니다.

</details>

**문제 2.** 아래 쿼리에서 틀린 부분 두 곳을 고쳐 보세요.

```sql
SELECT * FROM messages WHERE room == "방1";
```

<details>
<summary>정답 보기</summary>

SQL의 "같다"는 `=` 하나이고, 글 값은 작은따옴표로 감쌉니다.

```sql
SELECT * FROM messages WHERE room = '방1';
```

</details>

**문제 3.** 아래 쿼리는 무엇을 가져옵니까?

```sql
SELECT * FROM messages ORDER BY id DESC LIMIT 2;
```

<details>
<summary>정답 보기</summary>

`id`가 큰 것(최근)부터 정렬해서 앞에서 2개만 가져옵니다. 즉 **가장 최근 행 2개**입니다. 브랜치 26의 `messages[-2:]`와 같은 일입니다.

</details>

**문제 4.** `INSERT` 문에서 `id`와 `created_at`을 적지 않아도 되는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

두 열이 자동으로 채워지는 열이기 때문입니다. `id`는 행마다 고유한 번호가 붙는 기본 키이고, `created_at`은 행이 만들어진 시각이 들어갑니다.

</details>

**문제 5.** 글 값 `I'm fine`을 `INSERT`로 넣으려면 어떻게 씁니까?

<details>
<summary>정답 보기</summary>

작은따옴표를 두 번 써서 `'I''m fine'`으로 씁니다. 값을 감싸는 작은따옴표와 글 안의 작은따옴표를 구별하려는 규칙입니다.

</details>

**문제 6.** `방2`의 메시지가 몇 개인지 세는 쿼리를 써 보세요.

<details>
<summary>정답 보기</summary>

```sql
SELECT COUNT(*) FROM messages WHERE room = '방2';
```

지금 `messages` 표에서는 `1`이 나옵니다.

</details>

### 핵심 정리

- SQL은 DB에게 표의 행을 가져오고, 넣고, 고치고, 지우라고 말하는 명령어입니다. 명령은 세미콜론으로 끝내고, SQL Editor에서 **Run** 또는 `Ctrl+Enter`로 실행합니다.
- `SELECT 열 FROM 표 WHERE 조건 ORDER BY 열 DESC LIMIT n`의 순서로 골라서 조회합니다. SQL의 "같다"는 `=` 하나이고, 글 값은 작은따옴표로 감쌉니다.
- `INSERT INTO 표 (열들) VALUES (값들)`로 행을 추가합니다. 자동으로 채워지는 `id`, `created_at`은 적지 않고, 글 안의 작은따옴표는 `''`로 씁니다.
- `UPDATE ... SET ... WHERE ...`, `DELETE FROM ... WHERE ...`에서 **`WHERE`를 빼먹으면 표의 모든 행이 대상**입니다. 먼저 같은 `WHERE`로 `SELECT`를 해서 확인합니다.
- `COUNT(*)`는 행의 수를 세고, `GROUP BY 열`은 같은 값끼리 묶어서 계산합니다. `AS`로 결과 열에 별명을 붙입니다.
- Python이 할 "저장"은 `INSERT`, "방 기록 조회"는 `SELECT ... WHERE room = ... ORDER BY id`, "삭제"는 `DELETE ... WHERE room = ...`입니다.
- 지금 `messages` 표에는 5행(방1: 4행, 방2: 1행)이 남아 있습니다.
- 다음 브랜치(29)에서는 Python SDK로 저장·조회·삭제를 합니다. 이때 RLS 정책과 사용할 키를 정합니다.
