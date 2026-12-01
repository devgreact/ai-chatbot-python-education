---

## 브랜치 04. 조건문 (2.5시간)

### 학습 목표

- 값을 비교해 참(`True`)/거짓(`False`)을 알아낼 수 있다.
- `if`, `elif`, `else`로 조건에 따라 다르게 동작하는 코드를 쓸 수 있다.
- `and`, `or`, `not`으로 조건을 합칠 수 있다.
- 질문 속 단어에 따라 답변을 고르는 규칙 기반 챗봇을 만든다.

### 준비: 브랜치 만들기

```bash
git switch -c 04
git branch
git log --oneline --graph --all
```

`git branch`에서 `* 04`가 보이면 03을 이어받은 새 브랜치가 만들어진 것이다.

### 실습 방법

실습 1~6은 **파이썬 대화 모드**에서 한 줄씩 입력한다.
`python`으로 시작하고 `exit()`로 끝낸다. 아래 코드에서 `>>>`와 `...`는 화면에 나오는 표시이므로 입력하지 않는다.

---

### 실습 1. 비교 연산자와 참/거짓

두 값을 비교하면 `True` 또는 `False`가 나온다. (첫 글자는 대문자)

| 연산자    | 뜻                            | 예         | 결과    |
| --------- | ----------------------------- | ---------- | ------- |
| `==`      | 같은가?                       | `5 == 5`   | `True`  |
| `!=`      | 다른가?                       | `5 != 5`   | `False` |
| `>` `<`   | 큰가? 작은가?                 | `5 > 3`    | `True`  |
| `>=` `<=` | 크거나 같은가? 작거나 같은가? | `10 >= 10` | `True`  |

`=`는 값을 **저장**하고, `==`는 두 값이 **같은지 비교**한다.

```text
>>> print(5 > 3)
True
>>> print(5 < 3)
False
>>> print(5 == 5)
True
>>> print(5 != 5)
False
>>> print(10 >= 10)
True
>>> age = 20
>>> print(age >= 18)
True
>>> print("안녕" == "안녕")
True
>>> print(type(True))
<class 'bool'>
>>> exit()
```

확인: `3 != 3`의 결과는 `False`이다. (3과 3은 같으므로 "다른가?"는 거짓)

| 자주 발생하는 오류                      | 원인과 해결                                             |
| --------------------------------------- | ------------------------------------------------------- |
| `SyntaxError: cannot assign to literal` | `5 = 5`처럼 비교에 `=`를 한 번만 썼다. 비교는 `==`이다. |
| `NameError: name 'true' is not defined` | 소문자 `true`는 안 된다. `True`로 쓴다.                 |

---

### 실습 2. if 문과 들여쓰기

조건이 참일 때만 실행할 코드를 `if`로 만든다.

```text
if 조건:
    조건이 참일 때 실행할 코드
```

| 규칙     | 설명                                                            |
| -------- | --------------------------------------------------------------- |
| 콜론 `:` | `if 조건` 줄 끝에 반드시 붙인다.                                |
| 들여쓰기 | 다음 줄은 스페이스 4칸으로 시작한다. 들여쓴 줄만 `if`의 일이다. |

여러 줄을 입력하면 `>>>`가 `...`로 바뀐다. 마지막에 **빈 줄에서 Enter를 한 번 더** 눌러야 실행된다.

```text
>>> age = 20
>>> if age >= 18:
...     print("성인입니다")
...
성인입니다
>>> age = 15
>>> if age >= 18:
...     print("성인입니다")
...
>>>
```

`age = 15`일 때는 **아무것도 출력되지 않는다.** 조건이 `False`라서 들여쓴 코드를 건너뛴 것이며 오류가 아니다.

일부러 오류 만들어 보기 (들여쓰기 없이 입력):

```text
>>> if age >= 18:
... print("성인입니다")
  File "<stdin>", line 2
    print("성인입니다")
    ^
IndentationError: expected an indented block after 'if' statement on line 1
>>> exit()
```

| 자주 발생하는 오류          | 원인과 해결                                                |
| --------------------------- | ---------------------------------------------------------- |
| `SyntaxError: expected ':'` | `if` 줄 끝의 콜론을 빠뜨렸다.                              |
| `IndentationError`          | 들여쓰기가 없거나 칸 수가 다르다. 스페이스 4칸으로 맞춘다. |
| 입력해도 실행이 안 됨       | 빈 줄에서 Enter를 한 번 더 눌러야 한다.                    |

