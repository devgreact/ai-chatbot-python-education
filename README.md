## 08. 함수

> 브랜치: `08` / 예상 시간: 3시간

### 이번 브랜치의 목표

자주 쓰는 코드에 이름을 붙여 묶는 함수를 배우고, `app.py`를 `get_answer`, `calculate_cost`, `add_message`, `show_messages` 네 함수로 나눠 정리합니다. 화면 결과는 07과 같고 코드 구조만 깔끔해집니다.

### 핵심 개념

| 개념                   | 설명                                                                                                   |
| ---------------------- | ------------------------------------------------------------------------------------------------------ |
| 함수 정의              | `def 이름():`. 만들기만 하고 실행되지 않습니다. 안쪽 줄은 4칸 들여씁니다.                              |
| 함수 호출              | `이름()`. 이때 실행됩니다. 괄호 `()`가 꼭 필요합니다.                                                  |
| 매개변수               | 함수가 값을 받는 자리입니다. `def greet(name):`                                                        |
| 인자                   | 호출할 때 넘기는 실제 값입니다. `greet("홍길동")`. 여러 개면 **순서대로** 들어갑니다.                  |
| `return`               | 값을 함수 밖으로 돌려주고 함수를 끝냅니다. `변수 = 함수(값)`으로 받습니다.                             |
| `print` vs `return`    | `print`는 화면에 보여 줄 뿐 값을 돌려주지 않습니다. `return`이 없는 함수가 돌려주는 값은 `None`입니다. |
| 지역변수               | 함수 안에서 만든 변수는 함수가 끝나면 사라지고 밖에서 쓸 수 없습니다.                                  |
| 기본값 매개변수        | `def 이름(a, b=기본값):`. 값을 안 넘기면 기본값을 씁니다. 기본값 있는 매개변수는 뒤쪽에 둡니다.        |
| 리스트를 함수에 넘기기 | 숫자와 달리 **같은 리스트**가 넘어가서, 함수 안에서 `append`하면 밖에도 반영됩니다.                    |

### 실습 1. 함수 만들기와 호출

```python
def say_hello():
    print("안녕하세요!")
    print("AI Chat Studio입니다.")

say_hello()
say_hello()
```

```text
안녕하세요!
AI Chat Studio입니다.
안녕하세요!
AI Chat Studio입니다.
```

- `def`로 만들기만 하면 아무것도 출력되지 않습니다. 호출해야 실행됩니다.
- 확인: `say_hello()`를 3번 호출하면 `안녕하세요!`가 3번 출력됩니다.

### 실습 2. 매개변수

```python
def greet(name):
    print(name, "님, 안녕하세요!")

greet("홍길동")
greet("김철수")

def show_total(input_tokens, output_tokens):
    total = input_tokens + output_tokens
    print("전체 Token:", total)

show_total(10, 30)
show_total(100, 20)
```

```text
홍길동 님, 안녕하세요!
김철수 님, 안녕하세요!
전체 Token: 40
전체 Token: 120
```

- 확인: `def double(n): print(n * 2)`에 `double(5)`를 호출하면 `10`이 출력됩니다.

### 실습 3. return

```python
def add(a, b):
    return a + b

result = add(3, 4)
print(result)
print(add(10, 20) * 2)

def show_double(n):
    print(n * 2)

x = show_double(5)
print(x)

def calculate_cost(input_tokens, output_tokens):
    return (input_tokens * 0.10 + output_tokens * 0.50) / 1000000

cost = calculate_cost(3, 18)
print(f"${cost:.8f}")
```

```text
7
60
10
None
$0.00000930
```

- `show_double(5)`가 출력한 `10`은 함수 안 `print`의 결과이고, `return`이 없으므로 `x`에는 `None`이 담깁니다.
- 확인: `def minus(a, b): return a - b`에서 `result = minus(10, 3)`, `print(result * 2)`는 `14`입니다.

### 실습 4. 변수의 범위

```python
def make_secret():
    secret = "함수 안의 값"
    print(secret)

make_secret()
print(secret)
```

```text
함수 안의 값
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
NameError: name 'secret' is not defined
```

```python
greeting = "안녕"
def show_greeting():
    print(greeting)

show_greeting()

def add_one(value):
    value = value + 1
    return value

number = 10
new_number = add_one(number)
print(number)
print(new_number)
```

```text
안녕
10
11
```

- 함수 안 변수는 밖에서 쓰면 `NameError`가 납니다. (일부러 낸 오류)
- 함수 밖 변수는 함수 안에서 **읽을 수** 있습니다.
- 숫자를 넘기면 복사본이 넘어가므로 함수 안에서 바꿔도 밖의 `number`는 그대로입니다. 바뀐 값은 `return`으로 돌려받습니다.
- 확인: `def f(x): y = x + 1; return y`에서 `a = f(5)`, `print(a)`는 `6`이고, `print(y)`는 `None`이 아니라 **`NameError`** 입니다. `y`가 함수 밖에는 존재하지 않는 이름이기 때문입니다.

