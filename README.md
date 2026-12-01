## 10. 모듈·import·예외처리

> 브랜치: `10` / 예상 시간: 2.5시간

### 이번 브랜치의 목표

표준 모듈과 내가 만든 모듈을 `import`로 불러 쓰는 방법과, 오류가 나도 프로그램이 멈추지 않게 하는 `try` / `except`를 배웁니다. `app.py`에서 챗봇의 두뇌 부분을 `chatbot.py`로 분리하고, `계산` 명령에 예외처리를 적용합니다.

### 핵심 개념

| 개념                        | 설명                                                                                                                             |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| 모듈                        | 기능을 모아 둔 파일입니다. `.py` 파일 하나가 모듈 하나이고, 모듈 이름은 파일 이름에서 `.py`를 뺀 것입니다.                       |
| `import 모듈이름`           | 모듈을 불러옵니다. `모듈이름.기능()`으로 씁니다.                                                                                 |
| `from 모듈이름 import 기능` | 모듈 이름 없이 기능만 바로 씁니다. 쉼표로 여러 개를 한 번에 불러올 수 있습니다.                                                  |
| `math`                      | 수학 기능. `math.sqrt`, `math.ceil`, `math.pi`                                                                                   |
| `random`                    | 무작위 기능. `random.choice(리스트)`, `random.randint(a, b)`                                                                     |
| `datetime`                  | 날짜와 시간. `datetime.now()`, `now.strftime("형식")`                                                                            |
| 형식 글자                   | `%Y` 연도, `%m` 월, `%d` 일, `%H` 시, `%M` 분, `%S` 초                                                                           |
| 예외(오류)                  | 프로그램이 실행 중 만나는 오류입니다. 처리하지 않으면 그 자리에서 멈춥니다.                                                      |
| `try` / `except`            | `try`의 코드를 시도하고, 오류가 나면 그 줄에서 중단해 `except`의 코드를 실행합니다.                                              |
| 오류 종류                   | `ValueError`(값의 모양이 맞지 않음), `ZeroDivisionError`(0으로 나눔), `TypeError`(값의 종류가 맞지 않음)                         |
| `except 오류이름 as e`      | 오류 내용을 `e`에 담아 `print(e)`로 볼 수 있습니다.                                                                              |
| 두뇌와 화면 분리            | `chatbot.py`(화면과 무관한 기능)와 `app.py`(터미널 화면)로 나눠 두면, 화면을 바꿀 때 `chatbot.py`를 그대로 재사용할 수 있습니다. |

### 실습 1. 표준 모듈 import

```python
import math
print(math.sqrt(16))
print(math.pi)
print(math.ceil(2.1))
import random
answers = ["안녕하세요!", "반가워요!", "무엇을 도와드릴까요?"]
print(random.choice(answers))
print(random.randint(1, 6))
from math import sqrt
print(sqrt(25))
```

```text
4.0
3.141592653589793
3
반가워요!
4
5.0
```

- `random.choice`와 `random.randint`의 결과는 실행할 때마다 달라집니다. (`choice`는 세 문장 중 하나, `randint`는 1~6 중 하나)
- `import math`만 했다면 `math.sqrt`처럼 모듈 이름을 붙이고, `from math import sqrt`로 불러왔다면 `sqrt`만 씁니다.
- 확인: `math.ceil(4.2)`는 `5`, `math.sqrt(9)`는 `3.0`입니다.

### 실습 2. datetime

```python
from datetime import datetime
now = datetime.now()
print(now.year)
print(now.strftime("%Y-%m-%d"))
print(now.strftime("%H:%M:%S"))
print(now.strftime("%Y/%m/%d %H:%M"))
```

```text
2026
2026-12-01
14:30:05
2026/12/01 14:30
```

- 숫자는 실행하는 시각에 따라 달라집니다. 월, 일, 시, 분은 한 자리여도 두 자리(`03`, `05`)로 나옵니다.
- 확인: 2026년 3월 5일이면 `now.strftime("%Y-%m-%d")`는 `2026-03-05`입니다.

