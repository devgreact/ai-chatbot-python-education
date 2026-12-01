## 16. 메시지 구조 + Token·비용

> 브랜치: `16` / 학습 시간: 2.5시간

### 목표

- `messages` 리스트가 **대화 한 번의 전체 모습**이라는 것을 이해합니다.
- Claude가 이전 대화를 **기억하지 못하고**, 그래서 매번 지난 대화를 통째로 보내야 한다는 것을 실험으로 확인합니다.
- 응답에서 **글(text) 블록만 골라** 답변을 꺼내는 안전한 방법을 익힙니다.
- `response.usage`의 실제 Token 수로 **진짜 비용**을 계산하고, 글자 수 어림 비용과 비교합니다.
- 호출 한 번의 **최대 비용**(`max_tokens` 기준)을 미리 계산합니다.

### 핵심 개념

| 개념                         | 설명                                                                                                                                                   |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `messages` 구조              | `{"role": "user" 또는 "assistant", "content": "..."}`를 대화 순서대로 담은 리스트입니다. 마지막은 지금 묻는 사용자 질문입니다.                         |
| 기억하지 못함 (stateless)    | 요청 하나하나가 독립적입니다. 서버는 이전 요청을 저장하지 않습니다. 대화가 이어지는 것처럼 보이는 것은 우리가 지난 대화를 매번 함께 보내기 때문입니다. |
| 응답 `content`는 블록 리스트 | 블록 종류가 여러 가지입니다. `"thinking"`(생각 요약)과 `"text"`(답변 글)이 섞일 수 있습니다.                                                           |
| 글 블록만 이어 붙이기        | `for block in response.content:` 안에서 `block.type == "text"`인 것의 `block.text`만 모읍니다. `content[0]`이 답이라고 가정하면 안 됩니다.             |
| `response.usage`             | 이번 호출의 `input_tokens`(입력 Token), `output_tokens`(출력 Token)입니다.                                                                             |
| 입력 Token 누적              | 대화가 길어질수록 지난 대화가 매번 다시 입력으로 청구되어 호출마다 입력 Token이 커집니다.                                                              |
| 생각 Token                   | 생각에 쓰인 Token도 `max_tokens`에 포함되고 출력 Token으로 청구됩니다.                                                                                 |
| 최대 비용                    | 한 번 호출의 최대 비용 = 입력 비용 + `max_tokens` × 출력 단가                                                                                          |
| 함수의 여러 값 반환          | `return a, b, c` → 호출한 쪽에서 `x, y, z = 함수()`로 한 번에 받습니다.                                                                                |
| `except anthropic.APIError`  | API 오류 전체를 묶는 상위 종류입니다.                                                                                                                  |
| `list.pop()`                 | 괄호 안에 번호를 안 쓰면 마지막 항목을 뺍니다.                                                                                                         |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 16
git branch
```

예상 결과:

```text
On branch 15
nothing to commit, working tree clean
Switched to a new branch '16'
  01
  ...
  15
* 16
  main
```

### 실습 2. messages 구조와 user/assistant 번갈아 쓰기

프로젝트 최상위 폴더에 `claude_chat.py`를 만듭니다. 지난 대화(질문과 답변)를 우리가 직접 적어서 보냅니다.

```python
# Claude에게 대화 기록과 함께 질문하기 (터미널 실습)

import tomllib
import anthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

messages = [
    {"role": "user", "content": "내 이름은 지민이야."},
    {"role": "assistant", "content": "안녕하세요, 지민 님! 반가워요."},
    {"role": "user", "content": "내 이름이 뭐라고 했지? 이름만 말해 줘."},
]

response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=100,
    messages=messages,
)

