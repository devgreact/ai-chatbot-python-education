## 25. Memory 원리

> 브랜치: `25` / 학습 시간: 2시간

### 목표

- Claude는 이전 대화를 스스로 기억하지 못하고, "기억"은 우리가 기록을 모아 두었다가 **매번 다시 보내는 것**임을 확인합니다.
- 대화방 번호(`session_id`)별로 기록을 보관하는 보관함(딕셔너리)을 직접 만듭니다.
- 보관함과 체인(`ask_chain`)을 연결해서 대화방 두 개를 오가며 **방마다 기억이 따로 있는 것**을 확인합니다.
- 보관함 함수를 `chatbot.py`로 옮겨 여러 파일에서 가져다 씁니다.
- 직접 만든 방식이 LangChain이 권하는 최신 방식(체크포인터 + `thread_id`)과 어떻게 대응되는지 이해합니다.

### 핵심 개념

| 개념                                 | 설명                                                                                                          |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------- |
| 상태 없음 (stateless)                | Claude는 호출할 때마다 우리가 보낸 내용만 보고 답합니다. 이전 호출을 기억하지 못합니다.                       |
| Memory(기억)                         | Claude가 기억하는 것이 아니라, 이전 대화(메시지 리스트)를 모아 두었다가 **매번 다시 보내 주는 것**입니다.     |
| `session_id`                         | 대화방을 구분하는 이름표입니다. (예: `"방1"`, `"방2"`)                                                        |
| 보관함                               | `{방 번호: 그 방의 메시지 리스트}` 모양의 딕셔너리입니다. 변수 이름은 `histories`입니다.                      |
| `get_history(histories, session_id)` | 방 번호로 기록을 꺼냅니다. 처음 꺼내는 방이면 빈 리스트를 새로 만들어 줍니다.                                 |
| `not in`                             | 딕셔너리의 키 중에 값이 **없으면** `True`입니다.                                                              |
| `is`                                 | 두 값이 **같은 리스트 자체**인지 확인합니다.                                                                  |
| `list(딕셔너리.keys())`              | 딕셔너리의 키들을 리스트로 만들어 보여 줍니다.                                                                |
| `for 키 in 딕셔너리:`                | 딕셔너리를 `for`로 돌리면 키가 하나씩 나옵니다.                                                               |
| `글[1:]`                             | 글자 1번 위치부터 끝까지 잘라 냅니다. (위치는 0부터 셉니다.)                                                  |
| `글.startswith("/")`                 | 글이 `/`로 시작하면 `True`입니다.                                                                             |
| 체크포인터 / `thread_id`             | LangChain이 권하는 최신 방식입니다. 우리가 만든 보관함이 체크포인터, `session_id`가 `thread_id`에 대응합니다. |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 25
git branch
```

예상 결과:

```text
On branch 24
nothing to commit, working tree clean
Switched to a new branch '25'
  01
  ...
  24
* 25
  main
```

### 실습 2. Claude는 기억하지 못한다: 기록 없이 vs 기록과 함께

프로젝트 최상위 폴더에 `memory_stateless.py`를 만듭니다. 두 호출의 마지막 질문은 똑같고, **앞에 기록이 있느냐 없느냐**만 다릅니다.

```python
# 기록을 안 보낼 때와 보낼 때 비교 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

system_message = {
    "role": "system",
    "content": "당신은 간결한 도우미입니다. 모든 답은 한 문장으로 합니다.",
}

print("[1] 기록 없이 두 번째 질문만 보내기")
response1 = llm.invoke([
    system_message,
    {"role": "user", "content": "내 이름이 뭐라고 했지?"},
])
print("Claude:", response1.text)

print("\n[2] 첫 대화 기록과 함께 보내기")
history = [
    {"role": "user", "content": "안녕, 내 이름은 지민이야."},
    {"role": "assistant", "content": "안녕하세요, 지민 님!"},
    {"role": "user", "content": "내 이름이 뭐라고 했지?"},
]
response2 = llm.invoke([system_message] + history)
print("Claude:", response2.text)
```

```bash
python memory_stateless.py
```

예상 결과(답은 실행마다 다릅니다):

```text
[1] 기록 없이 두 번째 질문만 보내기
Claude: (이름을 알려 주신 적이 없어서 알 수 없다는 취지의 답)