### 실습 3. 내 모듈 만들기

`app.py`와 같은 폴더에 `chatbot.py`를 만들었습니다.

```python
# AI Chat Studio Python - 챗봇 기능 모음 (모듈)

from datetime import datetime


def get_now_text():
    now = datetime.now()
    return now.strftime("%Y/%m/%d %H:%M")
```

```python
import chatbot
print(chatbot.get_now_text())
```

```text
2026/12/01 14:30
```

- 터미널이 프로젝트 폴더에 있어야 `import chatbot`이 됩니다. 파일을 고친 뒤에는 `exit()`로 나갔다가 `python`을 다시 시작합니다.
- 모듈을 처음 불러오면 `__pycache__` 폴더가 자동으로 생깁니다. `.gitignore`에 이미 들어 있어 Git에는 올라가지 않습니다.
- 모듈 파일 이름을 `math.py`, `random.py`처럼 표준 모듈과 같게 지으면 안 됩니다.
- 확인: 같은 폴더의 `greeting.py`를 불러오는 코드는 `import greeting`입니다.

### 실습 4. 두뇌와 화면 분리

`chatbot.py` 전체 코드입니다.

```python
# AI Chat Studio Python - 챗봇 기능 모음 (모듈)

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
```

`app.py`는 맨 위에 아래 한 줄을 두고, `get_answer`, `calculate_cost`, `add_message`를 불러 씁니다. (`app.py` 전체 코드는 실습 7)

```python
from chatbot import get_answer, calculate_cost, add_message
```

입력: (빈 Enter) → `홍길동` → `도움말` → `안녕` → `Hello` → `토큰이 뭐야?` → `오늘 날씨는?` → (빈 Enter) → `최근` → `기록` → `초기화` → `기록` → `종료`

```text
AI Chat Studio Python에 오신 것을 환영합니다!
이름을 입력하세요:
이름을 비워 둘 수 없어요.
이름을 입력하세요: 홍길동
홍길동 님, 반갑습니다.
사용 방법을 보려면 '도움말'을 입력하세요.

AI에게 물어볼 말을 입력하세요: 도움말
----- 사용 방법 -----
도움말 : 사용 방법을 보여 줍니다.
기록   : 지금까지의 대화를 보여 줍니다.
최근   : 가장 최근 대화 한 쌍만 보여 줍니다.
초기화 : 대화 기록을 모두 지웁니다.
종료   : 프로그램을 끝냅니다.

AI에게 물어볼 말을 입력하세요: 안녕
[1] 프로그램이 질문을 받았습니다: 안녕
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: 안녕하세요! 무엇을 도와드릴까요?
이번 비용: $0.00000920
누적 비용: $0.00000920

AI에게 물어볼 말을 입력하세요: Hello
[1] 프로그램이 질문을 받았습니다: Hello
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: Hello! How can I help you?
이번 비용: $0.00001350
누적 비용: $0.00002270

AI에게 물어볼 말을 입력하세요: 토큰이 뭐야?
[1] 프로그램이 질문을 받았습니다: 토큰이 뭐야?
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: Token은 AI가 글을 나누는 작은 조각이에요.
이번 비용: $0.00001420
누적 비용: $0.00003690

AI에게 물어볼 말을 입력하세요: 오늘 날씨는?
[1] 프로그램이 질문을 받았습니다: 오늘 날씨는?
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: 아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다!
이번 비용: $0.00002020
누적 비용: $0.00005710

AI에게 물어볼 말을 입력하세요:
질문이 비어 있어요. 다시 입력해 주세요.

AI에게 물어볼 말을 입력하세요: 최근
----- 최근 대화 -----
사용자: 오늘 날씨는?
AI: 아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다!

AI에게 물어볼 말을 입력하세요: 기록
----- 대화 기록 -----
사용자: 안녕
AI: 안녕하세요! 무엇을 도와드릴까요?
사용자: Hello
AI: Hello! How can I help you?
사용자: 토큰이 뭐야?
AI: Token은 AI가 글을 나누는 작은 조각이에요.
사용자: 오늘 날씨는?
AI: 아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다!
기록 개수: 8

AI에게 물어볼 말을 입력하세요: 초기화
대화 기록을 모두 지웠습니다.

AI에게 물어볼 말을 입력하세요: 기록
----- 대화 기록 -----
기록 개수: 0

AI에게 물어볼 말을 입력하세요: 종료

----- 대화 종료 -----
홍길동 님, 안녕히 가세요!
총 대화 횟수: 4
저장된 메시지 개수: 0
총 누적 비용: $0.00005710
```

