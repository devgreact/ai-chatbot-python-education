## 05. 반복문 (while, for)

> 브랜치: `05` / 예상 시간: 2.5시간

### 이번 브랜치의 목표

같은 일을 여러 번 반복하는 `while`과 `for`를 배우고, `app.py`가 `종료`를 입력할 때까지 계속 대화하면서 대화 횟수와 누적 비용을 보여 주게 만듭니다.

### 핵심 개념

| 개념                | 설명                                                                           |
| ------------------- | ------------------------------------------------------------------------------ |
| `while 조건:`       | 조건이 `True`인 동안 반복합니다. 처음부터 `False`면 한 번도 실행되지 않습니다. |
| `while True:`       | 끝없이 반복합니다. `break`로 빠져나옵니다.                                     |
| `break`             | 반복 **전체를 끝냅니다.**                                                      |
| `continue`          | **이번 바퀴만 건너뛰고** 다음 바퀴로 갑니다.                                   |
| `for 변수 in 모음:` | 모음에서 값을 하나씩 꺼내 반복합니다.                                          |
| `range(끝)`         | 0부터 `끝-1`까지의 숫자입니다.                                                 |
| `range(시작, 끝)`   | `시작`부터 `끝-1`까지의 숫자입니다.                                            |
| 누적                | 반복 **전에** 0으로 시작하고, 반복 **안에서** 더합니다.                        |

### 실습 1. while 반복

```python
count = 1
while count <= 3:
    print(count)
    count = count + 1
print("반복 끝")
```

```text
1
2
3
반복 끝
```

- `count`가 4가 되면 `count <= 3`이 `False`가 되어 반복이 끝납니다.
- 조건이 처음부터 `False`면 한 번도 반복하지 않습니다.
- `print("반복 끝")`은 들여쓰기가 없으므로 반복이 끝난 뒤 한 번만 실행됩니다.

### 실습 2. while True와 break

```python
while True:
    text = input("입력(종료하려면 종료): ")
    if text == "종료":
        break
    print("입력한 말:", text)
```

```text
입력(종료하려면 종료): 안녕
입력한 말: 안녕
입력(종료하려면 종료): 종료
```

### 실습 3. for와 range

```python
for number in range(3):
    print(number)
for number in range(1, 4):
    print(number)
```

```text
0
1
2
1
2
3
```

### 실습 4. 글자 하나씩 꺼내기

```python
for letter in "AI":
    print(letter)
```

```text
A
I
```

문자열은 글자 하나씩 꺼낼 수 있어서, `"AI"`는 2번 반복됩니다.

### 실습 5. 누적하기

```python
total = 0
for number in range(1, 6):
    total = total + number
print(total)
count = 0
for letter in "banana":
    if letter == "a":
        count = count + 1
print(count)
```

```text
15
3
```

- `total`은 `1 + 2 + 3 + 4 + 5 = 15`입니다.
- `"banana"`에는 `a`가 3개 있습니다.
- `range(1, 4)`의 숫자를 모두 더하면 `1 + 2 + 3 = 6`입니다.

### 실습 6. continue

```python
for number in range(1, 6):
    if number == 3:
        continue
    print(number)
```

```text
1
2
4
5
```

`number`가 3일 때만 `print`를 건너뜁니다. `break`였다면 `1, 2`만 출력됩니다. 확인 문제: `range(1, 5)`에서 `number == 2`일 때 `continue`하면 `1, 3, 4`가 출력됩니다.

### 실습 7. app.py에 반복 적용

핵심 구조입니다. (전체 코드는 이 브랜치의 `app.py`)

```python
chat_count = 0
total_cost = 0

while True:
    question = input("\nAI에게 물어볼 말을 입력하세요: ")
    question = question.strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    # (가짜 답변 만들기, 비용 계산)

    chat_count = chat_count + 1
    total_cost = total_cost + cost
```

입력: `홍길동` → `안녕` → (빈 입력) → `토큰 비용이 궁금해요` → `종료`

```text
AI Chat Studio Python에 오신 것을 환영합니다!
이름을 입력하세요: 홍길동
홍길동 님, 반갑습니다.
대화를 끝내려면 '종료'를 입력하세요.

AI에게 물어볼 말을 입력하세요: 안녕
[1] 프로그램이 질문을 받았습니다: 안녕
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: 안녕하세요! 무엇을 도와드릴까요?
이번 비용: $0.00000920
누적 비용: $0.00000920

AI에게 물어볼 말을 입력하세요:
질문이 비어 있어요. 다시 입력해 주세요.

AI에게 물어볼 말을 입력하세요: 토큰 비용이 궁금해요
[1] 프로그램이 질문을 받았습니다: 토큰 비용이 궁금해요
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: 비용은 입력 Token과 출력 Token의 양으로 계산돼요.
이번 비용: $0.00001760
누적 비용: $0.00002680

AI에게 물어볼 말을 입력하세요: 종료

----- 대화 종료 -----
홍길동 님, 안녕히 가세요!
총 대화 횟수: 2
총 누적 비용: $0.00002680
```