[2] 첫 대화 기록과 함께 보내기
Claude: (지민이라는 답)
```

- `[system_message] + history`는 리스트 더하기입니다. 규칙(`system`)을 맨 앞에 붙입니다.
- Memory는 Claude의 능력이 아니라 **우리가 기록을 보내 주는 일**입니다.

### 실습 3. 대화방별 기록 보관함 만들기

프로젝트 최상위 폴더에 `memory_store.py`를 만듭니다. Claude를 호출하지 않으므로 비용이 들지 않습니다.

```python
# 대화방별 기록 보관함 만들기 (Claude 호출 없음)

from chatbot import add_message

histories = {}


def get_history(histories, session_id):
    if session_id not in histories:
        histories[session_id] = []
    return histories[session_id]


print("처음 방 목록:", list(histories.keys()))

history_a = get_history(histories, "방1")
add_message(history_a, "user", "안녕, 내 이름은 지민이야.")
add_message(history_a, "assistant", "안녕하세요, 지민 님!")

history_b = get_history(histories, "방2")
add_message(history_b, "user", "영어 단어 apple 뜻이 뭐야?")

print("방 목록:", list(histories.keys()))
print("방1 메시지 수:", len(get_history(histories, "방1")))
print("방2 메시지 수:", len(get_history(histories, "방2")))
print("방1을 다시 꺼내면 같은 리스트인가?", get_history(histories, "방1") is history_a)
print("방3 (처음 꺼냄) 메시지 수:", len(get_history(histories, "방3")))
print("방 목록:", list(histories.keys()))

print()
print("[방1 내용]")
for message in get_history(histories, "방1"):
    print(message["role"], ":", message["content"])
```

```bash
python memory_store.py
```

실행 결과(같은 로직을 실행해 확인한 출력):

```text
처음 방 목록: []
방 목록: ['방1', '방2']
방1 메시지 수: 2
방2 메시지 수: 1
방1을 다시 꺼내면 같은 리스트인가? True
방3 (처음 꺼냄) 메시지 수: 0
방 목록: ['방1', '방2', '방3']

[방1 내용]
user : 안녕, 내 이름은 지민이야.
assistant : 안녕하세요, 지민 님!
```

- 방3은 처음 꺼내는 순간 빈 리스트로 만들어져서 메시지 수가 `0`이고, 방 목록에 추가됩니다.
- `is`가 `True`이면 방1을 다시 꺼내도 **같은 기록**이라는 뜻입니다.

### 실습 4. 보관함 + 체인: 대화방 두 개로 대화하기

보관함과 브랜치 23의 `ask_chain`을 연결합니다. 흐름은 매번 같습니다. **방 번호로 기록을 꺼내고 → 질문을 더하고 → Claude에게 보내고 → 답을 더합니다.** 프로젝트 최상위 폴더에 `memory_rooms.py`를 만듭니다. (아래는 실습 5에서 `get_history`를 `chatbot.py`로 옮긴 **최종 모양**입니다. 실습 4에서는 `from chatbot import ...` 줄에 `get_history`가 없고, 파일 안에 `get_history` 함수 정의가 있었습니다.)

```python
# 대화방 두 개로 기억이 분리되는 것 확인하기 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import add_message, ask_chain, get_history, personas, build_system_prompt

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

histories = {}

system_prompt = build_system_prompt(personas["간결한 도우미"])
session_id = "방1"

print("대화방 챗봇입니다. 방을 옮기려면 '/방이름', 끝내려면 '종료'를 입력하세요.")

