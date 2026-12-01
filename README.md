## 11. JSON·파일 저장

> 브랜치: `11` / 예상 시간: 2.5시간

### 이번 브랜치의 목표

파일을 읽고 쓰는 방법과 리스트·딕셔너리를 글자로 바꿔 저장하는 JSON을 배웁니다. 프로그램을 껐다 켜도 대화 기록이 이어지도록 `chatbot.py`에 저장·불러오기 함수를 추가하고 `app.py`에 적용합니다.

### 핵심 개념

| 개념                        | 설명                                                                                                                                 |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| 파일 쓰기                   | `open("파일이름", "w", encoding="utf-8")`로 열어 `write`로 쓰고 `close`로 닫습니다. `"w"`는 열 때마다 **기존 내용을 모두 지웁니다.** |
| `encoding="utf-8"`          | 한글이 깨지지 않게 하는 글자 저장 방식입니다. 항상 적습니다.                                                                         |
| `\n`                        | 줄바꿈입니다. `write`는 줄바꿈을 자동으로 넣지 않으므로 직접 넣습니다.                                                               |
| `with open(...) as file:`   | 안쪽 코드가 끝나면 파일을 **자동으로 닫습니다.** 앞으로는 항상 `with`로 엽니다.                                                      |
| `as`                        | `with`가 연 파일 도구에 이름표를 붙입니다. 이름은 마음대로 정할 수 있습니다.                                                         |
| `"r"` / `"a"`               | 읽기 / 추가(기존 내용을 두고 맨 뒤에 이어 쓰기) 모드입니다.                                                                          |
| `file.read()`               | 파일 전체를 글자 하나로 읽습니다. `for line in file:`은 한 줄씩 읽습니다.                                                            |
| JSON                        | 리스트와 딕셔너리를 글자로 표현하는 표준 형식입니다. 큰따옴표만 쓰고, `True`는 `true`, `None`은 `null`로 씁니다.                     |
| `json.dumps` / `json.loads` | 값 ↔ **글자** (`s` = string)                                                                                                         |
| `json.dump` / `json.load`   | 값 ↔ **파일**                                                                                                                        |
| `ensure_ascii=False`        | 한글을 `\uc548\ub155`처럼 바꾸지 않고 그대로 둡니다.                                                                                 |
| `indent=2`                  | 줄을 나누고 2칸씩 들여써 사람이 읽기 좋게 만듭니다.                                                                                  |
| `FileNotFoundError`         | 읽으려는 파일이 없을 때 나는 오류입니다. 처음 켰을 때 대비해 `try` / `except`로 처리합니다.                                          |
| 저장 시점                   | 기록이 **바뀔 때마다** 저장하면 갑자기 꺼져도 기록이 남습니다.                                                                       |

### 실습 1. 파일에 글자 쓰기

먼저 `.gitignore` 맨 아래에 실습용 파일과 대화 기록 파일(개인 정보가 들어갈 수 있습니다)이 Git에 올라가지 않도록 아래 세 줄을 추가했습니다.

```text
# 실습용 파일과 대화 기록 (개인 정보가 들어갈 수 있어 Git에 올리지 않습니다)
memo.txt
chat_history.json
```

```python
file = open("memo.txt", "w", encoding="utf-8")
file.write("안녕하세요\n")
file.write("두 번째 줄\n")
file.close()
```

```text
>>> file = open("memo.txt", "w", encoding="utf-8")
>>> file.write("안녕하세요\n")
6
>>> file.write("두 번째 줄\n")
7
>>> file.close()
```

```bash
ls
cat memo.txt
```

```text
README.md  app.py  chatbot.py  memo.txt
```

```text
안녕하세요
두 번째 줄
```

- `write`는 쓴 글자 수를 돌려주고, 대화 모드에서는 그 값이 화면에 보입니다.
- `"w"`로 같은 파일을 다시 열어 `"새 내용"`만 쓰고 닫으면 `새 내용`만 남습니다.

### 질문과 답변 1. 왜 `write`의 결과가 6인가요?

