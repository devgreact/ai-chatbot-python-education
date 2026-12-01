## 14. Streamlit 채팅 화면

> 브랜치: `14` / 학습 시간: 2.5시간

### 목표

- `st.chat_message`와 `st.chat_input`으로 실제 채팅 앱처럼 **말풍선과 하단 입력창**을 만듭니다.
- 13번 브랜치의 `session_state["messages"]`에 대화를 쌓고, 쌓인 대화 전체를 말풍선으로 다시 그립니다.
- 사이드바(`st.sidebar`)와 숫자 카드(`st.metric`, `st.columns`)로 화면을 정리합니다.
- 코드 **실행 순서**가 화면 결과를 바꾼다는 것을 이해합니다.

### 핵심 개념

| 개념                                        | 설명                                                                                                                                              |
| ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| `st.chat_message("user")` / `("assistant")` | 사용자 / AI 말풍선을 만듭니다. `with` 블록 안에 들여쓴 줄이 말풍선 안에 들어갑니다.                                                               |
| 말풍선 이름과 아이콘                        | `"user"`·`"human"`은 사용자 아이콘, `"assistant"`·`"ai"`는 봇 아이콘, 다른 이름은 첫 글자가 아이콘이 됩니다. `avatar=`로 직접 정할 수도 있습니다. |
| `st.chat_input("안내")`                     | 화면 맨 아래에 고정되는 입력창입니다. 보낸 순간에만 글자를 돌려주고, 평소에는 `None`입니다.                                                       |
| `if prompt:`                                | `None`이나 `""`이면 거짓, 내용이 있는 글자면 참입니다. "보낸 글자가 있으면"을 뜻합니다.                                                           |
| `message["role"]` 바로 넘기기               | 저장된 `role` 값이 말풍선 이름과 같아서 `st.chat_message(message["role"])`로 쓸 수 있습니다.                                                      |
| 쌓기 → 그리기 순서                          | 새 대화를 `messages`에 먼저 쌓고, 그다음 `for`로 전체를 그립니다.                                                                                 |
| `st.sidebar`                                | 화면 왼쪽 보조 영역입니다. `with st.sidebar:` 블록으로 씁니다.                                                                                    |
| `st.columns(2)` / `st.metric(...)`          | 화면을 가로 두 칸으로 나누고, 칸마다 숫자 카드를 놓습니다. `col1, col2 = ...`는 칸 두 개를 한 번에 받습니다.                                      |
| `st.set_page_config(...)`                   | 브라우저 탭 제목과 아이콘을 정합니다. 반드시 **첫 번째** Streamlit 명령이어야 합니다.                                                             |
| 키워드 인자                                 | `page_title="..."`처럼 `이름=값`으로 값을 넘깁니다.                                                                                               |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 14
git branch
```

예상 결과:

```text
On branch 13
nothing to commit, working tree clean
Switched to a new branch '14'
  01
  ...
  13
* 14
  main
```

### 실습 2. st.chat_message로 말풍선 보여 주기

`streamlit_app.py`를 아래 코드로 바꿉니다. (13번의 완성 코드는 Git에 남아 있고, 이번 브랜치에서 채팅 화면으로 다시 완성합니다.)

```python
import streamlit as st

st.title("말풍선 보기")

with st.chat_message("user"):
    st.write("안녕하세요!")

with st.chat_message("assistant"):
    st.write("안녕하세요! 무엇을 도와드릴까요?")
    st.caption("assistant 말풍선 안의 작은 글자입니다.")

st.write("이 줄은 말풍선 밖입니다.")
```

실행:

```bash
streamlit run streamlit_app.py
```

예상 결과:

```text
[사용자 아이콘] 안녕하세요!

[AI 아이콘]    안녕하세요! 무엇을 도와드릴까요?
               assistant 말풍선 안의 작은 글자입니다.