---

### 실습 3. if ~ else

조건이 참일 때와 거짓일 때 **각각 다른 일**을 한다. 둘 중 하나는 반드시 실행된다.

```text
if 조건:
    참일 때 실행할 코드
else:
    거짓일 때 실행할 코드
```

`else:`는 조건 없이 콜론만 붙이고, `if`와 같은 위치(맨 왼쪽)에서 시작한다.

```text
>>> age = 15
>>> if age >= 18:
...     print("성인입니다")
... else:
...     print("미성년자입니다")
...
미성년자입니다
>>> age = 20
>>> if age >= 18:
...     print("성인입니다")
... else:
...     print("미성년자입니다")
...
성인입니다
>>> exit()
```

확인: `age = 18`이면 `18 >= 18`이 `True`이므로 `성인입니다`가 출력된다. (`>=`는 같은 경우도 포함)

| 자주 발생하는 오류                      | 원인과 해결                                                      |
| --------------------------------------- | ---------------------------------------------------------------- |
| `SyntaxError: invalid syntax` (else 줄) | `else:`를 들여써서 `if`와 위치가 달라졌다. 맨 왼쪽에서 시작한다. |
| `SyntaxError: expected ':'`             | `else` 뒤 콜론을 빠뜨렸다.                                       |

---

### 실습 4. elif

갈래가 셋 이상일 때 쓴다. **위에서부터 차례로** 검사해서 **처음 참인 갈래 하나만** 실행한다.

```text
if 조건1:
    조건1이 참일 때
elif 조건2:
    조건1은 거짓, 조건2가 참일 때
else:
    모두 거짓일 때
```

질문의 글자 수로 길이를 나누는 예이다.

```text
>>> length = 150
>>> if length >= 100:
...     print("긴 질문")
... elif length >= 20:
...     print("보통 질문")
... else:
...     print("짧은 질문")
...
긴 질문
>>> length = 5
>>> if length >= 100:
...     print("긴 질문")
... elif length >= 20:
...     print("보통 질문")
... else:
...     print("짧은 질문")
...
짧은 질문
>>> length = 50
>>> if length >= 100:
...     print("긴 질문")
... elif length >= 20:
...     print("보통 질문")
... else:
...     print("짧은 질문")
...
보통 질문
>>> exit()
```

`length = 150`은 `>= 100`과 `>= 20`을 **둘 다** 만족하지만, 먼저 참이 된 첫 갈래("긴 질문")만 실행된다.
조건 순서가 중요하다. 범위가 좁은 조건(큰 수)을 위에 둔다.

| 자주 발생하는 오류      | 원인과 해결                                     |
| ----------------------- | ----------------------------------------------- |
| `SyntaxError` (elif 줄) | `elif`를 들여썼거나 콜론을 빠뜨렸다.            |
| 엉뚱한 갈래가 출력됨    | 조건 순서가 잘못되었다. 큰 수 조건을 위에 둔다. |

---

### 실습 5. and, or, not

| 연산자 | 뜻                 | 예               | 결과    |
| ------ | ------------------ | ---------------- | ------- |
| `and`  | 둘 다 참이어야 참  | `True and False` | `False` |
| `or`   | 하나라도 참이면 참 | `True or False`  | `True`  |
| `not`  | 참/거짓을 뒤집는다 | `not True`       | `False` |

```text
>>> length = 30
>>> print(length >= 5 and length <= 100)
True
>>> print(length < 5 or length > 100)
False
>>> question = "종료"
>>> print(question == "종료" or question == "quit")
True
>>> print(not (length > 100))
True
>>> length = 200
>>> print(length >= 5 and length <= 100)
False
>>> exit()
```

- `length >= 5 and length <= 100`: 5 이상 **그리고** 100 이하인가?
- `length < 5 or length > 100`: 너무 짧거나 **또는** 너무 긴가?
- `question == "종료" or question == "quit"`: 종료 명령어 중 **하나라도** 맞는가?
- `not (length > 100)`: "100보다 크다"의 반대

