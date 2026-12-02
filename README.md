## 20. Generator/yield

> 브랜치: `20` / 학습 시간: 2시간

### 목표

- `return`(결과를 한 번에)과 `yield`(결과를 조금씩)의 차이를 이해합니다.
- 글자를 하나씩 흘려보내는 Generator를 직접 만들어 스트리밍의 모양을 재현합니다.
- Claude의 답을 **쓰는 대로 조각조각** 받는 Generator 함수 `ask_claude_stream`을 만듭니다.
- 스트리밍으로 받아도 입력·출력 Token과 비용을 구하는 방법을 익힙니다.
- 스트리밍 도중 오류가 나도 프로그램이 죽지 않도록 `try`/`except`를 올바른 위치에 씁니다.

### 핵심 개념

| 개념                          | 설명                                                                                                                                |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| `return`                      | 함수가 모든 일을 끝낸 뒤 결과를 **한 번에** 돌려주고 끝납니다.                                                                      |
| `yield`                       | 결과를 **하나 내보내고 그 자리에서 멈춥니다.** 받는 쪽이 다음 것을 요청하면 이어서 실행합니다.                                      |
| Generator 함수                | 함수 안에 `yield`가 하나라도 있는 함수입니다. `for`로 돌리면 `yield`가 내보내는 값을 하나씩 받습니다.                               |
| 늦은 실행                     | Generator 함수는 부르는 순간에는 아무 일도 하지 않고, `for`로 하나씩 꺼낼 때 실행됩니다.                                            |
| 스트리밍                      | 답이 다 끝날 때까지 기다리지 않고 **쓰는 대로 조각조각** 받아 화면에 바로 보여 주는 방식입니다.                                     |
| `time.sleep(초)`              | 프로그램을 잠시 멈춥니다. 글자가 천천히 나타나는 효과에 씁니다.                                                                     |
| `print(글, end="")`           | 줄바꿈 없이 이어서 출력합니다.                                                                                                      |
| `print(글, flush=True)`       | 출력을 모아 두지 않고 바로 화면에 내보냅니다.                                                                                       |
| `client.messages.stream(...)` | `create`와 같은 인자를 받지만 답을 조각조각 받는 스트리밍 호출입니다.                                                               |
| `stream.text_stream`          | Claude가 쓰는 글을 조각(글 덩어리) 단위로 내보냅니다. 한 조각은 한 글자일 수도, 몇 글자일 수도 있습니다.                            |
| `with 무언가 as 이름:`        | 블록 안에서 쓰고 블록이 끝나면 알아서 정리(연결 닫기)합니다.                                                                        |
| `stream.get_final_message()`  | 스트리밍이 다 끝난 뒤 완성된 전체 응답을 돌려줍니다. `.usage`에 Token 수가 있습니다.                                                |
| `None`                        | "아무 값도 없음"을 뜻하는 값입니다. `usage=None`은 인자를 안 넘겨도 되게 하는 기본값으로 씁니다.                                    |
| `is not None`                 | 값이 `None`이 아닌지 검사합니다.                                                                                                    |
| 딕셔너리로 값 돌려받기        | 받는 쪽이 빈 딕셔너리를 만들어 함수에 넘기면, 함수가 그 안을 채워 줍니다. `yield`로는 내보낼 수 없는 끝난 뒤의 값을 받을 때 씁니다. |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 20
git branch
```

예상 결과:

```text
On branch 19
nothing to commit, working tree clean
Switched to a new branch '20'
  01
  ...
  19
* 20
  main
```

### 실습 2. return과 yield의 차이

프로젝트 최상위 폴더에 `gen_basic.py`를 만듭니다. 값을 **언제 만드는지**가 보이도록 `print("준비: ...")`를 넣었습니다.

```python
# return과 yield의 차이 (터미널 실습)

def count_with_return():
    print("준비: 1, 2, 3을 모두 만들었습니다")
    return [1, 2, 3]


def count_with_yield():
    print("준비: 1을 만들었습니다")
    yield 1
    print("준비: 2를 만들었습니다")
    yield 2
    print("준비: 3을 만들었습니다")
    yield 3


