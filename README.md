## 06. 리스트

> 브랜치: `06` / 예상 시간: 2.5시간

### 이번 브랜치의 목표

여러 값을 순서대로 담는 리스트를 배우고, `app.py`가 질문과 답변을 대화 기록 리스트에 쌓고 `기록`을 입력하면 보여 주게 만듭니다.

### 핵심 개념

| 개념                    | 설명                                                                           |
| ----------------------- | ------------------------------------------------------------------------------ |
| 리스트                  | `[값1, 값2, 값3]`. 여러 값을 순서대로 한 변수에 담습니다.                      |
| 인덱스                  | 각 칸의 번호입니다. **0부터** 시작합니다. `리스트[-1]`은 맨 뒤 값입니다.       |
| `append(값)`            | 맨 뒤에 추가합니다.                                                            |
| `리스트[번호] = 값`     | 그 번호의 값을 바꿉니다.                                                       |
| `remove(값)`            | 그 값을 찾아 삭제합니다.                                                       |
| `pop()`                 | 맨 뒤 값을 꺼내면서 삭제합니다.                                                |
| `len(리스트)`           | 값의 개수입니다.                                                               |
| `값 in 리스트`          | 리스트 안에 값이 있는지 `True`/`False`로 알려 줍니다.                          |
| 슬라이싱                | `리스트[시작:끝]`. 끝 번호는 포함되지 않습니다. 원래 리스트는 바뀌지 않습니다. |
| `split()`               | 문자열을 쪼개 리스트로 만듭니다.                                               |
| `"구분자".join(리스트)` | 리스트(문자열만)를 하나의 문자열로 합칩니다.                                   |

### 실습 1. 리스트 만들기와 인덱스

```python
fruits = ["사과", "바나나", "포도"]
print(fruits)
print(fruits[0])
print(fruits[2])
print(fruits[-1])
print(fruits[3])
```

```text
['사과', '바나나', '포도']
사과
포도
포도
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
IndexError: list index out of range
```

- 마지막 줄의 `IndexError`는 일부러 낸 오류입니다. 칸이 3개라 번호는 0, 1, 2까지만 있습니다.
- 확인: `fruits[1]`은 `바나나`입니다.

### 실습 2. 추가, 수정, 삭제

```python
colors = ["빨강", "파랑"]
colors.append("초록")
print(colors)
colors[1] = "노랑"
print(colors)
colors.remove("빨강")
print(colors)
last = colors.pop()
print(last)
print(colors)
```

```text
['빨강', '파랑', '초록']
['빨강', '노랑', '초록']
['노랑', '초록']
초록
['노랑']
```

- `append`, `remove`는 리스트를 바꾸기만 하고 화면에는 아무것도 출력하지 않습니다.
- 확인: `nums = [1, 2, 3]`에 `append(4)`, `nums[0] = 9` 후 출력하면 `[9, 2, 3, 4]`입니다.

### 실습 3. len, in, for

```python
fruits = ["사과", "바나나", "포도"]
print(len(fruits))
print("사과" in fruits)
print("딸기" in fruits)
print("딸기" not in fruits)
for fruit in fruits:
    print(fruit)
empty = []
print(len(empty))
```

```text
3
True
False
True
사과
바나나
포도
0
```

- 확인: `names = ["가", "나"]`에 `append("다")` 후 `print(len(names), "라" in names)`는 `3 False`입니다.

### 실습 4. 슬라이싱

```python
fruits = ["사과", "바나나", "포도", "딸기", "수박"]
print(fruits[0:2])
print(fruits[1:4])
print(fruits[:3])
print(fruits[3:])
print(fruits[-2:])
print(fruits)
```

```text
['사과', '바나나']
['바나나', '포도', '딸기']
['사과', '바나나', '포도']
['딸기', '수박']
['딸기', '수박']
['사과', '바나나', '포도', '딸기', '수박']
```

- 확인: `nums = [10, 20, 30, 40, 50]`에서 `nums[1:3]`은 `[20, 30]`, `nums[-2:]`는 `[40, 50]`입니다.

### 실습 5. split과 join

```python
text = "사과 바나나 포도"
words = text.split()
print(words)
print(len(words))
print("a,b,c".split(","))
print("-".join(words))
print(" ".join(words))
```

```text
['사과', '바나나', '포도']
3
['a', 'b', 'c']
사과-바나나-포도
사과 바나나 포도
```

- 확인: `"-".join(["1", "2", "3"])`은 `1-2-3`입니다.

### 실습 6. 대화 기록 쌓기

```python
history = []
history.append("사용자: 안녕")
history.append("AI: 안녕하세요!")
history.append("사용자: 비용이 궁금해요")
history.append("AI: 비용은 Token으로 계산돼요.")
print(len(history))
for line in history:
    print(line)
print(history[-2:])
```