이 줄은 말풍선 밖입니다.
```

마지막 줄이 말풍선 밖에 나온 이유는 `with` 블록 바깥(들여쓰기 없음)의 코드이기 때문입니다. AI 말풍선을 만들 때 넘기는 이름은 `"assistant"` 입니다.

### 질문과 답변

**Q. 아이콘은 어떻게 나오는거야?**

**A.** `st.chat_message("이름")`에 넘긴 이름을 보고 Streamlit이 아이콘을 자동으로 고릅니다. 공식 문서 기준 규칙은 다음과 같습니다.

| 넘기는 이름                   | 나오는 아이콘                      |
| ----------------------------- | ---------------------------------- |
| `"user"` 또는 `"human"`       | 기본 사용자 아이콘                 |
| `"assistant"` 또는 `"ai"`     | 기본 AI(봇) 아이콘                 |
| 그 밖의 이름 (예: `"홍길동"`) | 이름의 첫 글자가 아이콘으로 표시됨 |

- 이름 자체는 화면에 보이지 않습니다. 아이콘을 고르는 용도이고, 빈 문자열(`""`)은 피해야 합니다.
- 아이콘을 직접 정하려면 `avatar=`를 씁니다. 이모지 한 글자나 Material 아이콘(`":material/아이콘_이름:"`) 형식을 쓸 수 있습니다. 생략하면 이름으로 정해집니다.

```python
with st.chat_message("assistant", avatar="🤖"):
    st.write("아이콘을 직접 정한 말풍선입니다.")
```

우리가 저장하는 `role` 값(`"user"`, `"assistant"`)을 그대로 넘기면 아이콘이 자동으로 맞게 나옵니다.

출처: [st.chat_message – Streamlit Docs](https://docs.streamlit.io/develop/api-reference/chat/st.chat_message)

### 실습 3. st.chat_input 입력창

```python
import streamlit as st

st.title("채팅 입력창")

prompt = st.chat_input("메시지를 입력하세요")

st.write("prompt 값:", prompt)

if prompt:
    with st.chat_message("user"):
        st.write(prompt)
```

예상 결과:

```text
처음:        prompt 값: None            ← 입력창은 화면 맨 아래에 있음

안녕 전송:   prompt 값: 안녕
             [사용자 아이콘] 안녕

비용 전송:   prompt 값: 비용             ← 이전 '안녕'은 사라지고 새 값만 보임
             [사용자 아이콘] 비용
```

`st.chat_input`은 보낸 순간의 실행에서만 값을 돌려주고 평소에는 `None`입니다. `Enter`를 칠 때마다 코드가 다시 실행되고 그 실행의 `prompt`는 새로 보낸 글자 하나뿐이라, 이전 질문은 쌓아 두지 않으면 사라집니다.

### 실습 4. 입력 → 답변 → 말풍선 연결

```python
import streamlit as st
from chatbot import get_answer

st.title("AI Chat Studio Python")

prompt = st.chat_input("메시지를 입력하세요")

if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            st.write(answer)
```

예상 결과:

```text
안녕 전송:
[사용자 아이콘] 안녕
[AI 아이콘]    안녕하세요! 무엇을 도와드릴까요?

토큰이 뭐야? 전송:
[사용자 아이콘] 토큰이 뭐야?
[AI 아이콘]    Token은 AI가 글을 나누는 작은 조각이에요.
(안녕 대화는 사라짐)

날씨 전송:
[사용자 아이콘] 날씨
[AI 아이콘]    아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다!
```

`날씨`는 규칙표에 없어서 기본 답변이 나옵니다. 이전 대화가 사라지는 이유는 쌓아 둔 저장 공간이 없었기 때문이며, 다음 실습에서 해결합니다.

### 실습 5. 쌓인 대화 전체를 말풍선으로 다시 그리기

```python
import streamlit as st
from chatbot import get_answer, add_message

st.title("AI Chat Studio Python")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

prompt = st.chat_input("메시지를 입력하세요")

if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)
        add_message(st.session_state["messages"], "user", question)
        add_message(st.session_state["messages"], "assistant", answer)