`write`가 돌려주는 숫자는 파일에 쓴 **글자 수**입니다. `"안녕하세요\n"`은 `안`, `녕`, `하`, `세`, `요` 5글자에 줄바꿈 `\n` 1글자를 더해 6입니다. 두 번째 줄 `"두 번째 줄\n"`은 `두`, 띄어쓰기, `번`, `째`, 띄어쓰기, `줄` 6글자에 `\n`을 더해 7입니다. 한글 한 글자도 영어 한 글자도 똑같이 1로 셉니다. (파일 크기인 바이트와는 다른 숫자입니다.)

### 실습 2. 파일 읽기, with, 추가 모드

```python
with open("memo.txt", "w", encoding="utf-8") as file:
    file.write("안녕하세요\n")
    file.write("두 번째 줄\n")

with open("memo.txt", "r", encoding="utf-8") as file:
    text = file.read()

print(text)
print(len(text))

with open("memo.txt", "r", encoding="utf-8") as file:
    for line in file:
        print(line.strip())

with open("memo.txt", "a", encoding="utf-8") as file:
    file.write("세 번째 줄\n")

with open("memo.txt", "r", encoding="utf-8") as file:
    print(file.read())
```

```text
안녕하세요
두 번째 줄

13
안녕하세요
두 번째 줄
안녕하세요
두 번째 줄
세 번째 줄

```

- `with` 안의 `write`는 글자 수가 화면에 나오지 않습니다.
- `print(text)` 뒤에 빈 줄이 하나 보이는 것은 `text` 끝의 `\n`과 `print`가 붙이는 줄바꿈이 합쳐져서입니다.
- 확인: 3줄 파일에 `"a"`로 `"네 번째 줄\n"`을 쓰면 4줄이 되고, `"w"`로 하면 `네 번째 줄` 1줄만 남습니다.

### 실습 3. JSON 글자 변환

```python
import json
message = {"role": "user", "content": "안녕"}
text = json.dumps(message, ensure_ascii=False)
print(text)
print(type(text))
back = json.loads(text)
print(back["content"])
print(type(back))
print(json.dumps(message))
messages = [message, {"role": "assistant", "content": "안녕하세요!"}]
print(json.dumps(messages, ensure_ascii=False, indent=2))
```

```text
{"role": "user", "content": "안녕"}
<class 'str'>
안녕
<class 'dict'>
{"role": "user", "content": "\uc548\ub155"}
[
  {
    "role": "user",
    "content": "안녕"
  },
  {
    "role": "assistant",
    "content": "안녕하세요!"
  }
]
```

- `dumps`의 결과(`text`)는 `str`(글자)이고, `loads`로 되돌린 `back`은 `dict`(딕셔너리)입니다.
- `ensure_ascii=False`가 없으면 한글이 `\uc548\ub155` 코드로 바뀝니다.

### 실습 4. JSON 파일로 저장하고 불러오기

```python
import json
messages = [{"role": "user", "content": "안녕"}, {"role": "assistant", "content": "안녕하세요!"}]

with open("chat_history.json", "w", encoding="utf-8") as file:
    json.dump(messages, file, ensure_ascii=False, indent=2)

with open("chat_history.json", "r", encoding="utf-8") as file:
    loaded = json.load(file)

print(loaded)
print(len(loaded))
print(loaded[0]["content"])
print(loaded == messages)
```

```text
[{'role': 'user', 'content': '안녕'}, {'role': 'assistant', 'content': '안녕하세요!'}]
2
안녕
True
```

```bash
cat chat_history.json
```

```text
[
  {
    "role": "user",
    "content": "안녕"
  },
  {
    "role": "assistant",
    "content": "안녕하세요!"
  }
]
```

- 파일 맨 끝에 줄바꿈이 없어서 다음 프롬프트가 `]` 바로 뒤에 붙어 보이는 것은 정상입니다.
- `loaded == messages`가 `True`이므로 저장하고 불러와도 내용이 완전히 같습니다.
- 확인: 파일에 바로 쓰는 함수는 `dump`입니다. (`dumps`는 글자로 바꾸는 함수)

### 질문과 답변 2. `with open(...) as file:`에서 `as`는 무엇인가요?