- 화면 결과는 09와 완전히 같습니다. 코드 구조만 두 파일로 나뉘었습니다.
- 화면 문구(`show_help` 등)를 바꾸려면 `app.py`를, 답변 규칙(`answer_rules`)을 바꾸려면 `chatbot.py`를 고칩니다.

### 실습 5. try / except 기본

```python
number = int("abc")
```

```text
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
ValueError: invalid literal for int() with base 10: 'abc'
```

```python
try:
    number = int("abc")
    print("변환 성공:", number)
except ValueError:
    print("숫자가 아니에요.")
print("프로그램은 계속됩니다.")
try:
    number = int("123")
    print("변환 성공:", number)
except ValueError:
    print("숫자가 아니에요.")
```

```text
숫자가 아니에요.
프로그램은 계속됩니다.
변환 성공: 123
```

- `try` 안에서 오류가 나면 그 줄에서 바로 중단하고 `except`로 넘어가므로, 오류가 난 줄 아래의 `try` 안 코드(`print("변환 성공:", ...)`)는 실행되지 않습니다.
- 확인: `text = "7"`이면 `8`, `text = "seven"`이면 `오류`가 출력됩니다.

### 실습 6. except 종류별로 나누기

```python
def divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return "0으로 나눌 수 없어요."

print(divide(10, 2))
print(divide(10, 0))

def to_number(text):
    try:
        return int(text)
    except ValueError:
        return "숫자가 아니에요."
    except TypeError:
        return "처리할 수 없는 값이에요."

print(to_number("5"))
print(to_number("abc"))
print(to_number(None))

try:
    int("abc")
except ValueError as e:
    print("오류 내용:", e)
```

```text
5.0
0으로 나눌 수 없어요.
5
숫자가 아니에요.
처리할 수 없는 값이에요.
오류 내용: invalid literal for int() with base 10: 'abc'
```

- 오류 종류에 맞는 `except` 하나만 실행됩니다. 오류 종류는 오류 메시지 맨 마지막 줄 앞부분으로 알 수 있습니다.
- `except ... as e`의 `e`에는 오류 내용이 담깁니다.
- 확인: `to_number("1.5")`는 `int("1.5")`가 `ValueError`를 내므로 `숫자가 아니에요.`입니다.

### 실습 7. app.py에 예외처리 적용 (계산 명령)

`app.py` 전체 코드입니다.

```python
# AI Chat Studio Python - 터미널 챗봇 (화면 담당)

from chatbot import get_answer, calculate_cost, add_message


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

# 반복 전에 누적용 변수와 메시지 리스트를 만듭니다.
chat_count = 0
total_cost = 0
messages = []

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

입력: `홍길동` → `계산` → `100` → `200` → `계산` → `abc` → `계산` → `50` → `1.5` → `도움말` → `안녕` → `종료`

```text
AI Chat Studio Python에 오신 것을 환영합니다!
이름을 입력하세요: 홍길동
홍길동 님, 반갑습니다.
사용 방법을 보려면 '도움말'을 입력하세요.

AI에게 물어볼 말을 입력하세요: 계산
입력 Token 수: 100
출력 Token 수: 200
예상 비용: $0.00011000

AI에게 물어볼 말을 입력하세요: 계산
입력 Token 수: abc
숫자로 입력해 주세요.

AI에게 물어볼 말을 입력하세요: 계산
입력 Token 수: 50
출력 Token 수: 1.5
숫자로 입력해 주세요.

