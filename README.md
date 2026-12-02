## 26. 기록 제한 · 새 대화

> 브랜치: `26` / 학습 시간: 2시간

### 목표

- 대화가 길어질수록 **입력 Token과 비용이 계속 커지는 것**을 숫자로 확인합니다.
- 기록 전체가 아니라 **최근 N쌍만** Claude에게 보내는 방법(`리스트[-n:]`)을 익히고, `limit_messages` 함수로 만듭니다.
- 기록이 잘려도 **화면(원래 기록)은 그대로**이고, 잘린 것은 보낼 목록뿐인 것을 확인합니다.
- 현재 방의 기록을 비워 **새 대화**를 시작하는 기능(`/새대화`)을 만듭니다.
- 웹 화면 사이드바에 체크박스와 슬라이더를 추가해 기록 제한을 직접 조절합니다.

### 핵심 개념

| 개념                                  | 설명                                                                                                                           |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| 기록과 비용                           | 기억을 위해 매 질문마다 이전 대화 전체를 다시 보내므로, 대화가 길어질수록 입력 Token과 비용이 계속 늘어납니다.                 |
| 기록 제한                             | 보낼 때 최근 대화만 남기고 오래된 앞부분은 보내지 않습니다. 대가로 **잘려 나간 내용은 Claude가 모르게** 됩니다.                |
| `리스트[-5:]`                         | **뒤에서 5개**를 잘라 새 리스트를 만듭니다. 리스트가 5개보다 짧으면 있는 만큼만 나옵니다.                                      |
| `리스트[:3]`                          | **앞에서 3개**를 잘라 새 리스트를 만듭니다.                                                                                    |
| `리스트[-1]`                          | 리스트의 맨 마지막 항목입니다.                                                                                                 |
| `max_pairs`                           | 남길 "질문·답 쌍"의 수입니다. 남길 메시지 수는 `max_pairs * 2 + 1`이고, `+ 1`은 방금 한 질문입니다.                            |
| 홀수 개로 자르기                      | 기록은 `user, assistant, ..., user` 순서로 쌓이고 마지막이 방금 한 질문이라, **홀수 개**로 자르면 첫 메시지도 `user`가 됩니다. |
| `max_pairs is None`                   | "제한 없음"이라는 뜻으로 기록을 그대로 돌려줍니다.                                                                             |
| 원본 보존                             | 자르면 새 리스트가 만들어지므로 **원래 기록은 그대로**입니다. 화면에는 전체 대화를, Claude에게는 최근 부분만 보낼 수 있습니다. |
| 새 대화                               | 현재 방의 기록을 `histories[session_id] = []`로 비웁니다. 기록이 비면 Claude는 이전 내용을 다시 모르게 됩니다.                 |
| `f"질문{number}"`                     | 글 안에 변수 값을 넣는 f-string입니다.                                                                                         |
| `range(1, 6)`                         | 1, 2, 3, 4, 5로 바뀌며 5번 반복하는 `for`문에 씁니다.                                                                          |
| `st.checkbox("글", value=True)`       | 체크 상자를 만들고, 체크되어 있으면 `True`를 돌려줍니다.                                                                       |
| `st.slider("글", 최소, 최대, 기본값)` | 막대를 끌어 숫자를 고르는 위젯입니다. 고른 숫자를 돌려줍니다.                                                                  |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 26
git branch
```

예상 결과:

```text
On branch 25
nothing to commit, working tree clean
Switched to a new branch '26'
  01
  ...
  25
* 26
  main
```

### 실습 2. 대화가 길어질수록 입력 Token이 커지는 것 측정

프로젝트 최상위 폴더에 `memory_growth.py`를 만듭니다. 사람이 입력하지 않고 질문 6개를 코드가 차례로 보냅니다.

```python
# 대화가 길어질수록 입력 Token이 커지는 것 측정하기 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import add_message, ask_chain, calculate_cost, personas, build_system_prompt

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

system_prompt = build_system_prompt(personas["간결한 도우미"])

questions = [
    "파이썬 리스트가 뭐야?",
    "딕셔너리는 뭐야?",
    "튜플은 뭐야?",
    "집합(set)은 뭐야?",
    "for문은 뭐야?",
    "함수는 뭐야?",
]

messages = []
total_input = 0
total_cost = 0
turn = 0

print("번호 | 보낸 메시지 수 | 입력 Token | 출력 Token")