for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])
```

`안녕`, `비용`, `날씨`를 차례로 보낸 결과:

```text
[사용자 아이콘] 안녕
[AI 아이콘]    안녕하세요! 무엇을 도와드릴까요?
[사용자 아이콘] 비용
[AI 아이콘]    비용은 입력 Token과 출력 Token의 양으로 계산돼요.
[사용자 아이콘] 날씨
[AI 아이콘]    아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다!
```

말풍선은 모두 6개입니다. `F5`(새로고침)를 누르면 새 세션이라 대화가 모두 사라집니다. 저장된 `role` 값이 `"user"`, `"assistant"`로 `st.chat_message()`가 받는 이름과 같아서 `message["role"]`을 그대로 넘길 수 있습니다. 새 질문 처리를 `for`보다 **위**에 두어서, 질문을 보낸 그 실행에서 새 말풍선까지 한 번에 그려집니다.

### 질문과 답변

**Q. 파이썬은 코드의 순서가 중요한가? 예를 들어 아래 코드가 위에 있어도 되는가?**

```python
for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])
```

**A.** 네, 중요합니다. 파이썬(그리고 Streamlit)은 코드를 **위에서 아래로 한 줄씩** 실행합니다.

1. **쓰기 전에 만들어야 하는 경우 (오류):**

```python
print(name)        # 아직 name이 없음 → NameError
name = "홍길동"
```

2. **오류는 안 나지만 결과가 달라지는 경우:** `for` 문을 새 대화를 쌓는 코드보다 위에 두면, 질문을 보낸 실행에서 맨 위 `for`가 먼저 실행될 때 `messages`에 새 대화가 아직 없습니다. 그 뒤에 `add_message`로 대화를 쌓지만 다시 그리는 코드가 없어서, 방금 보낸 질문과 답변이 화면에 **한 번 늦게** 나타납니다.

| 순서 | 실행되는 일                                     | `messages` 안의 대화       |
| ---- | ----------------------------------------------- | -------------------------- |
| 1    | 맨 위 `for`가 실행됨 → 그릴 대화가 아직 없음    | 0개                        |
| 2    | `if prompt:` 안에서 `add_message`로 대화를 쌓음 | 2개                        |
| 3    | 코드가 끝남 (다시 그리는 코드가 없음)           | 2개 (하지만 화면에는 없음) |

그래서 **쌓는 코드를 먼저, 그리는 `for`를 나중에** 둡니다. (`for`를 위에 두고 새 대화를 `if prompt:` 안에서 직접 한 번 더 그리는 방법도 있지만, 말풍선 그리는 코드가 두 곳이 되어 복잡해집니다.)

화면에 보이는 위치도 코드 순서를 따릅니다. 위에 쓴 `st.write`가 위에 나옵니다. 단, `st.chat_input`은 코드 위치와 상관없이 화면 맨 아래에 고정됩니다.

### 실습 6. 사이드바에 대화 정보와 기록 지우기

```python
import streamlit as st
from chatbot import get_answer, add_message

st.title("AI Chat Studio Python")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

prompt = st.chat_input("메시지를 입력하세요")

if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)
        add_message(st.session_state["messages"], "user", question)
        add_message(st.session_state["messages"], "assistant", answer)

with st.sidebar:
    st.header("대화 정보")

    if st.button("대화 기록 지우기"):
        st.session_state["messages"] = []

    st.write("메시지 개수:", len(st.session_state["messages"]))
    st.caption("새로고침(F5)하면 대화가 사라집니다.")

for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])
```

예상 결과:

```text
처음:           [사이드바] 대화 정보 / [대화 기록 지우기] / 메시지 개수: 0 / 새로고침(F5)하면 대화가 사라집니다.
안녕 전송:      [사이드바] 메시지 개수: 2
비용 전송:      [사이드바] 메시지 개수: 4
기록 지우기:    [사이드바] 메시지 개수: 0   (본문 대화도 사라짐)
```

화면이 좁으면 사이드바가 접혀 있으니, 왼쪽 위 화살표로 엽니다. 사이드바 블록은 새 대화를 쌓는 코드 **아래**에 두어서 방금 쌓은 대화까지 반영된 최신 개수를 보여 줍니다. 그리고 대화를 그리는 `for` **위**에 두어서 지우기를 누른 그 실행에서 본문이 바로 비어 보입니다.

### 실습 7. 누적 비용과 개수를 숫자 카드로 표시

```python
import streamlit as st
from chatbot import get_answer, add_message, calculate_cost

st.title("AI Chat Studio Python")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "total_cost" not in st.session_state:
    st.session_state["total_cost"] = 0

prompt = st.chat_input("메시지를 입력하세요")

if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)
        cost = calculate_cost(len(question), len(answer))

        add_message(st.session_state["messages"], "user", question)
        add_message(st.session_state["messages"], "assistant", answer)
        st.session_state["total_cost"] = st.session_state["total_cost"] + cost

with st.sidebar:
    st.header("대화 정보")

    if st.button("대화 기록 지우기"):
        st.session_state["messages"] = []
        st.session_state["total_cost"] = 0

    st.caption("새로고침(F5)하면 대화가 사라집니다.")

col1, col2 = st.columns(2)
col1.metric("메시지 개수", len(st.session_state["messages"]))
col2.metric("누적 비용", f"${st.session_state['total_cost']:.8f}")