`or` 양쪽에는 **각각 완전한 조건**을 써야 한다. `question == "종료" or "quit"`처럼 쓰면 안 된다.

---

### 실습 6. 글자 조건

| 문법               | 뜻                            | 예                            | 결과    |
| ------------------ | ----------------------------- | ----------------------------- | ------- |
| `단어 in 글자`     | 글자 안에 단어가 들어 있는가? | `"비용" in "비용이 궁금해요"` | `True`  |
| `단어 not in 글자` | 들어 있지 않은가?             | `"종료" not in "안녕"`        | `True`  |
| `글자.lower()`     | 영어를 소문자로 바꾼 새 글자  | `"Hello".lower()`             | `hello` |

```text
>>> question = "안녕하세요, 비용이 궁금해요"
>>> print("비용" in question)
True
>>> print("종료" in question)
False
>>> print("종료" not in question)
True
>>> text = "Hello"
>>> print(text == "hello")
False
>>> print(text.lower() == "hello")
True
>>> print("hello" in "Hello Claude")
False
>>> exit()
```

영어는 대문자와 소문자가 **다른 글자**로 취급된다. 비교 전에 `lower()`로 맞춘다.
`in`의 순서는 **찾을 단어 `in` 전체 글자**이다.

---

### 실습 7. 질문에 따라 답변 고르기 (app.py)

03에서 만든 `app.py`의 고정 답변 한 줄을 지우고, 질문 속 단어를 위에서부터 검사하는 `if` 블록으로 바꾼다.

지운 줄:

```python
answer = "저는 아직 진짜 AI가 아니에요. 곧 Claude와 연결될 예정입니다!"
```

직접 입력한 블록:

```python
question_lower = question.lower()

if question == "":
    answer = "질문이 비어 있어요. 다시 입력해 주세요."
elif "안녕" in question:
    answer = "안녕하세요! 무엇을 도와드릴까요?"
elif "비용" in question or "가격" in question:
    answer = "비용은 입력 Token과 출력 Token의 양으로 계산돼요."
elif "hello" in question_lower:
    answer = "Hello! How can I help you?"
else:
    answer = "아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다!"
```

완성된 전체 코드:

**파일: `app.py`**

```python
# AI Chat Studio Python - 규칙 기반 가짜 챗봇 + 예상 비용 계산

print("AI Chat Studio Python에 오신 것을 환영합니다!")

# 사용자가 입력한 이름을 name 이라는 변수에 저장합니다.
name = input("이름을 입력하세요: ")

print(name, "님, 반갑습니다.")
print("앞으로 이 프로그램을 AI 챗봇으로 키워 나갑니다.")

# ----- 챗봇 흐름 체험 (진짜 AI 연결 전이라 가짜 답변을 사용합니다) -----

# 1단계: 사용자의 질문을 받습니다.
question = input("AI에게 물어볼 말을 입력하세요: ")
question = question.strip()  # 앞뒤 공백을 지웁니다.
print("[1] 프로그램이 질문을 받았습니다:", question)

# 2단계: 원래는 여기서 Claude 서버로 질문을 보냅니다.
print("[2] (가짜) Claude 서버로 보냅니다...")

# 3단계: 원래는 Claude가 답변을 만듭니다. 지금은 질문 속 단어를 보고 답변을 고릅니다.
question_lower = question.lower()  # 영어 대소문자를 맞추기 위해 소문자로 바꿉니다.

if question == "":
    answer = "질문이 비어 있어요. 다시 입력해 주세요."
elif "안녕" in question:
    answer = "안녕하세요! 무엇을 도와드릴까요?"
elif "비용" in question or "가격" in question:
    answer = "비용은 입력 Token과 출력 Token의 양으로 계산돼요."
elif "hello" in question_lower:
    answer = "Hello! How can I help you?"
else:
    answer = "아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다!"

print("[3] 받은 답변:", answer)

# ----- 예상 비용 계산 -----

# 교육용 가정: 글자 수 = Token 수 (실제 Token 수와는 다를 수 있습니다)
input_tokens = len(question)
output_tokens = len(answer)

# 예시 단가: 100만 Token당 달러 (실제 단가는 브랜치 15에서 다시 확인합니다)
input_price = 0.10
output_price = 0.50

cost = (input_tokens * input_price + output_tokens * output_price) / 1000000

print(f"입력 Token(추정): {input_tokens}")
print(f"출력 Token(추정): {output_tokens}")
print(f"예상 비용: ${cost:.8f}")
```