`as`는 **이름표를 붙인다**는 뜻입니다. `open(...)`이 파일을 열면 파일을 다루는 도구가 만들어지고, `as file`은 그 도구에 `file`이라는 이름표를 붙입니다. 그래서 안쪽에서 `json.load(file)`처럼 `file`이라는 이름으로 쓸 수 있습니다. 앞에서 쓴 `file = open("memo.txt", "w", ...)`와 같은 역할인데, `with`는 안쪽 코드가 끝나면 파일을 **자동으로 닫아 준다**는 점이 다릅니다. 이름표는 `file`일 필요가 없고 `as f`로 써도 됩니다. 다만 안쪽에서도 같은 이름(`json.load(f)`)을 써야 합니다. 10에서 배운 `except ValueError as e:`의 `as`도 같은 뜻으로, 오류 내용에 `e`라는 이름표를 붙입니다.

### 실습 5. 파일이 없을 때

```python
with open("no_such_file.txt", "r", encoding="utf-8") as file:
    print(file.read())
```

```text
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
FileNotFoundError: [Errno 2] No such file or directory: 'no_such_file.txt'
```

```python
def load_text(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return ""

print(load_text("no_such_file.txt") == "")
print("안녕" in load_text("memo.txt"))
```

```text
True
True
```

- 파일이 있으면 내용을, 없으면 빈 글자를 돌려주므로 호출하는 쪽은 오류 걱정 없이 결과만 쓰면 됩니다.
- 확인: `except FileNotFoundError:` 대신 `except ValueError:`를 쓰면 실제 난 오류와 맞지 않아 오류가 잡히지 않고 프로그램이 멈춥니다.

### 실습 6. chatbot.py에 저장·불러오기 함수 추가

`chatbot.py`의 맨 위에 `import json`을 추가하고, 맨 아래에 두 함수를 추가했습니다. (`chatbot.py` 전체 코드는 실습 7)

```python
from chatbot import save_messages, load_messages
print(load_messages("none.json"))
messages = load_messages()
print(len(messages))
messages.append({"role": "user", "content": "비용이 궁금해요"})
save_messages(messages)
print(len(load_messages()))
```

```text
[]
2
3
```

- `load_messages("none.json")`은 없는 파일이라 오류 없이 빈 리스트 `[]`를 돌려줍니다.
- 시험이 끝난 뒤 연습 파일을 지웠습니다. 다음 실습에서 연습 대화가 섞이지 않게 하기 위해서입니다.

```bash
rm memo.txt chat_history.json
ls
```

```text
README.md  app.py  chatbot.py
```

### 실습 7. app.py에 저장·불러오기 적용

`chatbot.py` 전체 코드입니다.

```python
# AI Chat Studio Python - 챗봇 기능 모음 (모듈)

import json
from datetime import datetime


# ===== 답변 규칙표 (위에 적은 규칙이 먼저 적용됩니다) =====

answer_rules = {
    "안녕": "안녕하세요! 무엇을 도와드릴까요?",
    "비용": "비용은 입력 Token과 출력 Token의 양으로 계산돼요.",
    "가격": "비용은 입력 Token과 출력 Token의 양으로 계산돼요.",
    "hello": "Hello! How can I help you?",
    "토큰": "Token은 AI가 글을 나누는 작은 조각이에요.",
}

default_answer = "아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다!"


# ===== 함수 모음 =====

def get_answer(question):
    # 원래는 Claude가 답변을 만듭니다. 지금은 규칙표에서 키워드를 찾아 고릅니다.
    question_lower = question.lower()

    for keyword, reply in answer_rules.items():
        if keyword in question_lower:
            return reply

    return default_answer


def calculate_cost(input_tokens, output_tokens, input_price=0.10, output_price=0.50):
    # 예시 단가: 100만 Token당 달러 (실제 단가는 브랜치 15에서 다시 확인합니다)
    return (input_tokens * input_price + output_tokens * output_price) / 1000000


def add_message(messages, role, content):
    messages.append({"role": role, "content": content})


def get_now_text():
    now = datetime.now()
    return now.strftime("%Y/%m/%d %H:%M")


def save_messages(messages, filename="chat_history.json"):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(messages, file, ensure_ascii=False, indent=2)


def load_messages(filename="chat_history.json"):
    # 파일이 없거나 내용이 올바른 JSON이 아니면 빈 기록으로 시작합니다.
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []
```

`app.py` 전체 코드입니다.