print("--- return ---")
for number in count_with_return():
    print("받음:", number)

print("\n--- yield ---")
for number in count_with_yield():
    print("받음:", number)
```

```bash
python gen_basic.py
```

실행 결과:

```text
--- return ---
준비: 1, 2, 3을 모두 만들었습니다
받음: 1
받음: 2
받음: 3

--- yield ---
준비: 1을 만들었습니다
받음: 1
준비: 2를 만들었습니다
받음: 2
준비: 3을 만들었습니다
받음: 3
```

- `return` 쪽은 `준비` 줄이 맨 처음에 한 번만 나오고 `받음`이 연달아 나옵니다. 다 만든 뒤 한꺼번에 받았기 때문입니다.
- `yield` 쪽은 `준비`와 `받음`이 **번갈아** 나옵니다. 하나 만들어 바로 넘기고, 다음 것은 요청받았을 때 만들었습니다.
- 이것이 스트리밍의 원리입니다. Claude가 답을 다 쓸 때까지 기다리지 않고 쓰는 대로 조각조각 받아 화면에 바로 보여 줄 수 있습니다.

### 실습 3. 글자를 하나씩 흘려보내는 Generator

`gen_typing.py`를 만듭니다. 이미 완성된 글을 Generator가 한 글자씩 내보내게 해서 스트리밍의 모양만 먼저 재현합니다.

```python
# 글자를 하나씩 흘려보내는 Generator (터미널 실습)

import time


def type_out(text):
    for character in text:
        time.sleep(0.05)
        yield character


answer = "안녕하세요! 저는 글자가 하나씩 흘러나오는 챗봇이에요."

print("한 번에 출력:")
print(answer)

print("\n하나씩 출력:")
for piece in type_out(answer):
    print(piece, end="", flush=True)
print()
```

```bash
python gen_typing.py
```

실행 결과(최종 화면):

```text
한 번에 출력:
안녕하세요! 저는 글자가 하나씩 흘러나오는 챗봇이에요.

하나씩 출력:
안녕하세요! 저는 글자가 하나씩 흘러나오는 챗봇이에요.
```

첫 번째 문장은 한꺼번에 나타나고, 두 번째 문장은 글자가 하나씩 천천히 나타납니다. 최종 글은 같지만 보이는 방식이 다릅니다. 마지막 `print()`는 줄바꿈 한 번입니다.

### 실습 4. Claude의 답을 조각조각 받기

`chatbot.py`의 맨 끝에 아래 함수를 추가합니다. 기존 코드는 건드리지 않습니다. (이 함수는 실습 5에서 `usage` 인자가 추가된 최종 모양으로 바뀝니다.)

```python
def ask_claude_stream(client, messages, system_prompt=""):
    if system_prompt == "":
        stream_manager = client.messages.stream(
            model="claude-haiku-5-5",
            max_tokens=1000,
            messages=messages,
        )
    else:
        stream_manager = client.messages.stream(
            model="claude-haiku-5-5",
            max_tokens=1000,
            system=system_prompt,
            messages=messages,
        )

    with stream_manager as stream:
        for text in stream.text_stream:
            yield text
```

프로젝트 최상위 폴더에 `claude_stream.py`를 만듭니다.

```python
# Claude의 답을 조각조각 받아 출력하기 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude_stream

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

messages = []
add_message(messages, "user", "파이썬을 배우면 좋은 점을 세 가지만 알려 줘.")

print("Claude: ", end="")

full_text = ""
for piece in ask_claude_stream(client, messages):
    print(piece, end="", flush=True)
    full_text = full_text + piece

print()
print("\n전체 글자 수:", len(full_text))
```

```bash
python claude_stream.py
```

예상 결과(답은 실행마다 다릅니다):

```text
Claude: (답이 글자 덩어리째 흘러나오며 이어서 출력됨)