for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])
```

예상 결과:

```text
처음:        메시지 개수 0     누적 비용 $0.00000000
안녕 전송:   메시지 개수 2     누적 비용 $0.00000920
비용 전송:   메시지 개수 4     누적 비용 $0.00002590
날씨 전송:   메시지 개수 6     누적 비용 $0.00004560
기록 지우기: 메시지 개수 0     누적 비용 $0.00000000
```

`col1, col2 = st.columns(2)`는 화면을 가로 두 칸으로 나누고, 그 두 칸을 왼쪽부터 `col1`, `col2`에 한 번에 받습니다. `col1.metric(...)`은 첫째 칸 안에 숫자 카드를 놓는다는 뜻입니다. 비용은 글자 수로 계산한 **예시 값**이며, 실제 Token 비용은 브랜치 15~16에서 다룹니다.

### 실습 8. 화면 정리 (최종 코드)

아래가 이 브랜치의 **최종 `streamlit_app.py` 전체 코드**입니다.

```python
import streamlit as st
from chatbot import get_answer, add_message, calculate_cost

st.set_page_config(page_title="AI Chat Studio", page_icon="💬")

st.title("AI Chat Studio Python")
st.caption("규칙표로 답하는 연습용 챗봇입니다. 곧 진짜 Claude와 연결됩니다.")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "total_cost" not in st.session_state:
    st.session_state["total_cost"] = 0

prompt = st.chat_input("메시지를 입력하세요")

if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)
        cost = calculate_cost(len(question), len(answer))

        add_message(st.session_state["messages"], "user", question)
        add_message(st.session_state["messages"], "assistant", answer)
        st.session_state["total_cost"] = st.session_state["total_cost"] + cost

with st.sidebar:
    st.header("대화 정보")

    if st.button("대화 기록 지우기"):
        st.session_state["messages"] = []
        st.session_state["total_cost"] = 0

    st.caption("새로고침(F5)하면 대화가 사라집니다.")

col1, col2 = st.columns(2)
col1.metric("메시지 개수", len(st.session_state["messages"]))
col2.metric("누적 비용", f"${st.session_state['total_cost']:.8f}")

if len(st.session_state["messages"]) == 0:
    st.info("아래 입력창에 메시지를 입력해 대화를 시작해 보세요.")

for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])
```

예상 결과:

```text
브라우저 탭 제목: AI Chat Studio

처음:
AI Chat Studio Python
규칙표로 답하는 연습용 챗봇입니다. 곧 진짜 Claude와 연결됩니다.
메시지 개수 0      누적 비용 $0.00000000
[안내] 아래 입력창에 메시지를 입력해 대화를 시작해 보세요.

안녕 전송:
메시지 개수 2      누적 비용 $0.00000920
사용자: 안녕
AI: 안녕하세요! 무엇을 도와드릴까요?
(안내 상자는 사라짐)