print("보낸 메시지 개수:", len(messages))
print("답변:", response.content[0].text)
print("입력 Token:", response.usage.input_tokens)
print("출력 Token:", response.usage.output_tokens)
```

실행:

```bash
python claude_chat.py
```

예상 결과(답변과 Token 숫자는 실행할 때마다 다릅니다):

```text
보낸 메시지 개수: 3
답변: 지민이라고 하셨어요.
입력 Token: (숫자)
출력 Token: (숫자)
```

Claude가 이름을 안 이유는 `messages` 안에 지난 대화를 함께 보냈기 때문입니다. 2번째 줄의 `assistant` 답변은 우리가 직접 적은 것이어도 됩니다. 이 모양은 브랜치 07부터 쓰던 `messages`와 같아서, 앞으로 `st.session_state["messages"]`를 그대로 보낼 수 있습니다. 다만 이 코드의 `response.content[0].text`는 다음 실습에서 보듯 안전하지 않은 방식입니다. 오류가 나면 실습 3의 방식으로 바꿉니다.

### 실습 3. Claude는 이전 대화를 기억하지 못한다

`claude_chat.py`를 아래 코드로 바꿉니다. 같은 호출 코드를 반복하지 않도록 `ask` 함수를 만들었습니다.

처음에는 `ask`의 마지막 줄을 `return response.content[0].text`로 썼다가 아래 오류가 났습니다.

```text
[2] 기록 없이 두 번째 호출
Traceback (most recent call last):
  ...
  File "...claude_chat.py", line 18, in ask
    return response.content[0].text
AttributeError: 'ThinkingBlock' object has no attribute 'text'
```

**원인:** 응답의 `content`는 여러 블록의 리스트이고, Claude가 답을 쓰기 전에 생각 요약 블록(`ThinkingBlock`)을 첫 번째 칸에 보낼 수 있습니다. 생각 블록에는 `.text`가 없습니다. 15번 브랜치에서는 우연히 첫 칸이 답변이어서 드러나지 않았습니다. 공식 문서도 `content[0]`이 답이라고 가정하지 말고 `text` 블록만 골라 읽으라고 안내합니다. 생각에 쓰인 Token도 `max_tokens`에 포함되므로 `max_tokens`도 `1000`으로 키웁니다.

**수정한 코드:**

```python
# Claude는 이전 대화를 기억하지 못한다 (터미널 실험)

import tomllib
import anthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])


def ask(messages):
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1000,
        messages=messages,
    )

    # content에는 생각 블록 등이 섞일 수 있으므로 글(text) 블록만 이어 붙입니다.
    text = ""
    for block in response.content:
        if block.type == "text":
            text = text + block.text
    return text


question1 = "내 이름은 지민이야. 알겠다고만 대답해 줘."
question2 = "내 이름이 뭐라고 했지? 모르면 모른다고 말해 줘."

print("[1] 첫 번째 호출")
answer1 = ask([{"role": "user", "content": question1}])
print(answer1)

print("\n[2] 기록 없이 두 번째 호출")
print(ask([{"role": "user", "content": question2}]))

print("\n[3] 기록을 함께 보낸 호출")
history = [
    {"role": "user", "content": question1},
    {"role": "assistant", "content": answer1},
    {"role": "user", "content": question2},
]
print(ask(history))
```

예상 결과(답변 문장은 매번 조금씩 다릅니다):

```text
[1] 첫 번째 호출
알겠어요, 지민님.

[2] 기록 없이 두 번째 호출
죄송하지만 이름을 말씀해 주신 적이 없어서 모르겠어요.

[3] 기록을 함께 보낸 호출
지민이라고 하셨어요.
```

2번은 이전 요청을 서버가 기억하지 못해서 이름을 모르고, 3번은 지난 대화를 `messages`에 담아 함께 보냈기 때문에 압니다. **기억하는 것은 Claude가 아니라, 대화를 쌓았다가 매번 통째로 보내는 우리 프로그램입니다.**

`claude_hello.py`(15번 브랜치)에도 같은 허점이 있으므로 `try:` 안쪽의 `print("답변:", response.content[0].text)` 줄을 아래 4줄로 바꿉니다.

```python
    answer = ""
    for block in response.content:
        if block.type == "text":
            answer = answer + block.text
    print("답변:", answer)
```

바꾼 뒤의 **`claude_hello.py` 최종 전체 코드**입니다.

```python
# Claude 호출과 오류 처리 (터미널 실습)

import tomllib
import anthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

