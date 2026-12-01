## 13. Session State

> 브랜치: `13` / 학습 시간: 2.5시간

### 목표

- Streamlit이 코드를 매번 다시 실행해도 **값이 사라지지 않는 저장 공간**(`st.session_state`)을 배웁니다.
- 처음 한 번만 값을 만드는 패턴(`if "키" not in st.session_state:`)을 익힙니다.
- 리스트(`messages`)와 누적 비용(`total_cost`)을 저장 공간에 넣어 **대화 기록이 쌓이는 웹 챗봇 화면**을 만듭니다.
- `st.session_state`의 한계(새로고침하면 사라짐)를 직접 확인합니다.

### 핵심 개념

| 개념                 | 설명                                                                                                                           |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `st.session_state`   | Streamlit이 브라우저 탭(접속)마다 따로 보관해 주는 저장 공간입니다. 코드가 다시 실행되어도 값이 남습니다. 딕셔너리처럼 씁니다. |
| 저장·읽기            | `st.session_state["키"] = 값` / `st.session_state["키"]`                                                                       |
| `.get("키", 기본값)` | 키가 없으면 오류 대신 기본값을 돌려줍니다.                                                                                     |
| `not in`             | `in`의 반대입니다. 딕셔너리에서는 키가 **없는지** 검사합니다.                                                                  |
| 처음 한 번만 만들기  | `if "키" not in st.session_state:` 안에서 초기값을 만듭니다.                                                                   |
| 리스트 저장          | 빈 리스트를 저장 공간에 두고 `append`나 `add_message`로 쌓습니다. 같은 리스트가 유지됩니다.                                    |
| 실행 순서            | 코드는 위에서 아래로 실행됩니다. 지우기 처리는 화면을 그리는 `for`보다 위에 둡니다.                                            |
| 한계                 | 서버 메모리에 저장되므로 새로고침(`F5`)이나 서버 종료(`Ctrl+C`)를 하면 사라집니다. 탭마다 따로입니다.                          |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 13
git branch
```

예상 결과:

```text
On branch 12
nothing to commit, working tree clean
Switched to a new branch '13'
  01
  ...
  12
* 13
  main
```

### 실습 2. session_state로 숫자 기억하기

`streamlit_app.py`를 아래 코드로 바꿉니다. (12번 브랜치의 챗봇 화면은 Git에 남아 있고, 이번 브랜치에서 다시 완성합니다.)

```python
import streamlit as st

st.title("session_state 첫걸음")

if st.button("1 늘리기"):
    st.session_state["count"] = st.session_state.get("count", 0) + 1

st.write("count 값:", st.session_state.get("count", 0))
```

실행:

```bash
streamlit run streamlit_app.py
```

예상 결과:

```text
처음:        count 값: 0
1번 클릭:    count 값: 1
2번 클릭:    count 값: 2
3번 클릭:    count 값: 3
```

12번 브랜치에서는 몇 번을 눌러도 `1`이었지만, 이제는 저장 공간의 값이 남아서 `3`까지 늘어납니다.

### 질문과 답변

**Q. 이건 session에 저장되는가? localStorage에 저장되는가?**

**A. 둘 다 아닙니다.** `st.session_state`는 브라우저가 아니라 **Streamlit을 실행 중인 서버의 메모리**(지금은 내 컴퓨터 터미널에서 돌아가는 Python 프로세스)에 저장됩니다.

| 구분                | `st.session_state`                     | 브라우저 `localStorage`    |
| ------------------- | -------------------------------------- | -------------------------- |
| 저장 위치           | 서버 메모리                            | 브라우저 안                |
| 범위                | 브라우저 탭 하나의 접속(세션)마다 따로 | 같은 브라우저, 같은 사이트 |
| 새로고침(F5)        | 사라집니다 (새 세션이 시작됨)          | 남아 있습니다              |
| 서버 종료(`Ctrl+C`) | 사라집니다                             | 남아 있습니다              |

여기서 "session"은 Streamlit이 말하는 세션, 즉 브라우저 탭이 서버와 연결된 한 번의 접속을 뜻합니다. 로그인 쿠키 같은 것이 아닙니다. 새로고침해도 남는 영구 저장은 브랜치 29~30의 Supabase 데이터베이스에서 다룹니다.

### 실습 3. 처음 한 번만 값 만들기 (`not in`)

```python
import streamlit as st