- 빈 입력은 `continue`로 건너뛰므로 `chat_count`가 늘지 않습니다. 그래서 총 대화 횟수는 3이 아니라 2입니다.
- `chat_count`와 `total_cost`를 `while` 안에서 0으로 만들면 매번 0으로 되돌아가므로, 반드시 반복 **위**에 둡니다.

### 자주 발생하는 오류

| 증상                         | 원인과 해결                                                          |
| ---------------------------- | -------------------------------------------------------------------- |
| 종료가 안 되고 계속 반복됨   | `break`가 없거나 조건이 바뀌지 않습니다. `Ctrl+C`로 강제 종료합니다. |
| 합계가 마지막 값 하나만 나옴 | `total = 0`이 반복 안에 들어갔습니다.                                |
| `IndentationError`           | 들여쓰기(4칸 단위)가 맞지 않습니다.                                  |

### 확인 문제

**문제 1.** 처음부터 조건이 `False`인 `while`은 몇 번 반복될까요?

<details>
<summary>정답 보기</summary>

한 번도 반복되지 않습니다.

</details>

**문제 2.** `range(1, 4)`의 숫자를 모두 더하면 얼마일까요?

<details>
<summary>정답 보기</summary>

`1 + 2 + 3 = 6`

</details>

**문제 3.** `break`와 `continue`의 차이는 무엇일까요?

<details>
<summary>정답 보기</summary>

`break`는 반복 전체를 끝내고, `continue`는 이번 바퀴만 건너뛰고 다음 바퀴를 계속합니다.

</details>

**문제 4.** 누적용 변수(`total = 0`)는 반복의 안과 밖 중 어디에 두어야 할까요?

<details>
<summary>정답 보기</summary>

밖(위)입니다. 안에 두면 매 바퀴 0으로 되돌아갑니다.

</details>

### 핵심 정리

- `while`은 조건이 `True`인 동안, `for`는 모음의 값을 하나씩 꺼내며 반복합니다.
- `break`는 반복을 끝내고 `continue`는 이번 바퀴만 건너뜁니다.
- 누적은 반복 전 `0`으로 시작하고, 반복 안에서 `total = total + 값`으로 더합니다.
- `app.py`는 이제 `종료`를 입력할 때까지 대화하고 대화 횟수와 누적 비용을 보여 줍니다.

`app.py` 전체 코드입니다.

```python
# AI Chat Studio Python - 반복 대화 + 누적 비용 계산

print("AI Chat Studio Python에 오신 것을 환영합니다!")

name = input("이름을 입력하세요: ")

print(name, "님, 반갑습니다.")
print("대화를 끝내려면 '종료'를 입력하세요.")

# 교육용 가정: 글자 수 = Token 수 (실제 Token 수와는 다를 수 있습니다)
# 예시 단가: 100만 Token당 달러 (실제 단가는 브랜치 15에서 다시 확인합니다)
input_price = 0.10
output_price = 0.50

# 반복 전에 누적용 변수를 0으로 만듭니다.
chat_count = 0
total_cost = 0

while True:
    # 1단계: 사용자의 질문을 받습니다.
    question = input("\nAI에게 물어볼 말을 입력하세요: ")
    question = question.strip()

    # 종료 입력이면 반복 전체를 끝냅니다.
    if question == "종료":
        break

    # 빈 입력이면 이번 바퀴만 건너뜁니다.
    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    print("[1] 프로그램이 질문을 받았습니다:", question)

    # 2단계: 원래는 여기서 Claude 서버로 질문을 보냅니다.
    print("[2] (가짜) Claude 서버로 보냅니다...")

    # 3단계: 원래는 Claude가 답변을 만듭니다. 지금은 단어를 보고 고릅니다.
    question_lower = question.lower()

    if "안녕" in question:
        answer = "안녕하세요! 무엇을 도와드릴까요?"
    elif "비용" in question or "가격" in question:
        answer = "비용은 입력 Token과 출력 Token의 양으로 계산돼요."
    elif "hello" in question_lower:
        answer = "Hello! How can I help you?"
    else:
        answer = "아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다!"

    print("[3] 받은 답변:", answer)

    # 이번 대화의 비용을 계산합니다.
    input_tokens = len(question)
    output_tokens = len(answer)
    cost = (input_tokens * input_price + output_tokens * output_price) / 1000000

    # 누적합니다.
    chat_count = chat_count + 1
    total_cost = total_cost + cost

    print(f"이번 비용: ${cost:.8f}")
    print(f"누적 비용: ${total_cost:.8f}")

# 반복이 끝난 뒤 요약을 보여 줍니다.
print("\n----- 대화 종료 -----")
print(name, "님, 안녕히 가세요!")
print(f"총 대화 횟수: {chat_count}")
print(f"총 누적 비용: ${total_cost:.8f}")
```