try:
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=200,
        messages=[
            {"role": "user", "content": "안녕! 한 문장으로 인사해 줘."},
        ],
    )
    answer = ""
    for block in response.content:
        if block.type == "text":
            answer = answer + block.text
    print("답변:", answer)
except anthropic.AuthenticationError:
    print("키가 올바르지 않아요. secrets.toml의 키를 확인해 주세요.")
except anthropic.NotFoundError:
    print("모델 이름을 찾을 수 없어요. model 값을 확인해 주세요.")
except anthropic.BadRequestError as e:
    print("요청이 잘못되었거나 사용 한도에 도달했어요.")
    print("자세한 내용:", e.message)
except anthropic.APIConnectionError:
    print("서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요.")
except anthropic.APIStatusError as e:
    print(f"API 오류가 발생했어요. 상태 코드: {e.status_code}")
```

(이 파일의 `max_tokens=200`도 생각 Token이 포함되므로, 답이 잘리면 값을 키웁니다.)

출처: [Extended thinking](https://platform.claude.com/docs/en/build-with-claude/extended-thinking)

### 실습 4. 대화 기록을 쌓아 보내며 이어서 대화하기

`claude_chat.py`를 아래 코드로 바꿉니다. 호출이 실패하면 방금 넣은 사용자 메시지를 `pop()`으로 다시 빼서 기록이 어긋나지 않게 합니다.

```python
# Claude와 이어서 대화하기 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])


def ask(messages):
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1000,
        messages=messages,
    )

    # content에는 생각 블록 등이 섞일 수 있으므로 글(text) 블록만 이어 붙입니다.
    text = ""
    for block in response.content:
        if block.type == "text":
            text = text + block.text
    return text


messages = []

print("Claude와 대화합니다. 끝내려면 '종료'를 입력하세요.")