for question in questions:
    turn = turn + 1
    add_message(messages, "user", question)

    try:
        answer, in_tokens, out_tokens = ask_chain(llm, messages, system_prompt)
    except anthropic.APIError as e:
        print("오류가 발생했어요:", e)
        break

    add_message(messages, "assistant", answer)

    total_input = total_input + in_tokens
    total_cost = total_cost + calculate_cost(in_tokens, out_tokens)

    print(f"{turn} | {len(messages) - 1} | {in_tokens} | {out_tokens}")

print(f"\n입력 Token 합계: {total_input}")
print(f"누적 비용: ${total_cost:.8f}")
```

```bash
python memory_growth.py
```

예상 결과(숫자는 실행마다 다릅니다):

```text
번호 | 보낸 메시지 수 | 입력 Token | 출력 Token
1 | 1 | NNN | NN
2 | 3 | NNN | NN
3 | 5 | NNN | NN
4 | 7 | NNN | NN
5 | 9 | NNN | NN
6 | 11 | NNN | NN

입력 Token 합계: NNNN
누적 비용: $0.0000NNNN
```

- "보낸 메시지 수"는 `1, 3, 5, 7, 9, 11`로 늘고, **입력 Token도 매번 늘어납니다.** 출력 Token은 답이 짧아서 크게 변하지 않습니다.
- `len(messages) - 1`은 호출이 끝나면 답이 하나 더 쌓여 있으므로, 방금 보낸 개수를 맞추려고 `1`을 뺀 것입니다.

### 실습 3. 최근 N쌍만 남기기

Claude를 호출하지 않으므로 비용이 들지 않습니다. 프로젝트 최상위 폴더에 `memory_limit.py`를 만듭니다.

```python
# 기록 제한: 최근 N쌍만 남기기 (Claude 호출 없음)

from chatbot import add_message

messages = []

for number in range(1, 6):
    add_message(messages, "user", f"질문{number}")
    add_message(messages, "assistant", f"답{number}")

add_message(messages, "user", "질문6")

print("전체 메시지 수:", len(messages))

max_pairs = 2
keep = max_pairs * 2 + 1
print("남길 메시지 수:", keep)

recent = messages[-keep:]

print("\n[보낼 메시지]")
for message in recent:
    print(message["role"], ":", message["content"])

print("\n보낼 메시지 수:", len(recent))
print("첫 메시지의 역할:", recent[0]["role"])
print("마지막 메시지의 역할:", recent[-1]["role"])
print("원래 기록의 메시지 수 (그대로여야 함):", len(messages))

short = messages[:3]
print("\n짧은 기록(3개)에 [-5:]를 적용하면:", len(short[-keep:]), "개")
```

```bash
python memory_limit.py
```

실행 결과(같은 로직을 실행해 확인한 출력):

```text
전체 메시지 수: 11
남길 메시지 수: 5

[보낼 메시지]
user : 질문4
assistant : 답4
user : 질문5
assistant : 답5
user : 질문6

보낼 메시지 수: 5
첫 메시지의 역할: user
마지막 메시지의 역할: user
원래 기록의 메시지 수 (그대로여야 함): 11

짧은 기록(3개)에 [-5:]를 적용하면: 3 개
```

- 질문1~3과 답1~3은 잘려 나가서 Claude는 **질문4부터**만 봅니다. 이름 같은 앞부분의 정보는 잊어버립니다.
- 자른 기록이 항상 `user`로 시작하도록 **홀수 개**로 자릅니다. Claude API 문서는 [요청 안에서 같은 역할의 메시지가 연속되면 하나의 턴으로 합쳐진다](https://platform.claude.com/docs/en/api/messages)고 설명합니다. "첫 메시지는 반드시 `user`여야 한다"는 규칙은 문서에서 확인하지 못했지만, 안전하게 항상 `user`로 시작하게 만들었습니다.

### 실습 4. 새 대화: 현재 방의 기록 지우기

새 대화를 시작하는 방법은 두 가지입니다.

1. **기록을 비운다:** `histories[session_id] = []`
2. **새 방을 쓴다:** `/방3`처럼 아직 없는 방 이름으로 옮깁니다. (브랜치 25)

이번에는 1번을 `/새대화` 명령으로 만듭니다. `/새대화`는 일반 방 이동(`/방이름`)보다 **먼저** 검사해야 합니다. 둘 다 `/`로 시작하기 때문입니다. 프로젝트 최상위 폴더에 `memory_new.py`를 만듭니다.

```python
# 새 대화: 현재 방의 기록 지우기 (터미널 실습)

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