st.title("처음 한 번만 만들기")

if "count" not in st.session_state:
    st.session_state["count"] = 0
    st.write("(처음 실행이라 count를 0으로 만들었어요)")

if st.button("1 늘리기"):
    st.session_state["count"] = st.session_state["count"] + 1

st.write("count 값:", st.session_state["count"])
```

예상 결과:

```text
처음:           (처음 실행이라 count를 0으로 만들었어요)
                count 값: 0

2번 클릭:       count 값: 2          ← 안내 문장은 사라지고 숫자는 유지

F5(새로고침):   (처음 실행이라 count를 0으로 만들었어요)    ← 새 세션이라 다시 나타남
                count 값: 0
```

안내 문장이 사라진 이유는, 그 실행에서는 `"count"`가 이미 저장 공간에 있어서 `not in`이 거짓이 되었기 때문입니다.

### 실습 4. 리스트를 session_state에 저장하기

```python
import streamlit as st

st.title("리스트 저장하기")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

text = st.text_input("메모를 입력하세요")

if st.button("추가"):
    st.session_state["messages"].append(text)

st.write("저장된 메모 개수:", len(st.session_state["messages"]))

for memo in st.session_state["messages"]:
    st.write("-", memo)
```

`사과`, `바나나`, `포도`를 차례로 추가한 뒤, 입력칸은 그대로 두고 **추가**를 한 번 더 누른 결과:

```text
저장된 메모 개수: 4
- 사과
- 바나나
- 포도
- 포도          ← 입력칸에 남은 같은 글자가 한 번 더 추가됨
```

### 실습 5. 질문·답변을 쌓아 대화 기록으로 보여 주기

```python
import streamlit as st
from chatbot import get_answer, add_message

st.title("AI Chat Studio Python")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

question = st.text_input("AI에게 물어볼 말을 입력하세요")

if st.button("보내기"):
    question = question.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)
        add_message(st.session_state["messages"], "user", question)
        add_message(st.session_state["messages"], "assistant", answer)

st.divider()
st.subheader("대화 기록")
st.write("메시지 개수:", len(st.session_state["messages"]))

for message in st.session_state["messages"]:
    if message["role"] == "user":
        st.write("사용자:", message["content"])
    else:
        st.write("AI:", message["content"])
```

예상 결과:

```text
안녕 → 보내기:
메시지 개수: 2
사용자: 안녕
AI: 안녕하세요! 무엇을 도와드릴까요?

토큰이 뭐야? → 보내기:
메시지 개수: 4
사용자: 안녕
AI: 안녕하세요! 무엇을 도와드릴까요?
사용자: 토큰이 뭐야?
AI: Token은 AI가 글을 나누는 작은 조각이에요.

입력칸을 비운 채 보내기:
질문이 비어 있어요. 다시 입력해 주세요.
메시지 개수: 4                      ← 늘어나지 않음
```

질문 하나에 `user`와 `assistant` 메시지가 2개씩 쌓입니다. `add_message`는 넘겨받은 **같은 리스트**에 메시지를 더하므로, 저장 공간에 다시 `=`로 넣지 않아도 됩니다. `chatbot.py`는 한 줄도 고치지 않았습니다.

### 실습 6. 기록 지우기 버튼과 빈 기록 안내

5번 코드에 지우기 버튼과 안내 문장을 추가합니다. 지우기 버튼 처리는 대화 기록을 보여 주는 `for`보다 **위**에 둡니다.

```python
import streamlit as st
from chatbot import get_answer, add_message

st.title("AI Chat Studio Python")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

question = st.text_input("AI에게 물어볼 말을 입력하세요")

if st.button("보내기"):
    question = question.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)
        add_message(st.session_state["messages"], "user", question)
        add_message(st.session_state["messages"], "assistant", answer)

if st.button("대화 기록 지우기"):
    st.session_state["messages"] = []
    st.write("대화 기록을 모두 지웠습니다.")

st.divider()
st.subheader("대화 기록")
st.write("메시지 개수:", len(st.session_state["messages"]))