while True:
    question = input("\n나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    add_message(messages, "user", question)

    try:
        answer = ask(messages)
    except anthropic.APIError as e:
        messages.pop()
        print("오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    add_message(messages, "assistant", answer)
    print("Claude:", answer)

print(f"\n대화를 마칩니다. 쌓인 메시지 개수: {len(messages)}")
```

실행 예(답변 문장은 매번 다릅니다):

```text
Claude와 대화합니다. 끝내려면 '종료'를 입력하세요.

나: 안녕, 내 이름은 지민이야.
Claude: 안녕하세요, 지민 님! 만나서 반가워요.

나: 내 이름이 뭐라고 했지?
Claude: 지민이라고 하셨어요.

나:
질문이 비어 있어요. 다시 입력해 주세요.

나: 종료

대화를 마칩니다. 쌓인 메시지 개수: 4
```

질문 하나당 메시지가 2개씩(사용자 1, assistant 1) 쌓이므로 두 번 질문한 뒤 개수는 `4`입니다. 호출이 실패하면 `messages`의 마지막이 "답변 없는 사용자 메시지"로 남아 다음 요청의 대화 모양이 어긋나므로 `messages.pop()`으로 되돌립니다. `except anthropic.APIError`는 키·연결·한도 등 모든 API 오류를 묶는 상위 종류입니다.

### 실습 5. usage로 실제 비용 계산 (claude_chat.py 최종 코드)

`ask`가 답변 글과 입력·출력 Token 수 세 값을 돌려주고, 호출마다 비용을 계산합니다. 아래가 **`claude_chat.py` 최종 전체 코드**입니다.

```python
# Claude와 이어서 대화하기 + 실제 Token 비용 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])


def ask(messages):
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1000,
        messages=messages,
    )

    # content에는 생각 블록 등이 섞일 수 있으므로 글(text) 블록만 이어 붙입니다.
    text = ""
    for block in response.content:
        if block.type == "text":
            text = text + block.text

    return text, response.usage.input_tokens, response.usage.output_tokens


messages = []
total_input = 0
total_output = 0
total_cost = 0

print("Claude와 대화합니다. 끝내려면 '종료'를 입력하세요.")

while True:
    question = input("\n나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    add_message(messages, "user", question)

    try:
        answer, in_tokens, out_tokens = ask(messages)
    except anthropic.APIError as e:
        messages.pop()
        print("오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    add_message(messages, "assistant", answer)

    cost = calculate_cost(in_tokens, out_tokens)
    total_input = total_input + in_tokens
    total_output = total_output + out_tokens
    total_cost = total_cost + cost

    print("Claude:", answer)
    print(f"이번 호출: 입력 {in_tokens} Token, 출력 {out_tokens} Token, 비용 ${cost:.8f}")
    print(f"누적 비용: ${total_cost:.8f}")

print("\n----- 대화 종료 -----")
print(f"쌓인 메시지 개수: {len(messages)}")
print(f"총 입력 Token: {total_input}")
print(f"총 출력 Token: {total_output}")
print(f"총 비용: ${total_cost:.8f}")
```

실행 결과(두 번 질문하고 종료했을 때의 일부):

```text
나: 안녕, 내 이름은 지민이야.
Claude: (답변)
이번 호출: 입력 23 Token, 출력 82 Token, 비용 $0.00004330
누적 비용: $0.00004330

나: 내 이름이 뭐라고 했지?
Claude: 방금 지민이라고 알려주셨어요. 지민님으로 기억하고 있을게요!
이번 호출: 입력 122 Token, 출력 36 Token, 비용 $0.00003020
누적 비용: $0.00007350

나: 종료

----- 대화 종료 -----
쌓인 메시지 개수: 4
총 입력 Token: 145
총 출력 Token: 118
총 비용: $0.00007350
```

- 비용 계산: `(23 × 0.10 + 82 × 0.50) ÷ 1,000,000 = $0.0000433`
- 두 번째 호출의 입력 Token이 `23`에서 `122`로 늘어난 것은 첫 질문과 첫 답변이 `messages`에 함께 담겨 다시 전송되었기 때문입니다.
- `return text, 입력, 출력`처럼 여러 값을 돌려주면 `answer, in_tokens, out_tokens = ask(messages)`로 왼쪽부터 순서대로 받습니다. 순서가 `return`과 같아야 합니다.
- 생각에 쓰인 Token도 출력 Token으로 청구되므로 `output_tokens`는 화면에 보이는 답변보다 클 수 있습니다. 서버가 알려 주는 숫자를 그대로 쓰면 청구 기준과 맞습니다.

### 실습 6. 대화가 길어질수록 입력 Token이 늘어나는 것 확인

`claude_tokens.py`를 새로 만듭니다. 미리 적어 둔 질문 5개를 자동으로 보내며 호출마다 Token을 출력합니다.

```python
# 대화가 길어질수록 입력 Token이 늘어나는 것 확인 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])


def ask(messages):
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1000,
        messages=messages,
    )

    text = ""
    for block in response.content:
        if block.type == "text":
            text = text + block.text

    return text, response.usage.input_tokens, response.usage.output_tokens


questions = [
    "안녕, 내 이름은 지민이야. 한 문장으로 답해 줘.",
    "내가 좋아하는 색은 파란색이야. 한 문장으로 답해 줘.",
    "내 취미는 등산이야. 한 문장으로 답해 줘.",
    "지금까지 내가 말한 것을 한 문장으로 요약해 줘.",
    "내 이름이 뭐였지? 이름만 답해 줘.",
]

messages = []
turn = 0
total_input = 0
total_output = 0

for question in questions:
    turn = turn + 1

    add_message(messages, "user", question)
    sent_count = len(messages)

    answer, in_tokens, out_tokens = ask(messages)
    add_message(messages, "assistant", answer)

    total_input = total_input + in_tokens
    total_output = total_output + out_tokens

    print(f"{turn}번째 질문: 보낸 메시지 {sent_count}개, 입력 {in_tokens} Token, 출력 {out_tokens} Token, 누적 입력 {total_input} Token")

print("\n마지막 답변:", answer)
print(f"총 입력 Token: {total_input}")
print(f"총 출력 Token: {total_output}")
print(f"총 비용: ${calculate_cost(total_input, total_output):.8f}")
```

실행 결과(Token 숫자는 실행할 때마다 다릅니다):

```text
1번째 질문: 보낸 메시지 1개, 입력 38 Token, 출력 24 Token, 누적 입력 38 Token
2번째 질문: 보낸 메시지 3개, 입력 96 Token, 출력 55 Token, 누적 입력 134 Token
3번째 질문: 보낸 메시지 5개, 입력 178 Token, 출력 62 Token, 누적 입력 312 Token
4번째 질문: 보낸 메시지 7개, 입력 270 Token, 출력 56 Token, 누적 입력 582 Token
5번째 질문: 보낸 메시지 9개, 입력 351 Token, 출력 4 Token, 누적 입력 933 Token

마지막 답변: 지민
총 입력 Token: 933
총 출력 Token: 201
총 비용: $0.00019380
```

- 보낸 메시지가 `1, 3, 5, 7, 9개`로 늘어나고, 입력 Token도 `38 → 96 → 178 → 270 → 351`로 커집니다.
- 5번째 입력(351)은 1번째 입력(38)의 약 9배입니다. 지난 대화가 매번 다시 입력으로 청구되기 때문입니다.
- 총 입력 `933`은 각 호출의 입력을 모두 더한 값이라, 마지막 한 호출의 입력 `351`보다 훨씬 큽니다. 같은 첫 질문이 5번 모두 청구된 것입니다.
- `sent_count = len(messages)`는 질문을 넣은 직후, 답을 넣기 전의 개수라서 이번 호출로 실제 보낸 메시지 개수입니다.
- 대화가 길어질수록 호출 한 번이 점점 비싸집니다. 이를 줄이는 기록 제한은 브랜치 26에서 배웁니다.

### 실습 7. 어림 비용(글자 수)과 실제 비용(Token) 비교

`claude_tokens.py`를 아래 코드로 바꿉니다. 아래가 **`claude_tokens.py` 최종 전체 코드**입니다.

```python
# 어림 비용(글자 수)과 실제 비용(Token) 비교 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])


def ask(messages):
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1000,
        messages=messages,
    )

    text = ""
    for block in response.content:
        if block.type == "text":
            text = text + block.text

    return text, response.usage.input_tokens, response.usage.output_tokens


questions = [
    "안녕, 내 이름은 지민이야. 한 문장으로 답해 줘.",
    "내가 좋아하는 색은 파란색이야. 한 문장으로 답해 줘.",
    "내 취미는 등산이야. 한 문장으로 답해 줘.",
    "지금까지 내가 말한 것을 한 문장으로 요약해 줘.",
    "내 이름이 뭐였지? 이름만 답해 줘.",
]

messages = []
turn = 0
total_estimate = 0
total_actual = 0

for question in questions:
    turn = turn + 1

    add_message(messages, "user", question)
    answer, in_tokens, out_tokens = ask(messages)
    add_message(messages, "assistant", answer)

    estimate = calculate_cost(len(question), len(answer))
    actual = calculate_cost(in_tokens, out_tokens)

    total_estimate = total_estimate + estimate
    total_actual = total_actual + actual

    print(f"{turn}번째: 어림 ${estimate:.8f} / 실제 ${actual:.8f}")

print(f"\n어림 합계: ${total_estimate:.8f}")
print(f"실제 합계: ${total_actual:.8f}")
print(f"실제는 어림의 {total_actual / total_estimate:.1f}배")
```

실행 결과:

```text
1번째: 어림 $0.00001330 / 실제 $0.00001580
2번째: 어림 $0.00002750 / 실제 $0.00003710
3번째: 어림 $0.00003240 / 실제 $0.00005130
4번째: 어림 $0.00001820 / 실제 $0.00004450
5번째: 어림 $0.00000300 / 실제 $0.00003540

어림 합계: $0.00009440
실제 합계: $0.00018410
실제는 어림의 2.0배
```

실제 비용이 더 큰 이유는 어림(`len(question)`, `len(answer)`)이 ① 지난 대화를 입력에 포함하지 않고, ② 글자 수를 Token 수처럼 쓰며, ③ 생각에 쓴 Token을 빠뜨리기 때문입니다. 5번째 턴은 답이 `지민` 한 단어라 어림 `$0.00000300`이지만 실제는 `$0.00003540`으로 약 12배입니다. 답이 짧아도 지난 대화 전체를 다시 보내는 입력 비용은 그대로 들기 때문입니다. 챗봇의 비용 표시에는 글자 수 어림이 아니라 응답의 `usage`를 써야 청구 기준과 맞습니다. `{값:.1f}`는 소수점 한 자리 표시입니다.

### 실습 8. 한 번에 최대 얼마까지 드는지 계산 (`max_tokens`)

한 번 호출의 최대 비용 = 입력 비용 + `max_tokens` × 출력 단가입니다. 출력(생각 Token 포함)이 `max_tokens`를 넘을 수 없기 때문입니다. 실습 6의 5번째 호출(입력 351 Token, 실제 출력 4 Token)로 계산합니다.

```python
from chatbot import calculate_cost
calculate_cost(351, 4)
calculate_cost(351, 1000)
calculate_cost(351, 200)
calculate_cost(351, 2000)
calculate_cost(351, 1000) / calculate_cost(351, 4)
1 / calculate_cost(351, 1000)
```

```text
3.71e-05
0.0005351
0.0001351
0.0010351
14.423180592991915
1868.8095683049896
```

| 계산                        | 값            | 뜻                                          |
| --------------------------- | ------------- | ------------------------------------------- |
| `calculate_cost(351, 4)`    | `$0.00003710` | 실제로 든 비용                              |
| `calculate_cost(351, 1000)` | `$0.00053510` | `max_tokens=1000`일 때의 **최대** 비용      |
| `calculate_cost(351, 200)`  | `$0.00013510` | `max_tokens=200`으로 줄였을 때의 최대 비용  |
| `calculate_cost(351, 2000)` | `$0.00103510` | `max_tokens=2000`으로 늘렸을 때의 최대 비용 |

- 최대 비용은 실제 비용의 약 14.4배입니다. 실제는 보통 최대보다 훨씬 작지만, 최대를 알면 "아무리 많이 나와도 이 이상은 안 든다"는 상한을 알 수 있습니다.
- `max_tokens`를 줄이면 최대 비용이 줄지만, 답이 길면 문장 중간에서 **잘립니다.** (`stop_reason`이 `"max_tokens"`)
- `1 / calculate_cost(351, 1000)`은 최악의 경우로 계속 호출해도 $1로 약 1868번 호출할 수 있다는 뜻입니다.
- 비용을 통제하는 장치는 ① Console의 월 사용 한도(브랜치 15), ② 호출마다 `max_tokens`, ③ 보내는 대화 기록의 길이(브랜치 26)입니다.

### 자주 발생하는 오류

| 증상                                                             | 원인과 해결                                                                                                                                   |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `AttributeError: 'ThinkingBlock' object has no attribute 'text'` | `response.content[0].text`로 읽었는데 첫 블록이 생각 블록입니다. `for block in response.content:`으로 `block.type == "text"`인 것만 모읍니다. |
| 답이 빈 문자열이거나 중간에 잘림                                 | `max_tokens`가 작아 생각에 다 쓰였습니다. 값을 키우고 `stop_reason`을 확인합니다.                                                             |
| `[2]`에서도 이름을 알고 있음                                     | 2번 호출에 이전 대화를 넣었습니다. 질문 한 줄만 보내야 합니다.                                                                                |
| 두 번째 질문에서 이름을 모름                                     | `add_message(messages, "assistant", answer)` 줄이 빠졌습니다.                                                                                 |
| `ValueError: not enough values to unpack`                        | `return`에 쓴 값의 개수와 받는 변수 개수가 다릅니다. 둘 다 3개여야 합니다.                                                                    |
| 입력 Token이 매번 비슷함                                         | `messages = []`를 반복 안에서 매번 새로 만들고 있습니다. 반복 위에 한 번만 둡니다.                                                            |
| 실제 비용이 어림보다 작아 보임                                   | 첫 턴에서는 간혹 그렇습니다. 합계와 뒤쪽 턴을 봅니다.                                                                                         |
| `ModuleNotFoundError: No module named 'chatbot'`                 | 프로젝트 최상위 폴더가 아닌 곳에서 실행했습니다.                                                                                              |
| `anthropic.BadRequestError`                                      | `messages`의 괄호, 쉼표, `role`·`content` 철자를 확인합니다.                                                                                  |
| 인증·모델·한도 오류                                              | 브랜치 15 오류표를 확인합니다.                                                                                                                |

### 확인 문제

**문제 1.** Claude에게 "내 이름이 뭐였지?"를 한 줄만 보내면 모르고, 지난 대화와 함께 보내면 아는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

Claude API는 요청 하나하나가 독립적이라 서버가 이전 요청을 기억하지 못하기 때문입니다. 지난 대화를 `messages`에 담아 함께 보내야 Claude가 앞부분을 읽고 답할 수 있습니다.

</details>

**문제 2.** `response.content[0].text` 대신 글 블록만 골라 읽어야 하는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

`content`는 여러 종류의 블록 리스트이고, 첫 블록이 생각 요약 블록(`ThinkingBlock`)일 수 있습니다. 생각 블록에는 `.text`가 없어 `AttributeError`가 납니다. `block.type == "text"`인 블록의 `.text`만 이어 붙이면 안전합니다.

</details>

**문제 3.** 대화가 길어질수록 호출마다 입력 Token이 커지는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

매 호출마다 지난 질문과 답변을 모두 다시 보내기 때문에, 지난 대화가 입력 Token으로 반복해서 청구되기 때문입니다.

</details>

**문제 4.** 글자 수 어림 비용(`len(question)`, `len(answer)`)이 실제 비용보다 작게 나오는 이유 두 가지를 말해 보세요.

<details>
<summary>정답 보기</summary>

① 지난 대화가 입력에 포함되는 것을 계산하지 않습니다. ② 글자 수가 Token 수와 다르고, 생각에 쓰인 Token도 출력으로 청구되지만 화면의 답변 글자 수에는 안 보입니다.

</details>

**문제 5.** 입력 200 Token, `max_tokens=500`일 때 Haiku 5.5(입력 $0.10, 출력 $0.50, 100만 Token당)로 한 번 호출했을 때의 최대 비용은 얼마입니까?

<details>
<summary>정답 보기</summary>

`(200 × 0.10 + 500 × 0.50) ÷ 1,000,000 = (20 + 250) ÷ 1,000,000 = 0.00027` 달러입니다. `$0.00027000`으로 표시합니다.

</details>

**문제 6.** 호출이 실패했을 때 방금 `messages`에 넣은 사용자 메시지를 `pop()`으로 빼는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

실패한 채로 두면 `messages`의 마지막이 답변 없는 사용자 메시지로 남고, 다음 질문을 넣으면 사용자 메시지가 연달아 두 개가 되어 대화 모양이 어긋나기 때문입니다.

</details>

### 핵심 정리

- `messages`는 대화 한 번의 전체 모습입니다. Claude는 기억하지 못하므로 **지난 대화를 매번 통째로 보내야** 합니다.
- 응답의 `content`에서 답은 `block.type == "text"`인 블록의 `.text`를 이어 붙여 꺼냅니다. `content[0]`이 답이라고 가정하지 않습니다.
- 진짜 Token 수는 `response.usage`(`input_tokens`, `output_tokens`)에 있습니다. 비용은 `calculate_cost(입력 Token, 출력 Token)`로 계산합니다. 글자 수 어림은 실제보다 작게 나옵니다.
- 대화가 길어질수록 지난 대화가 매번 다시 입력으로 청구되어 호출마다 비용이 커집니다.
- 생각에 쓰인 Token도 `max_tokens`에 포함되고 출력 Token으로 청구됩니다.
- 한 번 호출의 최대 비용은 입력 비용 + `max_tokens` × 출력 단가입니다. 비용 통제는 ① 월 사용 한도 ② `max_tokens` ③ 대화 기록 길이 제한 세 가지입니다.
- 호출이 실패하면 `messages.pop()`으로 방금 넣은 사용자 메시지를 되돌립니다.
- 터미널 실습용 `ask` 함수는 임시이고, 브랜치 17에서 챗봇의 두뇌(`chatbot.py`)로 옮겨 웹 화면에 연결합니다.