```python
# AI Chat Studio Python - 터미널 챗봇 (화면 담당)

from chatbot import get_answer, calculate_cost, add_message, save_messages, load_messages


# ===== 화면에 보여 주는 함수 =====

def show_messages(messages):
    for message in messages:
        if message["role"] == "user":
            print("사용자:", message["content"])
        else:
            print("AI:", message["content"])


def show_help():
    print("----- 사용 방법 -----")
    print("도움말 : 사용 방법을 보여 줍니다.")
    print("기록   : 지금까지의 대화를 보여 줍니다.")
    print("최근   : 가장 최근 대화 한 쌍만 보여 줍니다.")
    print("초기화 : 대화 기록을 모두 지웁니다.")
    print("계산   : Token 수를 입력해 예상 비용을 계산합니다.")
    print("종료   : 프로그램을 끝냅니다.")


# ===== 프로그램 시작 =====

print("AI Chat Studio Python에 오신 것을 환영합니다!")

name = input("이름을 입력하세요: ")
name = name.strip()

# 이름이 비어 있으면 값이 들어올 때까지 다시 묻습니다.
while name == "":
    print("이름을 비워 둘 수 없어요.")
    name = input("이름을 입력하세요: ")
    name = name.strip()

print(name, "님, 반갑습니다.")
print("사용 방법을 보려면 '도움말'을 입력하세요.")

# 반복 전에 누적용 변수를 만들고, 저장된 대화 기록을 불러옵니다.
chat_count = 0
total_cost = 0
messages = load_messages()

if len(messages) > 0:
    print(f"이전 대화 기록 {len(messages)}개를 불러왔어요.")

while True:
    # 1단계: 사용자의 질문을 받습니다.
    question = input("\nAI에게 물어볼 말을 입력하세요: ")
    question = question.strip()

    # 종료 입력이면 반복 전체를 끝냅니다.
    if question == "종료":
        break

    # 기록 입력이면 지금까지의 메시지를 보여 주고 이번 바퀴를 건너뜁니다.
    if question == "기록":
        print("----- 대화 기록 -----")
        show_messages(messages)
        print(f"기록 개수: {len(messages)}")
        continue

    # 도움말 입력이면 사용 방법을 보여 주고 이번 바퀴를 건너뜁니다.
    if question == "도움말":
        show_help()
        continue

    # 최근 입력이면 마지막 메시지 2개(질문과 답변 한 쌍)만 보여 줍니다.
    if question == "최근":
        print("----- 최근 대화 -----")
        show_messages(messages[-2:])
        continue

    # 초기화 입력이면 대화 기록을 비우고 이번 바퀴를 건너뜁니다.
    if question == "초기화":
        messages = []
        save_messages(messages)
        print("대화 기록을 모두 지웠습니다.")
        continue

    # 계산 입력이면 Token 수를 직접 입력받아 예상 비용을 계산합니다.
    if question == "계산":
        try:
            in_tokens = int(input("입력 Token 수: "))
            out_tokens = int(input("출력 Token 수: "))
            print(f"예상 비용: ${calculate_cost(in_tokens, out_tokens):.8f}")
        except ValueError:
            print("숫자로 입력해 주세요.")
        continue

    # 빈 입력이면 이번 바퀴만 건너뜁니다.
    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    print("[1] 프로그램이 질문을 받았습니다:", question)

    # 2단계: 원래는 여기서 Claude 서버로 질문을 보냅니다.
    print("[2] (가짜) Claude 서버로 보냅니다...")

    # 3단계: 답변을 만듭니다. (chatbot.py의 함수)
    answer = get_answer(question)
    print("[3] 받은 답변:", answer)

    # 질문과 답변을 메시지 구조로 쌓습니다. (chatbot.py의 함수)
    add_message(messages, "user", question)
    add_message(messages, "assistant", answer)
    save_messages(messages)

    # 교육용 가정: 글자 수 = Token 수 (실제 Token 수와는 다를 수 있습니다)
    cost = calculate_cost(len(question), len(answer))

    # 누적합니다.
    chat_count = chat_count + 1
    total_cost = total_cost + cost

    print(f"이번 비용: ${cost:.8f}")
    print(f"누적 비용: ${total_cost:.8f}")

# 반복이 끝난 뒤 요약을 보여 줍니다.
print("\n----- 대화 종료 -----")
print(name, "님, 안녕히 가세요!")
print(f"총 대화 횟수: {chat_count}")
print(f"저장된 메시지 개수: {len(messages)}")
print(f"총 누적 비용: ${total_cost:.8f}")
```