AI에게 물어볼 말을 입력하세요: 도움말
----- 사용 방법 -----
도움말 : 사용 방법을 보여 줍니다.
기록   : 지금까지의 대화를 보여 줍니다.
최근   : 가장 최근 대화 한 쌍만 보여 줍니다.
초기화 : 대화 기록을 모두 지웁니다.
계산   : Token 수를 입력해 예상 비용을 계산합니다.
종료   : 프로그램을 끝냅니다.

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

- `계산`은 대화가 아니므로 `총 대화 횟수`와 `누적 비용`에 포함되지 않습니다. 마지막 `안녕` 한 번만 반영됩니다.
- 첫 `int(input(...))`에서 오류가 나면 그 줄에서 바로 중단하고 `except`로 넘어가므로, 출력 Token 수는 묻지도 않습니다.
- `1.5`처럼 소수도 `int()`로는 `ValueError`가 납니다.

### 자주 발생하는 오류

| 증상                                                         | 원인과 해결                                                                                |
| ------------------------------------------------------------ | ------------------------------------------------------------------------------------------ |
| `ModuleNotFoundError: No module named 'chatbot'`             | `chatbot.py`가 `app.py`와 다른 폴더에 있거나 저장이 안 됐습니다.                           |
| `ImportError: cannot import name 'get_anser' from 'chatbot'` | `import`한 이름의 철자가 `chatbot.py`의 함수 이름과 다릅니다.                              |
| `NameError: name 'math' is not defined`                      | `import math`를 먼저 하지 않았습니다.                                                      |
| 숫자가 아닌 값에서 프로그램이 멈춤                           | `try` / `except ValueError`를 빼먹었거나 `except`에 적은 오류 이름이 실제 오류와 다릅니다. |
| `SyntaxError: expected 'except' or 'finally' block`          | `try`만 쓰고 `except`를 쓰지 않았습니다.                                                   |
| `IndentationError`                                           | `try`, `except` 안쪽 줄의 들여쓰기가 맞지 않습니다.                                        |

### 확인 문제

**문제 1.** 같은 폴더의 `utils.py` 안에 있는 `hello` 함수를 `from`으로 불러오는 코드는 무엇일까요?

<details>
<summary>정답 보기</summary>

`from utils import hello`

</details>

**문제 2.** `try` 안에서 오류가 나면, 오류가 난 줄 아래의 `try` 안 코드는 실행될까요?

<details>
<summary>정답 보기</summary>

실행되지 않습니다. 그 줄에서 바로 중단하고 `except`로 넘어갑니다.

</details>

**문제 3.** `int("1.5")`는 어떤 오류를 낼까요?

<details>
<summary>정답 보기</summary>

`ValueError`입니다. 소수점이 있는 글자는 `int()`로 바꿀 수 없습니다.

</details>

**문제 4.** `chatbot.py`와 `app.py`를 나눠 두면 좋은 점은 무엇일까요?

<details>
<summary>정답 보기</summary>

화면과 무관한 기능을 `chatbot.py`에 모아 두면, 터미널 화면을 Streamlit 화면으로 바꿀 때 `chatbot.py`를 그대로 재사용할 수 있습니다.

</details>

### 핵심 정리

- `.py` 파일 하나가 모듈 하나이고, `import 모듈이름` 또는 `from 모듈이름 import 기능`으로 불러 씁니다.
- `math`, `random`, `datetime`은 설치 없이 쓰는 표준 모듈입니다.
- `try` / `except 오류이름`으로 오류가 나도 프로그램이 멈추지 않게 합니다. 오류가 난 줄에서 바로 `except`로 넘어갑니다.
- `except`를 여러 개 쓰면 오류 종류별로 다르게 처리하고, `as e`로 오류 내용을 꺼낼 수 있습니다.
- `app.py`(화면)와 `chatbot.py`(두뇌)로 나눴습니다. 이후 Streamlit과 Claude API 연결에서 같은 구조를 이어 갑니다.