print("대화방 챗봇입니다.")
print("명령: /새대화 (현재 방 기록 지우기), /방이름 (방 옮기기), 종료")

while True:
    question = input(f"\n[{session_id}] 나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    if question == "/새대화":
        count = len(get_history(histories, session_id))
        histories[session_id] = []
        print(f"'{session_id}' 방의 기록을 지웠어요. (지운 메시지 {count}개)")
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
python memory_new.py
```

`안녕, 내 이름은 지민이야.` → `내 이름이 뭐라고 했지?` → `/새대화` → `내 이름이 뭐라고 했지?` → `종료` 순서로 입력합니다.

예상 결과(답과 Token은 실행마다 다릅니다):

```text
[방1] 나: 안녕, 내 이름은 지민이야.
Claude: (두 문장 이내의 인사)

[방1] 나: 내 이름이 뭐라고 했지?
Claude: (지민이라는 답)

[방1] 나: /새대화
'방1' 방의 기록을 지웠어요. (지운 메시지 4개)

[방1] 나: 내 이름이 뭐라고 했지?
Claude: (이름을 모른다는 취지의 답)

대화방별 쌓인 메시지 개수:
  방1: 2개
```

같은 방, 같은 질문인데 `/새대화` 전에는 이름을 알고 **후에는 모릅니다.** 기억이 우리가 보내는 기록에 달려 있기 때문입니다.

### 실습 5. 두뇌 파일에 `limit_messages` 추가

`chatbot.py`의 **맨 끝**에 아래 코드를 추가합니다. 기존 코드는 건드리지 않습니다.

```python
def limit_messages(messages, max_pairs):
    if max_pairs is None:
        return messages

    keep = max_pairs * 2 + 1

    if len(messages) <= keep:
        return messages

    return messages[-keep:]
```

- `max_pairs`가 `None`이면 제한 없이 그대로 돌려주고, 기록이 남길 개수보다 짧으면 자르지 않습니다.
- 이 함수는 **보낼 목록만** 돌려주고 원래 기록은 건드리지 않습니다.
- 같은 로직을 질문 8번 동안 돌려서 보낼 메시지 수가 `1, 3, 5, 5, 5, 5, 5, 5`로 나오고 항상 `user`로 시작하는 것을 확인했습니다.

프로젝트 최상위 폴더에 `memory_limit_chat.py`를 만들어 실제 호출로 확인합니다. 실습 2의 질문에 두 개(`클래스`, `모듈`)를 더해 8개를 보냅니다.

```python
# 기록 제한을 적용한 대화: 입력 Token이 늘지 않는 것 확인 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import add_message, ask_chain, calculate_cost, limit_messages, personas, build_system_prompt

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

system_prompt = build_system_prompt(personas["간결한 도우미"])

questions = [
    "파이썬 리스트가 뭐야?",
    "딕셔너리는 뭐야?",
    "튜플은 뭐야?",
    "집합(set)은 뭐야?",
    "for문은 뭐야?",
    "함수는 뭐야?",
    "클래스는 뭐야?",
    "모듈은 뭐야?",
]

max_pairs = 2
messages = []
total_input = 0
total_cost = 0
turn = 0

print(f"최근 {max_pairs}쌍만 보냅니다.")
print("번호 | 전체 기록 | 보낸 메시지 수 | 입력 Token")

for question in questions:
    turn = turn + 1
    add_message(messages, "user", question)

    to_send = limit_messages(messages, max_pairs)

    try:
        answer, in_tokens, out_tokens = ask_chain(llm, to_send, system_prompt)
    except anthropic.APIError as e:
        print("오류가 발생했어요:", e)
        break

    print(f"{turn} | {len(messages)} | {len(to_send)} | {in_tokens}")

    add_message(messages, "assistant", answer)

    total_input = total_input + in_tokens
    total_cost = total_cost + calculate_cost(in_tokens, out_tokens)

print(f"\n입력 Token 합계: {total_input}")
print(f"누적 비용: ${total_cost:.8f}")
print(f"화면(기록)에 남아 있는 메시지 수: {len(messages)}")
```

```bash
python memory_limit_chat.py
```

예상 결과(숫자는 실행마다 다릅니다. 메시지 수 열은 같은 로직을 실행해 확인했고, 입력 Token은 예상입니다):

```text
최근 2쌍만 보냅니다.
번호 | 전체 기록 | 보낸 메시지 수 | 입력 Token
1 | 1 | 1 | NNN
2 | 3 | 3 | NNN
3 | 5 | 5 | NNN
4 | 7 | 5 | NNN
5 | 9 | 5 | NNN
6 | 11 | 5 | NNN
7 | 13 | 5 | NNN
8 | 15 | 5 | NNN

입력 Token 합계: NNNN
누적 비용: $0.0000NNNN
화면(기록)에 남아 있는 메시지 수: 16
```

- 4번부터 보낸 메시지 수가 `5`에서 멈추고 **입력 Token도 더 이상 크게 늘지 않습니다.** (실습 2에서는 계속 늘었습니다.)
- 기록(`messages`)에는 8쌍이 모두 남아 있어서 마지막 줄이 `16`입니다. 잘린 것은 보낼 목록뿐입니다.

### 실습 6. 웹 화면에 연결: 기록 제한 설정

`streamlit_app.py`에서 **바뀌는 3곳**입니다. (이 파일의 나머지 부분은 브랜치 24와 같습니다.)

**변경 1.** `from chatbot import ...` 줄의 이름 목록 끝에 `limit_messages`를 추가합니다.

**변경 2.** 첫 번째 사이드바 블록에서 엔진 `selectbox` 바로 아래에 추가합니다. (`with st.sidebar:` 블록 안이므로 들여쓰기를 엔진 줄과 똑같이 맞춥니다.)

```python
    limit_on = st.checkbox("기록 제한 사용", value=True)

    if limit_on:
        max_pairs = st.slider("보낼 최근 대화 수 (질문·답 쌍)", 1, 10, 3)
    else:
        max_pairs = None
```

**변경 3.** 브랜치 24에서 만든 `if engine == "LangChain":` 블록 바로 위에 한 줄을 추가하고, 블록 안의 `st.session_state.messages`를 `to_send`로 바꿉니다. 들여쓰기는 원래 줄과 같게 맞춥니다.

```python
to_send = limit_messages(st.session_state.messages, max_pairs)

if engine == "LangChain":
    stream = ask_chain_stream(llm, to_send, system_prompt, usage=usage)
else:
    stream = ask_claude_stream(client, to_send, system_prompt, usage=usage)

answer = st.write_stream(stream)
```

- 이 시점의 기록 맨 마지막은 방금 한 질문(`user`)이라서, 자른 목록도 항상 `user`로 시작합니다.
- 화면에 그려지는 대화(`for message in st.session_state.messages`)는 **자르지 않습니다.** 화면에는 전체 대화가 계속 보입니다.
- 두 위젯은 `if prompt:`보다 먼저 만들어져야 합니다.
- 작은 테스트 앱으로 체크 상태에서는 슬라이더 값(기본 `3`, 바꾸면 `5`)이, 체크를 끄면 `None`이 되는 것을 확인했습니다.

```bash
streamlit run streamlit_app.py
```

1. 사이드바에서 슬라이더를 `1`로 맞춥니다.
2. `내 이름은 지민이야.` → `파이썬이 뭐야?` → `내 이름이 뭐라고 했지?`를 질문합니다. 마지막 답은 이름을 모른다는 취지여야 합니다.
3. "기록 제한 사용" 체크를 끄고 다시 `내 이름이 뭐라고 했지?`를 질문합니다. 이번에는 지민이라고 답해야 합니다.
4. 어느 경우에도 화면에는 대화가 처음부터 모두 보여야 합니다.

### 자주 발생하는 오류

| 증상                                               | 원인과 해결                                                                                                                                           |
| -------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ImportError: cannot import name 'limit_messages'` | `chatbot.py` 끝에 함수를 추가하지 않았거나 저장하지 않았습니다.                                                                                       |
| `NameError: name 'limit_messages' is not defined`  | `streamlit_app.py`(또는 실습 파일)의 `from chatbot import ...` 줄에 `limit_messages`를 넣지 않았습니다.                                               |
| `NameError: name 'max_pairs' is not defined`       | 사이드바의 슬라이더 코드가 `if prompt:`보다 아래에 있거나 만들어지지 않았습니다.                                                                      |
| 보낸 메시지 수가 계속 늘어남                       | `limit_messages` 결과를 `ask_...`에 넘기지 않고 원래 `messages`를 넘기고 있습니다. `to_send`를 넘겨야 합니다.                                         |
| 슬라이더를 `1`로 해도 이름을 기억함                | 제한을 적용하기 전의 `st.session_state.messages`를 그대로 넘겼거나, 체크박스를 끄지 않았는데 체크 상태를 착각했습니다. 코드와 체크 상태를 확인합니다. |
| 자른 뒤 화면의 대화도 줄어듦                       | 화면을 그리는 `for`문에 자른 목록을 쓰고 있습니다. 화면에는 원래 기록을 씁니다.                                                                       |
| `/새대화`가 방 이동으로 처리됨                     | `question == "/새대화"` 검사가 `question.startswith("/")` 검사보다 **아래에** 있습니다. 순서를 바꿉니다.                                              |
| `/새대화` 뒤에도 이름을 기억함                     | `histories[session_id] = []`가 아니라 다른 변수를 비우고 있습니다. 현재 방의 이름(`session_id`)으로 비웁니다.                                         |
| 인증·모델·한도 오류                                | 브랜치 15 오류표를 확인합니다.                                                                                                                        |

### 확인 문제

**문제 1.** 대화가 길어질수록 입력 Token과 비용이 커지는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

Claude가 기억하는 것이 아니라 매 질문마다 이전 대화 전체를 다시 보내기 때문입니다. 기록이 길어지면 보내는 입력 Token이 매번 그만큼 늘어납니다.

</details>

**문제 2.** 아래 코드의 결과는 무엇입니까?

```python
numbers = [1, 2, 3, 4, 5, 6, 7]
print(numbers[-3:])
print(numbers[:2])
```

<details>
<summary>정답 보기</summary>

`[5, 6, 7]`과 `[1, 2]`입니다. `[-3:]`은 뒤에서 3개, `[:2]`는 앞에서 2개입니다.

</details>

**문제 3.** 남길 질문·답 쌍이 3개일 때, 방금 한 질문을 포함해 몇 개의 메시지를 남깁니까? 홀수 개로 남기는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

`3 * 2 + 1 = 7`개입니다. 기록은 `user, assistant, ..., user` 순서로 쌓이고 마지막이 방금 한 질문이라, 홀수 개로 자르면 첫 메시지도 `user`가 되어 순서가 깔끔하게 유지됩니다.

</details>

**문제 4.** 기록을 제한하면 어떤 대가가 있습니까?

<details>
<summary>정답 보기</summary>

잘려 나간 앞부분의 내용은 Claude가 모르게 됩니다. 예를 들어 처음에 알려 준 이름이 최근 대화에서 밀려나면 이름을 묻는 질문에 답하지 못합니다. 비용을 줄이는 대신 잊어버리는 것입니다.

</details>

**문제 5.** 기록을 제한해도 화면에는 전체 대화가 그대로 보이는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

`messages[-keep:]`처럼 자르면 새 리스트가 만들어지고 원래 기록은 그대로이기 때문입니다. 화면은 원래 기록으로 그리고, Claude에게는 잘린 새 리스트만 보냅니다.

</details>

**문제 6.** `/새대화`를 `question.startswith("/")` 검사보다 먼저 검사해야 하는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

`/새대화`도 `/`로 시작하기 때문입니다. `startswith("/")` 검사가 먼저 있으면 `/새대화`가 "새대화"라는 방 이름으로 옮기는 명령으로 처리되어 기록이 지워지지 않습니다.

</details>

### 핵심 정리

- 대화가 길어질수록 입력 Token과 비용이 늘어납니다. 기록 제한은 최근 대화만 보내서 이를 막습니다.
- `리스트[-n:]`은 뒤에서 n개, `리스트[:n]`은 앞에서 n개를 새 리스트로 잘라 냅니다. 원래 리스트는 그대로입니다.
- `limit_messages(messages, max_pairs)`는 `max_pairs * 2 + 1`개만 남기고, `max_pairs`가 `None`이면 제한 없이 그대로 돌려줍니다.
- 기록을 제한하면 잘려 나간 내용은 Claude가 모르게 됩니다. 화면에는 전체 대화를 보여 주고, Claude에게 보낼 목록만 자릅니다.
- 새 대화는 현재 방의 기록을 `histories[session_id] = []`로 비우는 것입니다. 기록이 비면 Claude는 이전 내용을 다시 모릅니다.
- 웹 화면의 `st.checkbox`와 `st.slider`로 기록 제한을 직접 조절하고, 위젯은 `if prompt:`보다 먼저 만듭니다.
- 지금 기록은 프로그램을 끄면 사라집니다. 다음 브랜치(27)에서 데이터베이스(DB)와 Supabase를 배우고, 브랜치 29에서 기록을 저장·조회합니다.