프로그램을 네 번 연달아 실행했습니다.

| 실행  | 입력 순서                                   |
| ----- | ------------------------------------------- |
| 1번째 | `홍길동` → `안녕` → `종료`                  |
| 2번째 | `홍길동` → `토큰이 뭐야?` → `기록` → `종료` |
| 3번째 | `홍길동` → `초기화` → `기록` → `종료`       |
| 4번째 | `홍길동` → `종료`                           |

**1번째 실행** (처음에는 저장된 기록이 없어서 불러왔다는 문구가 없습니다)

```text
AI Chat Studio Python에 오신 것을 환영합니다!
이름을 입력하세요: 홍길동
홍길동 님, 반갑습니다.
사용 방법을 보려면 '도움말'을 입력하세요.

AI에게 물어볼 말을 입력하세요: 안녕
[1] 프로그램이 질문을 받았습니다: 안녕
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: 안녕하세요! 무엇을 도와드릴까요?
이번 비용: $0.00000920
누적 비용: $0.00000920

AI에게 물어볼 말을 입력하세요: 종료

----- 대화 종료 -----
홍길동 님, 안녕히 가세요!
총 대화 횟수: 1
저장된 메시지 개수: 2
총 누적 비용: $0.00000920
```

**2번째 실행** (이전 대화 2개를 불러오고, 새 대화가 이어집니다)

```text
AI Chat Studio Python에 오신 것을 환영합니다!
이름을 입력하세요: 홍길동
홍길동 님, 반갑습니다.
사용 방법을 보려면 '도움말'을 입력하세요.
이전 대화 기록 2개를 불러왔어요.

AI에게 물어볼 말을 입력하세요: 토큰이 뭐야?
[1] 프로그램이 질문을 받았습니다: 토큰이 뭐야?
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: Token은 AI가 글을 나누는 작은 조각이에요.
이번 비용: $0.00001420
누적 비용: $0.00001420

AI에게 물어볼 말을 입력하세요: 기록
----- 대화 기록 -----
사용자: 안녕
AI: 안녕하세요! 무엇을 도와드릴까요?
사용자: 토큰이 뭐야?
AI: Token은 AI가 글을 나누는 작은 조각이에요.
기록 개수: 4

AI에게 물어볼 말을 입력하세요: 종료

----- 대화 종료 -----
홍길동 님, 안녕히 가세요!
총 대화 횟수: 1
저장된 메시지 개수: 4
총 누적 비용: $0.00001420
```

**3번째 실행** (이전 대화 4개를 불러온 뒤 초기화합니다)

```text
AI Chat Studio Python에 오신 것을 환영합니다!
이름을 입력하세요: 홍길동
홍길동 님, 반갑습니다.
사용 방법을 보려면 '도움말'을 입력하세요.
이전 대화 기록 4개를 불러왔어요.

AI에게 물어볼 말을 입력하세요: 초기화
대화 기록을 모두 지웠습니다.

AI에게 물어볼 말을 입력하세요: 기록
----- 대화 기록 -----
기록 개수: 0

AI에게 물어볼 말을 입력하세요: 종료

----- 대화 종료 -----
홍길동 님, 안녕히 가세요!
총 대화 횟수: 0
저장된 메시지 개수: 0
총 누적 비용: $0.00000000
```

**4번째 실행** (초기화한 것이 저장되어 있으므로 불러왔다는 문구가 없습니다)

```text
AI Chat Studio Python에 오신 것을 환영합니다!
이름을 입력하세요: 홍길동
홍길동 님, 반갑습니다.
사용 방법을 보려면 '도움말'을 입력하세요.

AI에게 물어볼 말을 입력하세요: 종료

----- 대화 종료 -----
홍길동 님, 안녕히 가세요!
총 대화 횟수: 0
저장된 메시지 개수: 0
총 누적 비용: $0.00000000
```

- 시작할 때 `load_messages()`로 기록을 불러오고, 대화가 끝날 때와 `초기화`할 때마다 `save_messages(messages)`로 저장합니다.
- 2번째 실행에서 `저장된 메시지 개수`가 4인데 `총 대화 횟수`가 1인 이유는, 메시지는 이전 실행에서 이어받은 2개와 이번 대화의 2개를 합한 4개이고, 대화 횟수와 누적 비용은 저장하지 않아 이번 실행에서 나눈 대화만 세기 때문입니다.
- `chat_history.json`은 `.gitignore`에 있어 Git에 올라가지 않습니다.