### 실습 5. 기본값 매개변수

```python
def greet(name, greeting="안녕하세요"):
    print(greeting, name)

greet("홍길동")
greet("홍길동", "반갑습니다")

def calculate_cost(input_tokens, output_tokens, input_price=0.10, output_price=0.50):
    return (input_tokens * input_price + output_tokens * output_price) / 1000000

print(f"${calculate_cost(3, 18):.8f}")
print(f"${calculate_cost(3, 18, 2, 10):.8f}")
```

```text
안녕하세요 홍길동
반갑습니다 홍길동
$0.00000930
$0.00018600
```

- 단가를 안 넘기면 기본 단가, 넘기면 넘긴 단가로 계산합니다. 같은 함수로 단가만 바꿔 계산할 수 있습니다.
- 확인: `def hi(name="손님"): print(name, "님")`에서 `hi()`는 `손님 님`, `hi("김")`은 `김 님`입니다.

### 실습 6. 리스트를 함수에 넘기기

```python
def add_message(messages, role, content):
    messages.append({"role": role, "content": content})

messages = []
add_message(messages, "user", "안녕")
add_message(messages, "assistant", "안녕하세요!")
print(len(messages))
print(messages)

def show_messages(messages):
    for message in messages:
        if message["role"] == "user":
            print("사용자:", message["content"])
        else:
            print("AI:", message["content"])

show_messages(messages)
```

```text
2
[{'role': 'user', 'content': '안녕'}, {'role': 'assistant', 'content': '안녕하세요!'}]
사용자: 안녕
AI: 안녕하세요!
```

- 리스트는 같은 리스트가 넘어가므로 `return` 없이도 함수 안의 `append`가 밖의 리스트에 반영됩니다.
- 확인: `def add_item(items, x): items.append(x)`에서 `data = [1]`, `add_item(data, 2)`, `print(data)`는 `[1, 2]`입니다.

### 실습 7. app.py를 함수로 정리

`app.py` 전체 코드입니다.

```python
# AI Chat Studio Python - 함수로 정리한 챗봇

# ===== 함수 모음 (함수는 사용하기 전에, 위쪽에 만듭니다) =====

def get_answer(question):
    # 원래는 Claude가 답변을 만듭니다. 지금은 단어를 보고 고릅니다.
    question_lower = question.lower()

    if "안녕" in question:
        return "안녕하세요! 무엇을 도와드릴까요?"
    elif "비용" in question or "가격" in question:
        return "비용은 입력 Token과 출력 Token의 양으로 계산돼요."
    elif "hello" in question_lower:
        return "Hello! How can I help you?"
    else:
        return "아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다!"


def calculate_cost(input_tokens, output_tokens, input_price=0.10, output_price=0.50):
    # 예시 단가: 100만 Token당 달러 (실제 단가는 브랜치 15에서 다시 확인합니다)
    return (input_tokens * input_price + output_tokens * output_price) / 1000000


def add_message(messages, role, content):
    messages.append({"role": role, "content": content})


def show_messages(messages):
    for message in messages:
        if message["role"] == "user":
            print("사용자:", message["content"])
        else:
            print("AI:", message["content"])


# ===== 프로그램 시작 =====

print("AI Chat Studio Python에 오신 것을 환영합니다!")

name = input("이름을 입력하세요: ")

print(name, "님, 반갑습니다.")
print("대화를 끝내려면 '종료', 기록을 보려면 '기록'을 입력하세요.")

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

    # 빈 입력이면 이번 바퀴만 건너뜁니다.
    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    print("[1] 프로그램이 질문을 받았습니다:", question)

    # 2단계: 원래는 여기서 Claude 서버로 질문을 보냅니다.
    print("[2] (가짜) Claude 서버로 보냅니다...")

    # 3단계: 답변을 만듭니다.
    answer = get_answer(question)
    print("[3] 받은 답변:", answer)

    # 질문과 답변을 메시지 구조로 쌓습니다.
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

입력: `홍길동` → `안녕` → `토큰 비용이 궁금해요` → `기록` → `종료`

```text
AI Chat Studio Python에 오신 것을 환영합니다!
이름을 입력하세요: 홍길동
홍길동 님, 반갑습니다.
대화를 끝내려면 '종료', 기록을 보려면 '기록'을 입력하세요.

AI에게 물어볼 말을 입력하세요: 안녕
[1] 프로그램이 질문을 받았습니다: 안녕
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: 안녕하세요! 무엇을 도와드릴까요?
이번 비용: $0.00000920
누적 비용: $0.00000920