if len(st.session_state["messages"]) == 0:
    st.write("아직 대화가 없어요. 위에서 질문을 보내 보세요.")
else:
    for message in st.session_state["messages"]:
        if message["role"] == "user":
            st.write("사용자:", message["content"])
        else:
            st.write("AI:", message["content"])
```

예상 결과:

```text
처음:                메시지 개수: 0
                     아직 대화가 없어요. 위에서 질문을 보내 보세요.

안녕, 비용 전송:     메시지 개수: 4
                     사용자: 안녕
                     AI: 안녕하세요! 무엇을 도와드릴까요?
                     사용자: 비용
                     AI: 비용은 입력 Token과 출력 Token의 양으로 계산돼요.

기록 지우기 클릭:    대화 기록을 모두 지웠습니다.
                     메시지 개수: 0
                     아직 대화가 없어요. 위에서 질문을 보내 보세요.
```

`st.session_state["messages"] = []`는 저장된 리스트를 **새 빈 리스트로 교체**합니다. 지우기 코드를 `for` 아래에 두면, 버튼을 누른 실행에서 이전 기록이 한 번 더 보인 뒤에 비워집니다.

### 실습 7. 누적 비용 기억하기 (최종 코드)

아래가 이 브랜치의 **최종 `streamlit_app.py` 전체 코드**입니다.

```python
import streamlit as st
from chatbot import get_answer, add_message, calculate_cost

st.title("AI Chat Studio Python")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "total_cost" not in st.session_state:
    st.session_state["total_cost"] = 0

question = st.text_input("AI에게 물어볼 말을 입력하세요")

if st.button("보내기"):
    question = question.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)
        cost = calculate_cost(len(question), len(answer))

        add_message(st.session_state["messages"], "user", question)
        add_message(st.session_state["messages"], "assistant", answer)
        st.session_state["total_cost"] = st.session_state["total_cost"] + cost

        st.write(f"이번 비용: ${cost:.8f}")

if st.button("대화 기록 지우기"):
    st.session_state["messages"] = []
    st.session_state["total_cost"] = 0
    st.write("대화 기록을 모두 지웠습니다.")

st.divider()
st.subheader("대화 기록")
st.write("메시지 개수:", len(st.session_state["messages"]))
st.write(f"누적 비용: ${st.session_state['total_cost']:.8f}")

if len(st.session_state["messages"]) == 0:
    st.write("아직 대화가 없어요. 위에서 질문을 보내 보세요.")
else:
    for message in st.session_state["messages"]:
        if message["role"] == "user":
            st.write("사용자:", message["content"])
        else:
            st.write("AI:", message["content"])
```

예상 결과:

```text
안녕 → 보내기:
이번 비용: $0.00000920
메시지 개수: 2
누적 비용: $0.00000920

비용 → 보내기:
이번 비용: $0.00001670
메시지 개수: 4
누적 비용: $0.00002590          ← 0.00000920 + 0.00001670