전체 글자 수: NNN
```

- 함수가 Claude에게서 받은 조각을 `yield`로 그대로 다시 내보내고, `for`로 돌리는 쪽이 하나씩 받습니다.
- `full_text = full_text + piece`로 조각을 모아 두면 화면에 흘려보내면서 동시에 **전체 답**도 보관할 수 있습니다. 대화 기록에 저장하려면 전체 답이 필요합니다.
- 글이 시작되기까지 1~2초 걸릴 수 있습니다.

### 실습 5. 스트리밍에서 Token과 비용 구하기

`yield`는 글 조각만 내보내므로, 답이 끝난 뒤에야 알 수 있는 Token 수는 받는 쪽에 돌려줄 길이 없습니다. 받는 쪽이 **빈 딕셔너리**를 만들어 넘기고, 함수가 스트리밍이 끝난 뒤 그 안을 채워 넣게 합니다.

`chatbot.py`의 `ask_claude_stream`을 아래 최종 모양으로 바꿉니다.

```python
def ask_claude_stream(client, messages, system_prompt="", usage=None):
    if system_prompt == "":
        stream_manager = client.messages.stream(
            model="claude-haiku-5-5",
            max_tokens=1000,
            messages=messages,
        )
    else:
        stream_manager = client.messages.stream(
            model="claude-haiku-5-5",
            max_tokens=1000,
            system=system_prompt,
            messages=messages,
        )

    with stream_manager as stream:
        for text in stream.text_stream:
            yield text

        # 스트리밍이 끝난 뒤에 완성된 응답에서 Token 수를 꺼내 usage에 채워 넣습니다.
        if usage is not None:
            final_message = stream.get_final_message()
            usage["input_tokens"] = final_message.usage.input_tokens
            usage["output_tokens"] = final_message.usage.output_tokens
```

`claude_stream.py`를 아래 최종 코드로 바꿉니다.

```python
# Claude의 답을 조각조각 받아 출력하고 Token·비용 확인 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude_stream, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

messages = []
add_message(messages, "user", "파이썬을 배우면 좋은 점을 세 가지만 알려 줘.")

usage = {}

print("Claude: ", end="")

full_text = ""
for piece in ask_claude_stream(client, messages, usage=usage):
    print(piece, end="", flush=True)
    full_text = full_text + piece

print()

in_tokens = usage["input_tokens"]
out_tokens = usage["output_tokens"]
cost = calculate_cost(in_tokens, out_tokens)

print(f"\n전체 글자 수: {len(full_text)}")
print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token, 비용 ${cost:.8f}")
```

```bash
python claude_stream.py
```

예상 결과(숫자는 실행마다 다릅니다):

```text
Claude: (답이 흘러나오며 출력됨)

전체 글자 수: NNN
입력 NN Token, 출력 NNN Token, 비용 $0.0000NNNN
```

- 딕셔너리는 함수 안에서 바꾸면 바깥에서도 바뀐 것이 보입니다.
- `usage=None` 기본값 덕분에 `usage`를 안 넘긴 호출(실습 4의 방식)도 그대로 동작합니다.
- `usage=usage`처럼 이름을 붙여 넘기는 것은 키워드 인자입니다. 가운데 `system_prompt` 자리는 건너뜁니다.
- 스트리밍으로 받아도 `create`로 받을 때와 똑같이 Token과 비용을 구할 수 있습니다.

### 실습 6. 스트리밍 챗봇과 오류 처리 (claude_stream_chat.py 최종 코드)

Generator 함수는 **`for`로 꺼낼 때 실행**되므로 인증 오류, 모델 이름 오류도 함수를 부르는 줄이 아니라 `for` 안에서 터집니다. 따라서 `try`/`except`는 `for` 반복 전체를 감싸야 합니다. 스트리밍 도중 오류가 나면 일부 글이 이미 화면에 나온 뒤일 수 있지만, 이때도 `messages.pop()`으로 방금 질문을 취소해 대화 모양이 어긋나지 않게 합니다. 답이 하나도 안 온 경우(`full_text == ""`)도 막습니다. 빈 답을 대화 기록에 넣으면 다음 호출이 실패할 수 있기 때문입니다.

아래가 **`claude_stream_chat.py` 최종 전체 코드**입니다.

```python
# Claude와 스트리밍으로 대화하기 + 오류 처리 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude_stream, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

messages = []
total_cost = 0