AI에게 물어볼 말을 입력하세요: 토큰 비용이 궁금해요
[1] 프로그램이 질문을 받았습니다: 토큰 비용이 궁금해요
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: 비용은 입력 Token과 출력 Token의 양으로 계산돼요.
이번 비용: $0.00001760
누적 비용: $0.00002680

AI에게 물어볼 말을 입력하세요: 기록
----- 대화 기록 -----
사용자: 안녕
AI: 안녕하세요! 무엇을 도와드릴까요?
사용자: 토큰 비용이 궁금해요
AI: 비용은 입력 Token과 출력 Token의 양으로 계산돼요.
기록 개수: 4

AI에게 물어볼 말을 입력하세요: 종료

----- 대화 종료 -----
홍길동 님, 안녕히 가세요!
총 대화 횟수: 2
저장된 메시지 개수: 4
총 누적 비용: $0.00002680
```

- 화면 결과는 07과 완전히 같고, 코드 구조만 정리되었습니다.
- 함수는 사용하는 줄보다 **위쪽**에 만들어야 합니다.
- 가짜 답변 규칙은 `get_answer`만, 단가는 `calculate_cost`만 고치면 됩니다. 브랜치 15에서 진짜 Claude를 연결할 때 `get_answer`의 내용만 바꾸게 됩니다.

### 자주 발생하는 오류

| 증상                                                         | 원인과 해결                                                            |
| ------------------------------------------------------------ | ---------------------------------------------------------------------- |
| `IndentationError: expected an indented block`               | 함수 안쪽 줄의 들여쓰기 4칸이 없습니다.                                |
| `NameError: name '함수이름' is not defined`                  | `def`를 안 했거나, 함수를 사용하는 줄보다 아래에 `def`가 있습니다.     |
| 호출했는데 아무것도 안 나옴                                  | 호출할 때 괄호 `()`를 빼먹었습니다.                                    |
| `TypeError: ... missing 1 required positional argument`      | 매개변수 개수만큼 값을 넘기지 않았습니다.                              |
| 변수에 `None`이 담김 / 화면에 `None`이 나옴                  | 함수에 `return`이 없고 `print`만 있습니다.                             |
| `NameError: name 'y' is not defined`                         | 함수 안 변수를 밖에서 썼습니다. 필요한 값은 `return`으로 돌려받습니다. |
| `SyntaxError: non-default argument follows default argument` | 기본값 있는 매개변수가 기본값 없는 매개변수보다 앞에 있습니다.         |

### 확인 문제

**문제 1.** `def`로 함수를 만들기만 하고 호출하지 않으면 화면에 무엇이 출력될까요?

<details>
<summary>정답 보기</summary>

아무것도 출력되지 않습니다. 호출해야 실행됩니다.

</details>

**문제 2.** `print(...)`와 `return ...`의 차이는 무엇일까요?

<details>
<summary>정답 보기</summary>

`print`는 화면에 보여 줄 뿐 값을 돌려주지 않고, `return`은 값을 함수 밖으로 돌려줘서 변수에 담거나 계산에 쓸 수 있습니다.

</details>

**문제 3.** 함수 안에서 만든 변수 `y`를 함수 밖에서 `print(y)`하면 어떻게 될까요?

<details>
<summary>정답 보기</summary>

`NameError`가 납니다. 지역변수는 함수가 끝나면 사라집니다.

</details>

**문제 4.** `def hi(name="손님"):`에서 `hi()`를 호출하면 `name`에는 무엇이 들어갈까요?

<details>
<summary>정답 보기</summary>

기본값 `"손님"`이 들어갑니다.

</details>

**문제 5.** 리스트를 함수에 넘겨 함수 안에서 `append`하면, 함수 밖의 리스트는 어떻게 될까요?

<details>
<summary>정답 보기</summary>

같은 리스트가 넘어가므로 밖의 리스트에도 값이 추가됩니다.

</details>

### 핵심 정리

- 함수는 `def 이름(매개변수):`로 만들고 `이름(값)`으로 호출합니다. 만들기만 하면 실행되지 않습니다.
- 값을 돌려받으려면 `return`을 쓰고, `print`는 화면에 보여 줄 뿐입니다.
- 함수 안 변수는 밖에서 쓸 수 없습니다. 필요한 값은 `return`으로 돌려받습니다.
- 기본값 매개변수로 자주 쓰는 값(단가 등)을 매번 넘기지 않아도 됩니다.
- 리스트는 같은 리스트가 함수로 넘어가므로 함수 안 `append`가 밖에 반영됩니다.
- `app.py`는 이제 `get_answer`, `calculate_cost`, `add_message`, `show_messages`로 역할이 나뉘어 있고, 결과는 07과 같습니다.