while True:
    question = input(f"\n[{session_id}] 나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    if question.startswith("/"):
        new_id = question[1:].strip()
        if new_id == "":
            print("방 이름이 비어 있어요. 예: /방2")
            continue
        session_id = new_id
        count = len(get_history(histories, session_id))
        print(f"'{session_id}' 방으로 이동했어요. (쌓인 메시지 {count}개)")
        continue

    messages = get_history(histories, session_id)
    add_message(messages, "user", question)

    try:
        answer, in_tokens, out_tokens = ask_chain(llm, messages, system_prompt)
    except anthropic.APIError as e:
        messages.pop()
        print("오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    add_message(messages, "assistant", answer)
    print("Claude:", answer)
    print(f"(입력 {in_tokens} Token, 출력 {out_tokens} Token)")

print("\n대화방별 쌓인 메시지 개수:")
for room in histories:
    print(f"  {room}: {len(histories[room])}개")
```

```bash
python memory_rooms.py
```

`안녕, 내 이름은 지민이야.` → `/방2` → `내 이름이 뭐라고 했지?` → `/방1` → `내 이름이 뭐라고 했지?` → `종료` 순서로 입력합니다.

예상 결과(답과 Token은 실행마다 다릅니다):

```text
[방1] 나: 안녕, 내 이름은 지민이야.
Claude: (두 문장 이내의 인사)

[방1] 나: /방2
'방2' 방으로 이동했어요. (쌓인 메시지 0개)

[방2] 나: 내 이름이 뭐라고 했지?
Claude: (이름을 모른다는 취지의 답)

[방2] 나: /방1
'방1' 방으로 이동했어요. (쌓인 메시지 2개)

[방1] 나: 내 이름이 뭐라고 했지?
Claude: (지민이라는 답)

대화방별 쌓인 메시지 개수:
  방1: 4개
  방2: 2개
```

- 같은 질문에 **방2는 모르고 방1은 안다**는 점이 핵심입니다. 기억은 방의 기록 전체를 매번 보내기 때문에 생기고, 방마다 기록이 따로이기 때문에 분리됩니다.
- `question[1:]`은 `"/방2"`에서 `/`를 뺀 `"방2"`입니다.

### 실습 5. 보관함 함수를 두뇌 파일로 옮기기

같은 함수가 여러 파일에 있으면 고칠 때 모두 고쳐야 하므로, `chatbot.py` **맨 끝**에 한 번만 추가하고 `import`로 가져옵니다. 기존 코드는 건드리지 않습니다.

```python
def get_history(histories, session_id):
    if session_id not in histories:
        histories[session_id] = []
    return histories[session_id]
```

그리고 `memory_rooms.py`의 `from chatbot import ...` 줄에 `get_history`를 추가하고, 파일 안의 같은 함수 정의는 지웁니다. (위 실습 4의 최종 코드가 그 모양입니다.)

```bash
python -c "from chatbot import get_history; h = {}; get_history(h, 'a'); print(h)"
python memory_rooms.py
```

두 번째 명령은 바로 `종료`를 입력합니다. API를 호출하지 않아서 비용이 들지 않습니다.

예상 결과:

```text
{'a': []}
```

```text
대화방 챗봇입니다. 방을 옮기려면 '/방이름', 끝내려면 '종료'를 입력하세요.

[방1] 나: 종료

대화방별 쌓인 메시지 개수:
```

### 직접 만든 방식과 최신 방식

원래 계획은 LangChain의 `InMemoryChatMessageHistory`를 쓰는 것이었지만, 같은 환경(langchain-core 1.8.5)에서 실행해 보니 이 클래스는 **1.6.4부터 deprecated(사용 중단 예고)이고 2.0.0에서 제거될 예정**이라는 경고가 나와서 쓰지 않았습니다. 대신 원리를 직접 만들어 보았습니다.

LangChain의 [짧은 기억(short-term memory) 문서](https://docs.langchain.com/oss/python/langchain/short-term-memory)가 권하는 방식은 에이전트에 체크포인터와 `thread_id`를 주어 스레드마다 대화 기록을 따로 보존하는 것입니다. 우리가 만든 것과 이렇게 대응됩니다.

| 우리가 만든 것                | 최신 방식                                                                              | 설명                                                      |
| ----------------------------- | -------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| `histories` 딕셔너리          | 체크포인터 (checkpointer)                                                              | 상태를 스레드별로 보존해서 나중에 이어 갈 수 있게 합니다. |
| `session_id`                  | `thread_id`                                                                            | 같은 ID는 기록을 공유하고, 다른 ID는 분리됩니다.          |
| `messages` 리스트             | 상태(state)의 `messages`                                                               | 대화 기록이 들어 있는 곳입니다.                           |
| 매번 기록 전체를 직접 보냄    | 체크포인터가 자동으로 불러와서 보냄                                                    | 원리는 같습니다.                                          |
| 프로그램을 끄면 기록이 사라짐 | 개발용 `InMemorySaver`도 같고, 운영에서는 DB 기반 저장소(`PostgresSaver` 등)를 씁니다. | 문서의 안내입니다.                                        |

- 최신 방식은 `langchain`과 `langgraph` 패키지가 필요해서 **브랜치 40(LangGraph)** 에서 다룹니다. 최신 방식의 코드는 아직 직접 실행해 보지 않았습니다.
- 기록을 DB에 저장하는 일은 **브랜치 27~29**, 기록이 너무 길어질 때 줄이는 일은 **브랜치 26**에서 합니다.

### 자주 발생하는 오류

| 증상                                            | 원인과 해결                                                                                                      |
| ----------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `ImportError: cannot import name 'get_history'` | `chatbot.py` 끝에 함수를 추가하지 않았거나 저장하지 않았습니다.                                                  |
| `NameError: name 'get_history' is not defined`  | `memory_rooms.py`의 `from chatbot import ...` 줄에 `get_history`가 빠졌습니다.                                   |
| 방1로 돌아와도 이름을 모름                      | `histories`를 `while` 안에서 `{}`로 다시 만들고 있습니다. `histories = {}`는 반복문 **밖**에서 한 번만 만듭니다. |
| 방2에서도 이름을 앎                             | 방을 옮기지 않았거나(`/방2` 입력 확인), 방 이름을 `session_id`에 넣지 않았습니다.                                |
| `KeyError`                                      | `histories["방1"]`처럼 직접 꺼냈는데 아직 없는 방입니다. `get_history`로 꺼내면 없을 때 새로 만들어 줍니다.      |
| `/`만 입력했더니 안내가 나옴                    | 정상입니다. 방 이름이 비어 있으면 안내하고 이동하지 않습니다.                                                    |
| 같은 질문인데 방1 기록이 두 번 쌓임             | 질문을 `add_message`로 더하는 줄이 두 번 실행되고 있지 않은지 확인합니다.                                        |
| 인증·모델·한도 오류                             | 브랜치 15 오류표를 확인합니다.                                                                                   |

### 확인 문제

**문제 1.** Claude가 이전 대화를 "기억"하는 것처럼 보이는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

Claude가 기억하는 것이 아니라, 우리가 이전 대화를 메시지 리스트로 모아 두었다가 **매번 다시 보내 주기 때문**입니다. 기록 없이 보내면 Claude는 앞의 내용을 모릅니다.

</details>

**문제 2.** `session_id`를 쓰는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

대화방이 여러 개일 때 방마다 기록을 따로 보관하고 꺼내기 위해서입니다. 방 번호가 같으면 같은 기록을 이어 쓰고, 다르면 서로 섞이지 않습니다.

</details>

**문제 3.** `get_history`가 방 번호가 처음 나온 경우에 하는 일은 무엇입니까?

<details>
<summary>정답 보기</summary>

`session_id not in histories`가 `True`이므로 그 방의 빈 리스트(`[]`)를 새로 만들어 `histories`에 넣고, 그 리스트를 돌려줍니다.

</details>

**문제 4.** 아래 코드의 결과는 무엇입니까?

```python
"/방2"[1:]
```

<details>
<summary>정답 보기</summary>

`"방2"`입니다. `[1:]`은 글자 1번 위치(`/`는 0번)부터 끝까지 잘라 냅니다.

</details>

**문제 5.** 같은 함수를 여러 파일에 각각 적지 않고 `chatbot.py`에 한 번만 두는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

고칠 때 한 곳만 고치면 되기 때문입니다. 같은 함수가 여러 파일에 있으면 하나만 고치고 나머지를 빼먹는 실수가 생깁니다. 다른 파일에서는 `import`로 가져와 씁니다.

</details>

**문제 6.** 이번 브랜치에서 만든 `histories`는 프로그램을 끄면 어떻게 되며, 어느 브랜치에서 해결합니까?

<details>
<summary>정답 보기</summary>

변수(메모리)에만 있으므로 프로그램을 끄면 모두 사라집니다. 기록을 DB에 저장해서 다시 불러오는 일은 브랜치 27~29에서 합니다.

</details>

### 핵심 정리

- Claude는 상태가 없습니다. "기억"은 이전 대화를 모아 두었다가 **매번 다시 보내는 것**입니다.
- 대화방별 기록은 `{session_id: 메시지 리스트}` 딕셔너리(보관함)에 두고, `get_history`로 꺼냅니다. 처음 꺼내는 방은 빈 리스트로 만들어 줍니다.
- 한 번의 대화는 **기록 꺼내기 → 질문 더하기 → 전체 보내기 → 답 더하기** 순서입니다.
- 방마다 기록이 따로이므로 방2는 모르는 내용을 방1은 압니다.
- 보관함 함수는 `chatbot.py`에 한 번만 두고 `import`로 가져옵니다.
- 직접 만든 보관함은 LangChain 최신 방식의 체크포인터, `session_id`는 `thread_id`에 대응합니다. 최신 방식은 브랜치 40(LangGraph)에서 다룹니다.
- 지금 보관함은 프로그램을 끄면 사라집니다. 기록 줄이기는 브랜치 26, DB 저장은 브랜치 27~29에서 합니다.
- 다음 브랜치(26)에서는 기록 제한(너무 길어진 기록 줄이기)과 새 대화를 다룹니다.