print("스트리밍 챗봇입니다. 끝내려면 '종료'를 입력하세요.")

while True:
    question = input("\n나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    add_message(messages, "user", question)

    usage = {}
    full_text = ""

    print("Claude: ", end="")

    try:
        for piece in ask_claude_stream(client, messages, usage=usage):
            print(piece, end="", flush=True)
            full_text = full_text + piece
    except anthropic.APIError as e:
        messages.pop()
        print("\n오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    print()

    if full_text == "":
        messages.pop()
        print("답이 비어 있어요. 방금 질문은 취소됩니다.")
        continue

    add_message(messages, "assistant", full_text)

    cost = calculate_cost(usage["input_tokens"], usage["output_tokens"])
    total_cost = total_cost + cost

    print(f"이번 호출: 입력 {usage['input_tokens']} Token, 출력 {usage['output_tokens']} Token, 비용 ${cost:.8f}")
    print(f"누적 비용: ${total_cost:.8f}")

print(f"\n대화를 마칩니다. 쌓인 메시지 개수: {len(messages)}")
```

```bash
python claude_stream_chat.py
```

`안녕, 내 이름은 지민이야.` → `내 이름이 뭐라고 했지?` → `종료` 순서로 입력합니다.

예상 결과(답은 실행마다 다릅니다):

```text
스트리밍 챗봇입니다. 끝내려면 '종료'를 입력하세요.

나: 안녕, 내 이름은 지민이야.
Claude: (흘러나오는 답)
이번 호출: 입력 NN Token, 출력 NN Token, 비용 $0.0000NNNN
누적 비용: $0.0000NNNN

나: 내 이름이 뭐라고 했지?
Claude: (지민이라는 답)
이번 호출: 입력 NNN Token, 출력 NN Token, 비용 $0.0000NNNN
누적 비용: $0.0000NNNN

나: 종료

대화를 마칩니다. 쌓인 메시지 개수: 4
```

**일부러 오류 내 보기:** `chatbot.py`의 `ask_claude_stream` 안에서 `model="claude-haiku-5-5"` 두 군데(`if`/`else`)를 `model="claude-haiku-5-5-x"`로 잠깐 바꾸고 다시 실행해 `안녕`을 입력합니다.

예상 결과: 프로그램이 죽지 않고 아래처럼 나옵니다.

```text
나: 안녕
Claude:
오류가 발생했어요. 방금 질문은 취소됩니다.
자세한 내용: (모델을 찾을 수 없다는 내용의 오류)

나:
```

확인한 뒤 **반드시 두 군데 모두 `model="claude-haiku-5-5"`로 되돌립니다.**

```bash
grep -n "model=" chatbot.py
```

`-x`가 보이는 줄이 없어야 합니다.

### 자주 발생하는 오류

| 증상                                                                              | 원인과 해결                                                                                                      |
| --------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `ImportError: cannot import name 'ask_claude_stream'`                             | `chatbot.py`에 함수를 추가하지 않았거나 저장하지 않았습니다.                                                     |
| 글이 흘러나오지 않고 한꺼번에 나타남                                              | `print(..., flush=True)`가 빠졌거나, `create`로 받고 있지 않은지 확인합니다.                                     |
| 글이 한 줄씩 나뉘어 출력됨                                                        | `print(piece, end="", flush=True)`에서 `end=""`가 빠졌습니다.                                                    |
| `KeyError: 'input_tokens'`                                                        | `for`를 끝까지 돌리지 못했거나(오류로 중단), `usage=usage`를 넘기지 않았습니다.                                  |
| `TypeError: ask_claude_stream() got multiple values for argument 'system_prompt'` | `usage`를 이름 없이 세 번째 자리에 넘겼습니다. `usage=usage`로 이름을 붙입니다.                                  |
| 오류가 났는데 `try`/`except`에 안 걸리고 프로그램이 죽음                          | `try`가 `ask_claude_stream(...)`을 부르는 줄만 감쌌습니다. `for` 반복 전체를 감쌉니다.                           |
| 오류 뒤 다음 질문도 계속 실패                                                     | `messages.pop()`이 빠져 답 없는 질문이 남았습니다.                                                               |
| 처음 글이 나오기까지 한참 걸림                                                    | Claude가 생각하는 시간이 있을 수 있습니다. 글 조각(`text`)만 내보내므로 생각 중에는 화면에 아무것도 안 나옵니다. |
| 인증·모델·한도 오류                                                               | 브랜치 15 오류표를 확인합니다.                                                                                   |

### 확인 문제

**문제 1.** `return`과 `yield`의 가장 큰 차이는 무엇입니까?

<details>
<summary>정답 보기</summary>

`return`은 모든 일을 끝낸 뒤 결과를 한 번에 돌려주고 함수가 끝나는 반면, `yield`는 결과를 하나 내보내고 그 자리에서 멈췄다가 받는 쪽이 다음 것을 요청하면 이어서 실행해 결과를 조금씩 내보냅니다.

</details>

**문제 2.** 함수 안에 `yield`가 하나라도 있으면 그 함수는 무엇이 됩니까?

<details>
<summary>정답 보기</summary>

Generator 함수가 됩니다. 부르는 순간에는 아무 일도 하지 않고, `for`로 하나씩 꺼낼 때 실행됩니다.

</details>

**문제 3.** 스트리밍으로 답을 받으면 사용자에게 어떤 점이 좋습니까?

<details>
<summary>정답 보기</summary>

답이 다 끝날 때까지 빈 화면으로 기다리지 않고, 쓰는 대로 글이 나타나므로 기다리는 시간이 덜 길게 느껴집니다.

</details>

**문제 4.** `print(piece, end="", flush=True)`에서 `end=""`와 `flush=True`는 각각 무슨 역할을 합니까?

<details>
<summary>정답 보기</summary>

`end=""`는 줄바꿈 없이 이어서 출력하게 하고, `flush=True`는 출력을 모아 두지 않고 바로 화면에 내보내게 합니다.

</details>

**문제 5.** 스트리밍에서 `try`/`except`가 `ask_claude_stream(...)`을 부르는 줄이 아니라 `for` 반복 전체를 감싸야 하는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

Generator 함수는 부르는 순간에는 실행되지 않고 `for`로 꺼낼 때 실행되므로, 인증 오류나 모델 이름 오류 같은 문제가 `for` 안에서 발생하기 때문입니다.

</details>

**문제 6.** 스트리밍으로 받을 때 입력·출력 Token 수는 어떻게 얻었습니까?

<details>
<summary>정답 보기</summary>

받는 쪽이 빈 딕셔너리(`usage = {}`)를 만들어 `usage=usage`로 함수에 넘기고, 함수가 스트리밍이 끝난 뒤 `stream.get_final_message().usage`에서 꺼낸 Token 수를 그 딕셔너리에 채워 넣습니다. 답이 끝난 뒤에야 알 수 있는 값은 `yield`로 돌려줄 수 없기 때문입니다.

</details>

### 핵심 정리

- `return`은 결과를 한 번에, `yield`는 결과를 조금씩 내보냅니다. `yield`가 있는 함수는 Generator 함수이고, `for`로 꺼낼 때 실행됩니다.
- 스트리밍은 Claude가 쓰는 대로 조각조각 받아 화면에 바로 보여 주는 방식입니다. `client.messages.stream(...)`과 `stream.text_stream`을 `with` 안에서 씁니다.
- 조각은 `print(piece, end="", flush=True)`로 이어서 출력하고, `full_text = full_text + piece`로 모아 두었다가 대화 기록에 저장합니다.
- 끝난 뒤에야 알 수 있는 Token 수는 딕셔너리를 넘겨 함수가 채워 넣게 합니다. (`stream.get_final_message().usage`)
- 스트리밍 오류는 `for` 안에서 터지므로 `try`/`except`가 `for` 전체를 감싸야 하고, 실패하면 `messages.pop()`으로 질문을 취소합니다. 빈 답도 대화 기록에 넣지 않습니다.
- 다음 브랜치(21)에서는 이 Generator를 웹 화면의 `st.write_stream`에 연결해 웹 챗봇에서 글이 흘러나오게 합니다.
