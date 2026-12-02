## 21. write_stream

> 브랜치: `21` / 학습 시간: 2시간

### 목표

- 브랜치 20에서 만든 Generator를 웹 화면의 채팅 말풍선에 `st.write_stream`으로 흘려보냅니다.
- `st.write_stream`이 스트리밍이 끝난 뒤 **전체 글을 돌려주는** 것을 이용해 대화 기록에 저장합니다.
- 스트리밍 응답의 Token과 비용을 웹 화면의 누적 값에 더합니다.
- 스트리밍 도중 오류가 나도 웹 화면이 죽지 않도록 처리합니다.
- 새 말풍선이 지난 대화 **아래**에 나타나도록 코드의 순서를 설계합니다.

### 핵심 개념

| 개념                           | 설명                                                                                                                                                                          |
| ------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `st.write_stream(Generator)`   | Generator가 `yield`로 내보내는 글 조각을 타자 치는 효과로 화면에 그려 줍니다. 브랜치 20에서 터미널에서 직접 하던 `print(piece, end="", flush=True)`를 Streamlit이 대신합니다. |
| 돌려받는 값                    | 스트리밍이 끝나면 지금까지 흘려보낸 **전체 글**을 돌려줍니다. 직접 `full_text = full_text + piece`로 모을 필요가 없습니다.                                                    |
| `st.chat_message("assistant")` | 말풍선을 그립니다. `with`와 함께 씁니다. (`st.chat_input`은 입력창이며 `with`에 쓸 수 없습니다.)                                                                              |
| 코드의 순서                    | 새 말풍선은 **처리하는 코드의 자리**에 그려집니다. 지난 대화를 먼저 그리고 그 아래에서 새 질문을 처리해야 새 말풍선이 아래에 나타납니다.                                      |
| `st.rerun()`                   | 스크립트를 처음부터 즉시 다시 실행합니다. 기록을 비운 직후 화면을 새로 그릴 때 씁니다.                                                                                        |
| 사이드바에 숫자 두기           | 사이드바는 코드 순서와 상관없이 항상 옆에 보이므로, 처리가 끝난 뒤 값을 보여 줄 수 있습니다.                                                                                  |
| `usage` 딕셔너리               | 빈 딕셔너리를 `ask_claude_stream(..., usage=usage)`로 넘기면, 스트리밍이 끝난 뒤 함수가 Token 수를 채워 줍니다. (브랜치 20)                                                   |
| 스트리밍 오류 처리             | 오류는 Generator를 꺼내는 순간(`st.write_stream` 안)에 터지므로 `try`/`except`가 `st.write_stream`을 포함해서 감싸야 합니다.                                                  |
| `if` / `elif` / `else`         | 조건이 여러 갈래일 때 이어 씁니다. 앞의 조건이 아닐 때만 다음 조건을 검사합니다.                                                                                              |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 21
git branch
```

예상 결과:

```text
On branch 20
nothing to commit, working tree clean
Switched to a new branch '21'
  01
  ...
  20
* 21
  main
```

### 실습 2. st.write_stream 익히기 (Claude 없이)

프로젝트 최상위 폴더에 `stream_demo.py`를 만듭니다. 가짜 Generator로 `st.write_stream`의 동작만 먼저 확인합니다.

```python
# st.write_stream 연습 (Claude 없이 가짜 Generator 사용)

import time
import streamlit as st


def type_out(text):
    for character in text:
        time.sleep(0.03)
        yield character


st.title("write_stream 연습")

if st.button("흘려보내기"):
    with st.chat_message("assistant"):
        result = st.write_stream(type_out("안녕하세요! 글자가 하나씩 흘러나오는 말풍선이에요."))

    st.write("돌려받은 글:", result)
    st.write("글자 수:", len(result))