기록 지우기:
메시지 개수 0      누적 비용 $0.00000000
[안내] 아래 입력창에 메시지를 입력해 대화를 시작해 보세요.
```

`st.set_page_config`는 다른 `st.` 명령보다 **먼저** 와야 합니다. 어기면 `StreamlitAPIException` 오류가 납니다. `chatbot.py`는 이번 브랜치에서도 한 줄도 고치지 않았습니다.

### 자주 발생하는 오류

| 증상                                                                                         | 원인과 해결                                                                                                         |
| -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| `StreamlitAPIException: set_page_config() ... must be called as the first Streamlit command` | `st.set_page_config`가 다른 `st.` 명령보다 아래에 있거나 두 번 쓰였습니다. `import` 바로 아래 맨 처음으로 옮깁니다. |
| `KeyError: 'messages'` / `'total_cost'`                                                      | `if "키" not in st.session_state:` 초기화 블록이 빠졌거나 맨 위가 아닌 곳에 있습니다.                               |
| 새 질문이 한 박자 늦게 나타남                                                                | 처리 코드(`if prompt:`)가 대화를 그리는 `for`보다 **아래**에 있습니다. 위로 옮깁니다.                               |
| 숫자 카드·사이드바 개수가 한 박자 늦게 바뀜                                                  | 그 코드가 새 대화를 쌓는 코드보다 **위**에 있습니다. 아래로 옮깁니다.                                               |
| 질문이 두 번씩 보임                                                                          | 처리 코드 안에서 말풍선을 따로 또 그렸습니다. 그리는 곳은 맨 아래 `for` 하나뿐이어야 합니다.                        |
| 사이드바가 안 보임                                                                           | 화면이 좁아 접혀 있을 수 있습니다. 왼쪽 위 화살표를 눌러 엽니다.                                                    |
| `ValueError: not enough values to unpack`                                                    | `st.columns(2)`의 숫자와 받는 변수 개수가 다릅니다. 둘 다 2개여야 합니다.                                           |
| `SyntaxError` (f-문자열 줄)                                                                  | 안쪽은 `st.session_state['total_cost']`처럼 작은따옴표로 씁니다.                                                    |
| `ModuleNotFoundError: No module named 'chatbot'`                                             | 프로젝트 폴더가 아닌 곳에서 실행했습니다. 프로젝트 폴더에서 실행합니다.                                             |
| `IndentationError`                                                                           | `with`, `if/else`, `for` 안쪽 줄의 들여쓰기가 4칸씩 맞는지 확인합니다.                                              |
| `F5` 후 대화가 사라짐                                                                        | 오류가 아닙니다. 새 세션이라 서버 메모리의 저장 공간이 비워집니다.                                                  |

### 확인 문제

**문제 1.** AI 말풍선을 만들 때 `st.chat_message()`에 넘기는 이름은 무엇입니까?

<details>
<summary>정답 보기</summary>

`"assistant"` (또는 `"ai"`) 입니다. 사용자 말풍선은 `"user"` (또는 `"human"`) 입니다.

</details>

**문제 2.** 입력창에서 아무것도 보내지 않은 처음 화면에서 `prompt = st.chat_input("...")`의 `prompt` 값은 무엇입니까?

<details>
<summary>정답 보기</summary>

`None` 입니다. 글자를 보낸 순간의 실행에서만 입력한 글자가 들어옵니다.

</details>

**문제 3.** `if prompt:`는 `prompt`가 어떤 값일 때 참입니까?

<details>
<summary>정답 보기</summary>

내용이 있는 글자일 때 참입니다. `None`이나 빈 글자 `""`이면 거짓입니다.

</details>

**문제 4.** 대화를 그리는 `for` 문을 새 대화를 쌓는 코드보다 **위**에 두면 어떤 일이 생깁니까?

<details>
<summary>정답 보기</summary>

방금 보낸 질문과 답변이 화면에 한 번 늦게 나타납니다. `for`가 실행되는 시점에는 새 대화가 아직 `messages`에 쌓이기 전이기 때문입니다.

</details>

**문제 5.** `st.set_page_config(...)`를 다른 `st.` 명령보다 아래에 쓰면 어떻게 됩니까?

<details>
<summary>정답 보기</summary>

`StreamlitAPIException` 오류가 나고 앱이 멈춥니다. `st.set_page_config`는 첫 번째 Streamlit 명령이어야 합니다.

</details>

**문제 6.** `col1, col2 = st.columns(2)`는 무엇을 하는 코드입니까?

<details>
<summary>정답 보기</summary>

화면을 가로 두 칸으로 나누고, 그 두 칸을 왼쪽부터 `col1`, `col2`에 한 번에 받는 코드입니다.

</details>

### 핵심 정리

- `st.chat_message(이름)`은 말풍선, `st.chat_input(안내)`는 화면 아래 고정 입력창입니다. 입력창은 보낸 순간에만 글자를 돌려주고 평소에는 `None`입니다.
- 저장된 `role` 값이 말풍선 이름과 같아서, `st.chat_message(message["role"])`로 쌓인 대화를 그대로 다시 그릴 수 있습니다.
- 파이썬은 **위에서 아래로** 실행됩니다. 새 대화를 **쌓는 코드 → 숫자·사이드바 → 그리는 `for`** 순서로 두어야 화면이 한 박자 늦지 않습니다.
- `st.sidebar`, `st.columns`, `st.metric`, `st.info`, `st.caption`으로 화면을 정리합니다.
- `st.set_page_config`는 첫 번째 Streamlit 명령이어야 합니다.
- 대화는 아직 서버 메모리(`session_state`)에만 있어서 새로고침하면 사라집니다. 규칙표 답변은 곧 진짜 Claude로 바뀝니다.
- `chatbot.py`(두뇌)는 터미널과 웹 화면이 함께 쓰며, 브랜치 12~14에서 한 줄도 고치지 않았습니다.
