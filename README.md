## 07. 딕셔너리

> 브랜치: `07` / 예상 시간: 2.5시간

### 이번 브랜치의 목표

이름표(키)로 값을 꺼내는 딕셔너리를 배우고, `app.py`의 대화 기록을 Claude API와 같은 **메시지 구조**(`role`, `content`를 가진 딕셔너리의 리스트)로 바꿉니다.

### 핵심 개념

| 개념                              | 설명                                                                             |
| --------------------------------- | -------------------------------------------------------------------------------- |
| 딕셔너리                          | `{키: 값, 키: 값}`. 이름표(키)로 값을 꺼냅니다.                                  |
| `딕셔너리[키]`                    | 값을 꺼냅니다. 없는 키면 `KeyError`가 납니다.                                    |
| `딕셔너리[키] = 값`               | 키가 없으면 추가, 있으면 수정합니다.                                             |
| `del 딕셔너리[키]`                | 그 쌍을 삭제합니다.                                                              |
| `키 in 딕셔너리`                  | 그 **키**가 있는지 `True`/`False`로 알려 줍니다. 값은 확인하지 않습니다.         |
| `get(키)`                         | 키가 없어도 오류 없이 `None`을 돌려줍니다.                                       |
| `get(키, 기본값)`                 | 키가 없으면 기본값을 돌려줍니다.                                                 |
| `keys()`, `values()`, `items()`   | 키 전체, 값 전체, `(키, 값)` 쌍 전체입니다.                                      |
| `for 키, 값 in 딕셔너리.items():` | 키와 값을 한 번에 받아 반복합니다.                                               |
| `None`                            | "아무 값도 없음"을 뜻하는 특별한 값입니다.                                       |
| 메시지 구조                       | `{"role": "user" 또는 "assistant", "content": "말한 내용"}`을 리스트에 담습니다. |

### 실습 1. 딕셔너리 만들기와 키로 꺼내기

```python
person = {"name": "홍길동", "age": 30}
print(person)
print(person["name"])
print(person["age"])
print(person["city"])
```

```text
{'name': '홍길동', 'age': 30}
홍길동
30
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
KeyError: 'city'
```

- 마지막 줄의 `KeyError`는 일부러 낸 오류입니다. `city` 키가 없기 때문입니다.
- 확인: `message = {"role": "user", "content": "안녕"}`일 때 `message["content"]`는 `안녕`입니다.

### 실습 2. 추가, 수정, 삭제

```python
person = {"name": "홍길동", "age": 30}
person["city"] = "서울"
print(person)
person["age"] = 31
print(person)
del person["city"]
print(person)
print(len(person))
```

```text
{'name': '홍길동', 'age': 30, 'city': '서울'}
{'name': '홍길동', 'age': 31, 'city': '서울'}
{'name': '홍길동', 'age': 31}
2
```

- 없는 키에 값을 넣으면 추가, 있는 키에 값을 넣으면 수정입니다.
- 확인: `info = {"a": 1}`에 `info["b"] = 2`, `info["a"] = 9` 후 출력하면 `{'a': 9, 'b': 2}`입니다.

### 실습 3. 키 확인과 get

```python
person = {"name": "홍길동", "age": 30}
print("name" in person)
print("city" in person)
print("홍길동" in person)
print(person.get("name"))
print(person.get("city"))
print(person.get("city", "모름"))
```

```text
True
False
False
홍길동
None
모름
```

- `"홍길동" in person`은 `False`입니다. `in`은 키만 확인하고, `홍길동`은 값이기 때문입니다.
- 확인: `info = {"a": 1}`에서 `print("a" in info, info.get("b", 0))`은 `True 0`입니다.

### 실습 4. keys, values, items

```python
person = {"name": "홍길동", "age": 30}
print(list(person.keys()))
print(list(person.values()))
for key in person:
    print(key)
for key, value in person.items():
    print(key, value)
```

```text
['name', 'age']
['홍길동', 30]
name
age
name 홍길동
age 30
```

- `for key in person:`은 값이 아니라 **키**를 꺼냅니다.
- 확인: `info = {"x": 1, "y": 2}`를 `items()`로 반복하면 `x 1`, `y 2`가 출력됩니다.

### 실습 5. 딕셔너리를 리스트에 담기 (메시지 구조)

```python
messages = []
messages.append({"role": "user", "content": "안녕"})
messages.append({"role": "assistant", "content": "안녕하세요!"})
print(messages)
print(len(messages))
print(messages[0])
print(messages[0]["content"])
print(messages[-1]["role"])
for message in messages:
    print(message["role"], ":", message["content"])
```

```text
[{'role': 'user', 'content': '안녕'}, {'role': 'assistant', 'content': '안녕하세요!'}]
2
{'role': 'user', 'content': '안녕'}
안녕
assistant
user : 안녕
assistant : 안녕하세요!
```

- `role`은 누가 한 말인지(`user`는 사용자, `assistant`는 AI), `content`는 말한 내용입니다.
- 리스트 안의 딕셔너리는 `messages[0]["content"]`처럼 **번호 → 키** 순서로 꺼냅니다.
- 확인: `messages = [{"role": "user", "content": "A"}]`에 `{"role": "assistant", "content": "B"}`를 `append`한 뒤 `messages[1]["content"]`는 `B`입니다.