대화 기록 지우기:
대화 기록을 모두 지웠습니다.
메시지 개수: 0
누적 비용: $0.00000000
```

`cost`는 이번 실행에서만 쓰는 일반 변수이고, 다음 실행에서도 이어서 더해야 하는 `total_cost`만 저장 공간에 둡니다. 비용은 글자 수로 계산한 예시 값이며, 실제 Token 비용은 브랜치 15~16에서 다룹니다.

### 실습 8. session_state의 한계 확인

코드는 바꾸지 않고 실습 7 코드 그대로 확인합니다.

```text
1) 안녕, 비용을 보내 메시지 개수 4 만들기
2) 브라우저 F5(새로고침)      → 메시지 개수: 0, 누적 비용: $0.00000000
3) 새 탭에서 http://localhost:8501 접속 → 탭마다 따로 비어 있음
```

새로고침은 서버에 새로 접속하는 것이라 새 세션이 시작되고, 이전 세션의 저장 공간은 이어지지 않습니다. 탭마다 세션이 따로이므로 두 탭의 대화는 서로 보이지 않습니다. 이것은 오류가 아니라 설계된 동작입니다.

### 자주 발생하는 오류

| 증상                                                | 원인과 해결                                                                               |
| --------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| `KeyError: 'count'` / `'messages'` / `'total_cost'` | `if "키" not in st.session_state:` 초기화 블록이 빠졌거나 **맨 위**가 아닌 곳에 있습니다. |
| 기록이 계속 한 쌍만 보임                            | `add_message`가 한 줄만 있거나, 보여 주는 `for`가 `if st.button` 안쪽에 들어가 있습니다.  |
| 지우기를 눌러도 이전 기록이 한 번 더 보임           | 지우기 블록이 `for` 문보다 아래에 있습니다. 위로 옮깁니다.                                |
| 누적 비용이 이번 비용과 같음                        | `st.session_state["total_cost"] = ...` 저장 줄이 빠졌습니다.                              |
| `SyntaxError` (f-문자열 줄)                         | `st.session_state['total_cost']`처럼 안쪽은 작은따옴표를 씁니다.                          |
| `ModuleNotFoundError: No module named 'chatbot'`    | 프로젝트 폴더가 아닌 곳에서 실행했습니다. 프로젝트 폴더에서 실행합니다.                   |
| `F5` 후 대화가 사라짐                               | 오류가 아닙니다. 새 세션이라 서버 메모리의 저장 공간이 비워집니다.                        |
| `IndentationError`                                  | `if/else`, `for` 안쪽 줄의 들여쓰기가 4칸씩 맞는지 확인합니다.                            |

### 확인 문제

**문제 1.** 아래 코드에서 버튼을 3번 누르면 마지막에 보이는 `count`는 얼마입니까?

```python
if "count" not in st.session_state:
    st.session_state["count"] = 0

if st.button("1 늘리기"):
    st.session_state["count"] = st.session_state["count"] + 1

st.write(st.session_state["count"])
```

<details>
<summary>정답 보기</summary>

`3` 입니다. 초기화는 처음 한 번만 실행되고, 저장 공간의 값은 코드가 다시 실행되어도 남아 있기 때문입니다.

</details>

**문제 2.** `"a" not in {"a": 1}` 의 결과는 무엇입니까?

<details>
<summary>정답 보기</summary>

`False` 입니다. 키 `"a"`가 있으므로 `in`은 `True`이고, `not in`은 그 반대인 `False`입니다.

</details>

**문제 3.** 브라우저에서 `F5`를 누르면 `st.session_state`의 값이 사라지는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

`st.session_state`는 서버 메모리의 세션에 저장되는데, 새로고침은 서버에 새로 접속하는 것이라 새 세션이 시작되고 이전 세션의 저장 공간은 이어지지 않기 때문입니다.

</details>

**문제 4.** 기록 지우기 버튼 처리를 대화 기록을 보여 주는 `for` 문보다 **위**에 두는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

코드는 위에서 아래로 실행되므로, 먼저 기록을 비운 뒤에 화면을 그려야 버튼을 누른 그 실행에서 바로 빈 화면이 보이기 때문입니다.

</details>

**문제 5.** 같은 주소를 두 개의 탭으로 열고 한 탭에서 대화하면, 다른 탭에도 그 대화가 보입니까?

<details>
<summary>정답 보기</summary>

보이지 않습니다. `st.session_state`는 탭(접속)마다 따로 보관됩니다.

</details>

### 핵심 정리

- `st.session_state`는 코드가 다시 실행되어도 남는 저장 공간이며, 딕셔너리처럼 씁니다.
- 처음 한 번만 만들 값은 `if "키" not in st.session_state:` 안에서 초기화합니다.
- 리스트(`messages`)와 누적값(`total_cost`)을 저장 공간에 넣으면 대화 기록과 누적 비용이 이어집니다.
- 코드는 위에서 아래로 실행되므로, 값을 바꾸는 처리는 그 값을 보여 주는 코드보다 위에 둡니다.
- `st.session_state`는 서버 메모리에 있어서 새로고침이나 서버 종료 시 사라지고, 탭마다 따로입니다. 영구 저장은 데이터베이스(브랜치 27~30)에서 다룹니다.
- `chatbot.py`(두뇌)는 터미널과 웹 화면이 함께 쓰며, 이번 브랜치에서도 고치지 않았습니다.