### 자주 발생하는 오류

| 증상                                         | 원인과 해결                                                                                 |
| -------------------------------------------- | ------------------------------------------------------------------------------------------- |
| 한글이 깨지거나 `\uc548...`로 저장됨         | `encoding="utf-8"` 또는 `ensure_ascii=False`를 빼먹었습니다.                                |
| 파일 내용이 비어 있음                        | `with` 없이 열고 `close()`를 하지 않았습니다.                                               |
| 이전에 쓴 내용이 사라짐                      | `"w"`는 열 때마다 기존 내용을 지웁니다. 이어 쓰려면 `"a"`를 씁니다.                         |
| `FileNotFoundError`                          | 읽기 모드인데 파일이 없거나 터미널이 프로젝트 폴더가 아닌 곳에 있습니다. `ls`로 확인합니다. |
| `json.JSONDecodeError`                       | 파일 내용이 올바른 JSON이 아닙니다. 작은따옴표나 빠진 괄호를 확인합니다.                    |
| `TypeError: string indices must be integers` | `loads`로 되돌리지 않은 글자에 `["content"]`를 썼습니다.                                    |
| `NameError: name 'json' is not defined`      | `import json`을 빼먹었습니다.                                                               |
| 다시 켜도 기록이 없음                        | `save_messages(messages)` 줄을 빼먹었습니다.                                                |
| 초기화한 기록이 다시 나타남                  | `초기화` 블록에 `save_messages(messages)`가 없습니다.                                       |

### 확인 문제

**문제 1.** `"w"`로 열면 이미 있는 파일의 내용은 어떻게 될까요?

<details>
<summary>정답 보기</summary>

기존 내용이 모두 지워지고 새로 씁니다. 이어서 쓰려면 `"a"`를 씁니다.

</details>

**문제 2.** `json.dump`와 `json.dumps`의 차이는 무엇일까요?

<details>
<summary>정답 보기</summary>

`dump`는 값을 열어 둔 **파일**에 바로 쓰고, `dumps`는 값을 JSON **글자**로 바꿔 돌려줍니다.

</details>

**문제 3.** 한글이 들어 있는 값을 JSON으로 바꿀 때 `ensure_ascii=False`를 쓰는 이유는 무엇일까요?

<details>
<summary>정답 보기</summary>

쓰지 않으면 한글이 `\uc548\ub155` 같은 코드로 바뀌어 읽기 어렵기 때문입니다.

</details>

**문제 4.** 챗봇을 처음 켰을 때 대화 기록 파일이 아직 없는데도 오류 없이 시작하려면 어떻게 해야 할까요?

<details>
<summary>정답 보기</summary>

`try` 안에서 파일을 읽고, `except FileNotFoundError:`에서 빈 리스트 `[]`를 돌려줍니다.

</details>

**문제 5.** 기록을 프로그램이 끝날 때 한 번만 저장하지 않고 바뀔 때마다 저장하는 이유는 무엇일까요?

<details>
<summary>정답 보기</summary>

프로그램이 갑자기 꺼져도 그때까지의 기록이 남기 때문입니다.

</details>

### 핵심 정리

- 파일은 `with open("파일이름", 모드, encoding="utf-8") as file:`로 열면 자동으로 닫힙니다. 모드는 `"w"`(쓰기, 기존 내용 지움), `"r"`(읽기), `"a"`(이어 쓰기)입니다.
- JSON은 리스트와 딕셔너리를 글자로 바꿔 저장하는 표준 형식입니다. 글자 변환은 `dumps`/`loads`, 파일은 `dump`/`load`를 씁니다.
- 한글이 있으면 `ensure_ascii=False`, 사람이 읽기 좋게 하려면 `indent=2`를 씁니다.
- 파일이 없을 때는 `FileNotFoundError`를 `except`로 받아 빈 값으로 시작합니다.
- `chatbot.py`에 `save_messages`와 `load_messages`를 두었고, `app.py`는 시작할 때 불러오고 기록이 바뀔 때마다 저장합니다.
- 대화 기록 파일(`chat_history.json`)은 개인 정보가 들어갈 수 있어 `.gitignore`로 Git에서 제외합니다.