```

```bash
streamlit run stream_demo.py
```

**흘려보내기** 버튼을 누릅니다.

예상 결과:

- 로봇 아이콘 말풍선 안에 글자가 하나씩 나타납니다.
- 끝나면 `돌려받은 글: 안녕하세요! 글자가 하나씩 흘러나오는 말풍선이에요.`와 `글자 수: 28`이 나타납니다.
- 다른 곳을 눌러 화면이 다시 실행되면 이 결과는 사라지고 버튼만 남습니다. 버튼은 누른 순간의 실행에서만 `True`이기 때문입니다.

`st.write_stream`은 Generator가 내보내는 글을 그리는 동시에, 끝나면 전체 글을 돌려줍니다. 그 글을 대화 기록에 저장하면 됩니다.

**오류 사례:** `with st.chat_message("assistant"):`를 `with st.chat_input("assistant"):`로 잘못 쓰면 아래 오류가 납니다.

```text
TypeError: 'NoneType' object does not support the context manager protocol
```

`st.chat_input`은 입력창을 그리고 입력된 글(입력이 없으면 `None`)을 돌려주는 함수라 `with`에 쓸 수 없습니다. 말풍선은 `st.chat_message`입니다.

### 실습 3. 웹 챗봇에 스트리밍 연결 (코드 순서 바꾸기)

`streamlit_app.py`의 뼈대를 바꿉니다. **지난 대화를 먼저 그리고, 그 아래에서 새 질문을 처리합니다.** 새 말풍선은 처리하는 코드의 자리에 그려지므로, 처리 코드가 지난 대화보다 위에 있으면 새 말풍선이 맨 위에 나타납니다. (브랜치 14·18에서는 처리 후에 지난 대화를 그렸으므로 순서가 반대였습니다.)

```python
# 1. 사이드바 설정 (성격, 이름, 자료)

# 2. 지난 대화를 먼저 그립니다.
for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

prompt = st.chat_input("메시지를 입력하세요")

# 3. 새 질문은 지난 대화 아래에서 처리합니다.
if prompt:
    ...

# 4. 사이드바 대화 정보 (처리 후의 값을 보여 줌)
```

새 질문을 처리할 때는 말풍선을 직접 그립니다. 사용자 말풍선은 `st.write(question)`, Claude 말풍선은 `st.write_stream(...)`으로 그리고, 돌려받은 전체 글을 대화 기록에 저장합니다.

```python
        add_message(st.session_state["messages"], "user", question)

        with st.chat_message("user"):
            st.write(question)

        system_prompt = build_system_prompt(
            personas[persona_name], user_name.strip(), reference.strip()
        )

        with st.chat_message("assistant"):
            answer = st.write_stream(
                ask_claude_stream(client, st.session_state["messages"], system_prompt)
            )

        add_message(st.session_state["messages"], "assistant", answer)
```

지난 대화를 그린 **뒤에** `대화 기록 지우기` 버튼을 처리하므로, 기록을 비운 직후 `st.rerun()`으로 화면을 처음부터 다시 실행해야 지워진 모습이 바로 보입니다. 메시지 개수와 누적 비용은 사이드바로 옮겼습니다.

```python
    if st.button("대화 기록 지우기"):
        st.session_state["messages"] = []
        st.session_state["total_cost"] = 0
        st.session_state["total_input"] = 0
        st.session_state["total_output"] = 0
        st.rerun()
```

실행 후 `안녕, 내 이름은 지민이야. 두 문장으로 답해 줘.` → `내 이름이 뭐라고 했지?` → **대화 기록 지우기** 순서로 확인합니다.

예상 결과(답은 실행마다 다릅니다):

- 내 말풍선이 지난 대화 **아래**에 나타나고, 그 아래 Claude 말풍선에 답이 글자가 흘러나오듯 나타납니다.
- 두 번째 질문에서 Claude가 `지민`이라고 답하고 `메시지 개수`가 `4`가 됩니다.
- 이 단계에서는 Token과 비용을 아직 더하지 않아 누적 값이 `0`으로 그대로입니다.
- 기록 지우기를 누르면 대화가 바로 사라지고 `메시지 개수`가 `0`이 됩니다.

### 실습 4. 스트리밍 Token과 비용 누적

브랜치 20의 방식 그대로입니다. 빈 딕셔너리 `usage = {}`를 `usage=usage`로 `ask_claude_stream`에 넘기면, `st.write_stream`이 Generator를 끝까지 돌린 뒤 `usage`에 Token 수가 채워집니다. 그 값으로 비용을 계산해 `st.session_state`의 누적 값에 더합니다.

```python
        usage = {}

        with st.chat_message("assistant"):
            answer = st.write_stream(
                ask_claude_stream(
                    client, st.session_state["messages"], system_prompt, usage=usage
                )
            )

        add_message(st.session_state["messages"], "assistant", answer)

        cost = calculate_cost(usage["input_tokens"], usage["output_tokens"])
        st.session_state["total_cost"] = st.session_state["total_cost"] + cost
        st.session_state["total_input"] = st.session_state["total_input"] + usage["input_tokens"]
        st.session_state["total_output"] = st.session_state["total_output"] + usage["output_tokens"]