```text
4
사용자: 안녕
AI: 안녕하세요!
사용자: 비용이 궁금해요
AI: 비용은 Token으로 계산돼요.
['사용자: 비용이 궁금해요', 'AI: 비용은 Token으로 계산돼요.']
```

- `history[-2:]`처럼 최근 기록만 꺼내는 방법은 대화가 길어질 때 쓰입니다. (브랜치 26)
- 확인: `["a", "b", "c"]`에 `append("d")` 후 `history[-2:]`는 `['c', 'd']`입니다.

### 실습 7. app.py에 대화 기록 적용

`app.py` 전체 코드입니다.

```python
# AI Chat Studio Python - 반복 대화 + 대화 기록 + 누적 비용 계산

print("AI Chat Studio Python에 오신 것을 환영합니다!")

name = input("이름을 입력하세요: ")

print(name, "님, 반갑습니다.")
print("대화를 끝내려면 '종료', 기록을 보려면 '기록'을 입력하세요.")

# 교육용 가정: 글자 수 = Token 수 (실제 Token 수와는 다를 수 있습니다)
# 예시 단가: 100만 Token당 달러 (실제 단가는 브랜치 15에서 다시 확인합니다)
input_price = 0.10
output_price = 0.50

# 반복 전에 누적용 변수와 기록용 리스트를 만듭니다.
chat_count = 0
total_cost = 0
history = []

while True:
    # 1단계: 사용자의 질문을 받습니다.
    question = input("\nAI에게 물어볼 말을 입력하세요: ")
    question = question.strip()

    # 종료 입력이면 반복 전체를 끝냅니다.
    if question == "종료":
        break

    # 기록 입력이면 지금까지의 대화를 보여 주고 이번 바퀴를 건너뜁니다.
    if question == "기록":
        print("----- 대화 기록 -----")
        for line in history:
            print(line)
        print(f"기록 개수: {len(history)}")
        continue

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

    # 질문과 답변을 기록에 쌓습니다.
    history.append("사용자: " + question)
    history.append("AI: " + answer)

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
print(f"저장된 기록 개수: {len(history)}")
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
저장된 기록 개수: 4
총 누적 비용: $0.00002680
```

- `history = []`는 `while` 위에서 한 번만 만듭니다. 안에 두면 매번 비워집니다.
- 한 번의 대화마다 질문과 답변 2개가 쌓이므로, 저장된 기록 개수는 총 대화 횟수의 2배입니다.
- `기록`은 `continue`로 건너뛰므로 대화 횟수와 비용에 포함되지 않습니다.

### 자주 발생하는 오류

| 증상                                                | 원인과 해결                                                     |
| --------------------------------------------------- | --------------------------------------------------------------- |
| `IndexError: list index out of range`               | 없는 번호를 꺼냈습니다. 번호는 0부터, 마지막은 `len - 1`입니다. |
| `ValueError: list.remove(x): x not in list`         | 리스트에 없는 값을 지우려 했습니다.                             |
| `TypeError: sequence item 0: expected str instance` | `join`할 리스트 안에 숫자가 있습니다.                           |
| 기록이 항상 비어 있음                               | `history = []`가 `while` 안에 들어갔습니다.                     |

### 확인 문제

**문제 1.** `fruits = ["사과", "바나나", "포도"]`일 때 `fruits[1]`과 `fruits[-1]`은 각각 무엇일까요?

<details>
<summary>정답 보기</summary>

`바나나`, `포도`

</details>

**문제 2.** 슬라이싱 `[1:3]`에서 끝 번호 3은 포함될까요?

<details>
<summary>정답 보기</summary>

포함되지 않습니다. 1번, 2번 값만 꺼냅니다.

</details>

**문제 3.** `"사과 바나나 포도".split()`의 결과는 무엇일까요?

<details>
<summary>정답 보기</summary>

`['사과', '바나나', '포도']`

</details>

**문제 4.** 대화 기록 리스트(`history = []`)는 반복의 안과 밖 중 어디서 만들어야 할까요?

<details>
<summary>정답 보기</summary>

밖(위)입니다. 안에서 만들면 매 바퀴 비워집니다.

</details>

### 핵심 정리

- 리스트는 여러 값을 순서대로 담고, 번호(인덱스)는 0부터 시작합니다.
- `append`로 추가하고, `리스트[번호] = 값`으로 수정하고, `remove`와 `pop`으로 삭제합니다.
- `len`, `in`, `for`, 슬라이싱으로 개수 세기, 확인, 훑기, 일부 꺼내기를 합니다.
- `split`은 문자열을 리스트로, `join`은 리스트를 문자열로 바꿉니다.
- `app.py`는 이제 질문과 답변을 대화 기록 리스트에 쌓고, `기록`을 입력하면 보여 줍니다.