### 실습 6. 질문과 답변을 메시지로 쌓기

```python
messages = []
question = "안녕"
answer = "안녕하세요!"
messages.append({"role": "user", "content": question})
messages.append({"role": "assistant", "content": answer})
question = "비용이 궁금해요"
answer = "Token으로 계산돼요."
messages.append({"role": "user", "content": question})
messages.append({"role": "assistant", "content": answer})
print(len(messages))
for message in messages:
    if message["role"] == "user":
        print("사용자:", message["content"])
    else:
        print("AI:", message["content"])
print(messages[-2:])
```

```text
4
사용자: 안녕
AI: 안녕하세요!
사용자: 비용이 궁금해요
AI: Token으로 계산돼요.
[{'role': 'user', 'content': '비용이 궁금해요'}, {'role': 'assistant', 'content': 'Token으로 계산돼요.'}]
```

- 확인: `user`, `assistant`, `user` 메시지가 담긴 리스트에서 `role`이 `"user"`인 것을 세면 `2`입니다.

### 실습 7. app.py에 메시지 구조 적용

`app.py` 전체 코드입니다.

```python
# AI Chat Studio Python - 반복 대화 + 메시지 구조 기록 + 누적 비용 계산

print("AI Chat Studio Python에 오신 것을 환영합니다!")

name = input("이름을 입력하세요: ")

print(name, "님, 반갑습니다.")
print("대화를 끝내려면 '종료', 기록을 보려면 '기록'을 입력하세요.")

# 교육용 가정: 글자 수 = Token 수 (실제 Token 수와는 다를 수 있습니다)
# 예시 단가: 100만 Token당 달러 (실제 단가는 브랜치 15에서 다시 확인합니다)
input_price = 0.10
output_price = 0.50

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
        for message in messages:
            if message["role"] == "user":
                print("사용자:", message["content"])
            else:
                print("AI:", message["content"])
        print(f"기록 개수: {len(messages)}")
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

    # 질문과 답변을 메시지 구조로 쌓습니다.
    messages.append({"role": "user", "content": question})
    messages.append({"role": "assistant", "content": answer})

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

- `message["role"] == "user"`가 `False`이면 `else:`가 실행되어 `AI:`가 붙어 출력됩니다.
- `messages`는 이제 Claude API에 보내는 메시지 목록과 같은 모양입니다. (브랜치 16)
- `messages = []`는 `while` 위에서 한 번만 만듭니다. 안에 두면 매번 비워집니다.

### 자주 발생하는 오류

| 증상                                       | 원인과 해결                                                              |
| ------------------------------------------ | ------------------------------------------------------------------------ |
| `KeyError: 'city'`                         | 없는 키를 꺼냈습니다. `get`을 쓰면 오류 없이 `None`이 나옵니다.          |
| `NameError: name 'name'`                   | 키에 따옴표를 빼먹었습니다. `person["name"]`입니다.                      |
| `TypeError: list indices must be integers` | 리스트에 키를 썼습니다. `messages[0]["content"]`처럼 번호를 먼저 씁니다. |
| `ValueError: too many values to unpack`    | `for key, value in person:`에서 `.items()`를 빼먹었습니다.               |
| 기록에서 모두 `AI:`로 나옴                 | `"user"` 철자나 `==` 비교가 틀렸습니다.                                  |

### 확인 문제

**문제 1.** `person = {"name": "홍길동", "age": 30}`일 때 `"홍길동" in person`은 `True`일까요, `False`일까요?

<details>
<summary>정답 보기</summary>

`False`입니다. `in`은 키만 확인하고, `홍길동`은 값입니다.

</details>

**문제 2.** 없는 키를 오류 없이 꺼내려면 어떤 방법을 쓸까요?

<details>
<summary>정답 보기</summary>

`딕셔너리.get(키)` 또는 `딕셔너리.get(키, 기본값)`을 씁니다.

</details>

**문제 3.** Claude API 메시지 하나의 구조에서 `role`과 `content`는 각각 무엇을 뜻할까요?

<details>
<summary>정답 보기</summary>

`role`은 누가 한 말인지(`user` 또는 `assistant`), `content`는 말한 내용입니다.

</details>

**문제 4.** `messages = [{"role": "user", "content": "A"}]`일 때 `A`를 꺼내는 코드는 무엇일까요?

<details>
<summary>정답 보기</summary>

`messages[0]["content"]`

</details>

### 핵심 정리

- 딕셔너리는 `{키: 값}` 쌍이고, 키로 값을 꺼냅니다. 없는 키는 `KeyError`가 나므로 `get`이나 `in`으로 안전하게 다룹니다.
- 키가 없으면 추가, 있으면 수정, `del`로 삭제합니다.
- `items()`를 쓰면 키와 값을 한 번에 받아 반복할 수 있습니다.
- Claude API의 메시지는 `{"role": ..., "content": ...}` 딕셔너리를 리스트에 담은 구조입니다.
- `app.py`는 이제 대화 기록을 이 메시지 구조로 쌓고, `기록`을 입력하면 `role`에 따라 `사용자:`/`AI:`로 보여 줍니다.