```

세 질문(`안녕, 내 이름은 지민이야. 한 문장으로 답해 줘.` → `내 취미는 등산이야. 한 문장으로 답해 줘.` → `지금까지 말한 것을 한 문장으로 요약해 줘.`)을 차례로 입력하면 사이드바의 `메시지 개수`가 `2`, `4`, `6`으로 늘고 누적 비용과 누적 Token이 커집니다. 질문마다 입력 Token의 증가폭이 점점 커지는 것은 지난 대화가 매번 다시 전송되기 때문입니다. 숫자는 실행마다 다릅니다.

### 실습 5. 오류 처리 (streamlit_app.py 최종 코드)

스트리밍 오류는 Generator를 꺼내는 순간에 터지므로, `try`/`except`가 `st.write_stream`을 포함해 **말풍선을 그리는 `with` 블록 전체**를 감쌉니다. 결과는 세 갈래입니다.

| 상황                         | 처리                                                        |
| ---------------------------- | ----------------------------------------------------------- |
| 오류가 났다                  | 방금 질문을 `pop()`으로 취소하고 `st.error`로 알립니다.     |
| 오류는 없지만 답이 비어 있다 | 방금 질문을 `pop()`으로 취소하고 `st.warning`으로 알립니다. |
| 정상                         | 답을 대화 기록에 저장하고 Token·비용을 누적합니다.          |

오류가 난 실행에서는 방금 그린 사용자 말풍선(과 도중까지 나온 글)이 화면에 남아 있을 수 있지만 대화 기록에는 들어가지 않으며, 다음에 화면이 다시 실행되면 사라집니다. 아래가 **`streamlit_app.py` 최종 전체 코드**입니다.

```python
import anthropic
import streamlit as st
from chatbot import add_message, calculate_cost, ask_claude_stream, personas, build_system_prompt

st.set_page_config(page_title="AI Chat Studio", page_icon="💬")

client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

st.title("AI Chat Studio Python")
st.caption("Claude와 대화하는 챗봇입니다. 아래 입력창에 메시지를 입력해 대화를 시작해 보세요.")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "total_cost" not in st.session_state:
    st.session_state["total_cost"] = 0

if "total_input" not in st.session_state:
    st.session_state["total_input"] = 0

if "total_output" not in st.session_state:
    st.session_state["total_output"] = 0

with st.sidebar:
    st.header("챗봇 성격")
    persona_name = st.selectbox("성격을 고르세요", list(personas))

    st.header("내 정보와 자료")
    user_name = st.text_input("내 이름 (선택)")
    reference = st.text_area("참고 자료 (선택)", height=150)
    st.caption(f"자료 글자 수: {len(reference)}")

    if len(reference) > 3000:
        st.warning("자료가 길면 질문할 때마다 비용이 커져요. 꼭 필요한 내용만 남겨 주세요.")

# 지난 대화를 먼저 그립니다.
for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

prompt = st.chat_input("메시지를 입력하세요")

# 새 질문은 지난 대화 아래에서 처리합니다.
if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        add_message(st.session_state["messages"], "user", question)

        with st.chat_message("user"):
            st.write(question)

        system_prompt = build_system_prompt(
            personas[persona_name], user_name.strip(), reference.strip()
        )
        usage = {}
        answer = ""
        error_message = ""

        try:
            with st.chat_message("assistant"):
                answer = st.write_stream(
                    ask_claude_stream(
                        client, st.session_state["messages"], system_prompt, usage=usage
                    )
                )
        except anthropic.AuthenticationError:
            error_message = "키가 올바르지 않아요. secrets.toml의 키를 확인해 주세요."
        except anthropic.NotFoundError:
            error_message = "모델 이름을 찾을 수 없어요. 모델 이름을 확인해 주세요."
        except anthropic.BadRequestError as e:
            error_message = f"요청이 잘못되었거나 사용 한도에 도달했어요. ({e.message})"
        except anthropic.APIConnectionError:
            error_message = "서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요."
        except anthropic.APIStatusError as e:
            error_message = f"API 오류가 발생했어요. 상태 코드: {e.status_code}"

        if error_message != "":
            st.session_state["messages"].pop()
            st.error(error_message + " 방금 질문은 취소되었습니다.")
        elif answer == "":
            st.session_state["messages"].pop()
            st.warning("답이 비어 있어요. 방금 질문은 취소되었습니다.")
        else:
            add_message(st.session_state["messages"], "assistant", answer)

            cost = calculate_cost(usage["input_tokens"], usage["output_tokens"])
            st.session_state["total_cost"] = st.session_state["total_cost"] + cost
            st.session_state["total_input"] = st.session_state["total_input"] + usage["input_tokens"]
            st.session_state["total_output"] = st.session_state["total_output"] + usage["output_tokens"]