실행 방법:

```bash
python app.py
```

질문을 바꿔 가며 여러 번 실행해 본다. 이름은 아무거나 입력한다.

**실행 1: `안녕?` 입력**

```text
[1] 프로그램이 질문을 받았습니다: 안녕?
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: 안녕하세요! 무엇을 도와드릴까요?
입력 Token(추정): 3
출력 Token(추정): 18
예상 비용: $0.00000930
```

**실행 2: `토큰 비용이 궁금해요` 입력**

```text
[1] 프로그램이 질문을 받았습니다: 토큰 비용이 궁금해요
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: 비용은 입력 Token과 출력 Token의 양으로 계산돼요.
입력 Token(추정): 11
출력 Token(추정): 33
예상 비용: $0.00001760
```

**실행 3: 아무것도 입력하지 않고 Enter**

```text
[1] 프로그램이 질문을 받았습니다:
[2] (가짜) Claude 서버로 보냅니다...
[3] 받은 답변: 질문이 비어 있어요. 다시 입력해 주세요.
입력 Token(추정): 0
출력 Token(추정): 23
예상 비용: $0.00001150
```

**실행 4: `안녕하세요, 비용이 궁금해요` 입력**

```text
[3] 받은 답변: 안녕하세요! 무엇을 도와드릴까요?
```

"안녕"과 "비용"이 모두 있지만, 위에서부터 검사하므로 `"안녕" in question` 갈래가 먼저 참이 되어 인사 답변이 나온다. `elif`는 **순서가 중요**하다.

| 자주 발생하는 오류          | 원인과 해결                                                       |
| --------------------------- | ----------------------------------------------------------------- |
| `IndentationError`          | `answer = ...` 줄 앞의 스페이스 4칸이 빠졌다.                     |
| `SyntaxError: expected ':'` | `if`, `elif`, `else` 줄 끝의 콜론을 빠뜨렸다.                     |
| `NameError: name 'answer'`  | `if` 블록이 `print`보다 아래에 있다. 위 완성본의 순서를 확인한다. |

---

### 확인 문제

1. `3 != 3`의 결과는 무엇인가요?
2. `age = 15`일 때 `if age >= 18:` 아래 들여쓴 `print("성인입니다")`가 실행되지 않는 이유는 무엇인가요?
3. `length = 50`일 때 실습 4의 코드는 무엇을 출력하나요?
4. `length = 200`일 때 `length >= 5 and length <= 100`의 결과는 무엇인가요?
5. `"hello" in "Hello Claude"`는 왜 `False`인가요?
6. `안녕하세요, 비용이 궁금해요`를 입력하면 `app.py`는 어떤 답변을 고르나요? 그 이유는?

<details>
<summary>정답 보기</summary>

1. `False` (3과 3은 같으므로 "다른가?"는 거짓)
2. 조건 `age >= 18`이 `False`이기 때문이다.
3. `보통 질문` (`>= 100`은 거짓, `>= 20`은 참)
4. `False` (`200 <= 100`이 거짓이라 `and`는 거짓)
5. 대문자 `H`와 소문자 `h`는 다른 글자로 취급되기 때문이다. `lower()`로 맞춰야 한다.
6. 인사 답변(`안녕하세요! 무엇을 도와드릴까요?`). `"안녕" in question`이 `"비용"` 조건보다 위에 있어서 먼저 참이 되기 때문이다.

</details>

### 핵심 정리

- 비교는 `True`/`False`를 만들고, `=`(저장)와 `==`(비교)는 다르다.
- `if` 아래는 **스페이스 4칸 들여쓰기**와 줄 끝 **콜론**이 필수이다.
- `if ~ elif ~ else`는 위에서부터 검사해 **처음 참인 갈래 하나만** 실행한다. 조건 순서가 결과를 바꾼다.
- `and`/`or`/`not`으로 조건을 합치고, `in`으로 글자 안의 단어를 찾는다.
- 영어 대소문자는 다른 글자이므로 비교 전에 `lower()`로 맞춘다.