with st.sidebar:
    st.header("대화 정보")

    if st.button("대화 기록 지우기"):
        st.session_state["messages"] = []
        st.session_state["total_cost"] = 0
        st.session_state["total_input"] = 0
        st.session_state["total_output"] = 0
        st.rerun()

    col1, col2 = st.columns(2)
    col1.metric("메시지 개수", len(st.session_state["messages"]))
    col2.metric("누적 비용", f"${st.session_state['total_cost']:.8f}")

    st.write(f"누적 입력 Token: {st.session_state['total_input']}")
    st.write(f"누적 출력 Token: {st.session_state['total_output']}")
    st.caption("새로고침(F5)하면 대화가 사라집니다.")
```

**일부러 오류 내 보기:** `chatbot.py`의 `ask_claude_stream` 안에서 `model="claude-haiku-5-5"` 두 군데를 `model="claude-haiku-5-5-x"`로 잠깐 바꾸고, **서버를 껐다가 다시 시작**한 뒤 `안녕`을 입력합니다.

예상 결과: 빨간 상자에 아래 문구가 나오고 `메시지 개수`는 늘지 않습니다.

```text
모델 이름을 찾을 수 없어요. 모델 이름을 확인해 주세요. 방금 질문은 취소되었습니다.
```

확인한 뒤 **반드시 두 군데 모두 `model="claude-haiku-5-5"`로 되돌립니다.**

```bash
grep -n "model=" chatbot.py
```

`-x`가 보이는 줄이 없어야 합니다.

### 실습 6. 최종 점검

```bash
python app.py
```

`안녕`을 입력해 규칙표 답변이 나오고 `종료`로 끝나는지 확인합니다. (터미널 챗봇은 이번 브랜치에서 바뀌지 않았고 그대로 동작해야 합니다.)

```bash
streamlit run streamlit_app.py
```

1. 성격 `영어 단어 선생님`을 고르고 `library`를 입력하면 `뜻:` / `예문:` / `번역:` 세 줄 형식으로 글자가 흘러나옵니다.
2. 성격 `간결한 도우미`로 바꾸고 `파이썬은 왜 인기가 많아?`를 입력하면 두 문장 이내로 답하고, 앞 대화가 위에 그대로 쌓여 있습니다.
3. `내 이름`에 `지민`을 입력하고 `내 이름이 뭐야?`를 입력하면 `지민`이라고 답합니다.
4. **대화 기록 지우기**를 누르면 대화가 바로 사라지고 메시지 개수가 `0`이 됩니다.

### 자주 발생하는 오류

| 증상                                                                         | 원인과 해결                                                                                                                        |
| ---------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `TypeError: 'NoneType' object does not support the context manager protocol` | `with st.chat_message(...)`를 `with st.chat_input(...)`으로 잘못 썼습니다. 말풍선은 `chat_message`입니다.                          |
| `ImportError: cannot import name 'ask_claude_stream'`                        | `chatbot.py`에 함수가 없거나 저장하지 않았습니다. (브랜치 20 실습)                                                                 |
| 새 말풍선이 지난 대화보다 **위**에 나타남                                    | 지난 대화를 그리는 `for` 반복이 처리하는 `if prompt:`보다 아래에 있습니다. 위로 올립니다.                                          |
| 같은 대화가 두 번 보임                                                       | 처리 안에서 말풍선을 그린 뒤, 같은 실행에서 지난 대화 그리는 `for`를 한 번 더 돌고 있습니다. `for`는 처리보다 위에 한 번만 둡니다. |
| 기록 지우기를 눌러도 화면이 그대로                                           | 버튼 처리 끝에 `st.rerun()`이 빠졌습니다.                                                                                          |
| `KeyError: 'input_tokens'`                                                   | `usage=usage`를 넘기지 않았거나, 스트리밍이 끝까지 돌지 못했습니다.                                                                |
| 오류가 났는데 `st.error`가 아니라 빨간 Traceback이 뜸                        | `try`가 `st.write_stream`을 포함하지 않았거나, 해당 오류 종류의 `except`가 없습니다.                                               |
| 오류 뒤에도 메시지 개수가 늘어남                                             | `st.session_state["messages"].pop()`이 빠졌습니다.                                                                                 |
| `chatbot.py`를 고쳤는데 반영되지 않음                                        | 서버가 옛 코드를 쓰고 있을 수 있습니다. `Ctrl+C`로 끄고 `streamlit run`을 다시 시작합니다.                                         |
| 인증·모델·한도 오류                                                          | 브랜치 15 오류표를 확인합니다.                                                                                                     |

### 확인 문제

**문제 1.** `st.write_stream(Generator)`은 무엇을 하고 무엇을 돌려줍니까?

<details>
<summary>정답 보기</summary>

Generator가 `yield`로 내보내는 글 조각을 타자 치는 효과로 화면에 그리고, 스트리밍이 끝나면 지금까지 흘려보낸 **전체 글**을 돌려줍니다.

</details>

**문제 2.** 새 질문을 처리하는 `if prompt:` 블록을 지난 대화를 그리는 `for` 반복보다 **아래**에 두는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

새 말풍선은 처리하는 코드의 자리에 그려지므로, 처리 코드가 지난 대화보다 위에 있으면 새 말풍선이 맨 위에 나타나기 때문입니다.

</details>

**문제 3.** 기록 지우기 버튼 처리 끝에 `st.rerun()`을 쓰는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

지난 대화를 그린 뒤에 버튼을 처리하므로, 기록을 비워도 그 실행에서는 이미 지난 대화가 화면에 그려져 있습니다. `st.rerun()`으로 스크립트를 처음부터 다시 실행해야 지워진 모습이 바로 보입니다.

</details>

**문제 4.** 스트리밍에서 `try`/`except`가 `st.write_stream`을 포함해서 감싸야 하는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

Generator 함수는 부르는 순간에는 실행되지 않고 `st.write_stream`이 꺼낼 때 실행되므로, 인증 오류나 모델 이름 오류가 그 안에서 발생하기 때문입니다.

</details>

**문제 5.** 스트리밍 오류로 실패했을 때 `st.session_state["messages"].pop()`을 하는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

방금 넣은 사용자 질문에 대한 답이 없으므로, 그대로 두면 `messages`의 마지막이 답 없는 사용자 메시지로 남아 다음 질문에서 사용자 메시지가 연달아 두 개가 되어 대화 모양이 어긋나기 때문입니다.

</details>

**문제 6.** `with st.chat_message("assistant"):`를 `with st.chat_input("assistant"):`로 잘못 쓰면 어떤 오류가 나고, 왜 납니까?

<details>
<summary>정답 보기</summary>

`TypeError: 'NoneType' object does not support the context manager protocol`이 납니다. `st.chat_input`은 입력창을 그리고 입력된 글(입력이 없으면 `None`)을 돌려주는 함수라 `with`에 쓸 수 없기 때문입니다.

</details>

### 핵심 정리

- `st.write_stream(Generator)`는 글 조각을 말풍선에 흘려보내고, 끝나면 전체 글을 돌려줍니다. 그 글을 대화 기록에 저장합니다.
- 새 말풍선은 처리하는 코드의 자리에 그려지므로 **지난 대화를 먼저 그리고, 그 아래에서 새 질문을 처리**합니다.
- 기록을 비운 직후에는 `st.rerun()`으로 화면을 처음부터 다시 실행합니다. 숫자 표시는 사이드바에 두어 처리 후의 값을 보여 줍니다.
- Token은 `usage` 딕셔너리를 넘겨 받고, 비용은 `calculate_cost`로 구해 누적합니다.
- 스트리밍 오류는 `st.write_stream` 안에서 터지므로 `try`/`except`가 그것을 포함해 감싸고, 실패하면 `pop()`으로 질문을 취소합니다. 빈 답도 대화 기록에 넣지 않습니다.
- `st.chat_message`는 말풍선, `st.chat_input`은 입력창입니다. 둘을 혼동하지 않습니다.
- 다음 브랜치(22)에서는 LangChain을 시작하며, 지금까지 직접 만든 호출 코드를 LangChain의 방식으로 옮겨 봅니다.
