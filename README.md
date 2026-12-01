## 17. Claude를 챗봇 화면에 연결

> 브랜치: `17` / 학습 시간: 2.5시간

### 목표

- 터미널 실습 파일에만 있던 Claude 호출 함수를 챗봇의 두뇌(`chatbot.py`)로 옮깁니다.
- 웹 화면(`streamlit_app.py`)에서 `st.secrets`로 키를 읽어 규칙표 대신 **진짜 Claude가 답하게** 합니다.
- 호출이 실패해도 화면이 죽지 않도록 **오류 처리**를 넣습니다.
- 응답의 `usage`로 **실제 Token과 비용**을 화면에 표시합니다.
- 대화 기록을 지우면 Claude가 지난 대화를 잊는 것을 웹에서 확인합니다.

### 핵심 개념

| 개념                        | 설명                                                                                                                                         |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| 두뇌와 화면의 분리          | `chatbot.py`(두뇌)는 터미널(`app.py`)과 웹(`streamlit_app.py`)이 함께 씁니다. 화면마다 다른 일(키 읽기, 화면 그리기)은 화면 파일이 맡습니다. |
| 함수에 `client` 넘기기      | `ask_claude(client, messages)`처럼 만들어진 `client`를 인자로 받으면, 두뇌 파일이 키를 어떻게 읽는지 몰라도 됩니다.                          |
| `st.secrets`                | `.streamlit/secrets.toml`의 값을 Streamlit이 대신 읽어 줍니다. 터미널의 `tomllib` 코드가 필요 없습니다.                                      |
| 보내는 것은 `messages` 전체 | Claude는 기억하지 못하므로 `st.session_state["messages"]`를 통째로 보냅니다.                                                                 |
| `st.spinner("문구")`        | `with` 블록이 실행되는 동안 기다리는 표시와 문구를 보여 줍니다.                                                                              |
| `st.error("문구")`          | 빨간 오류 상자를 그립니다.                                                                                                                   |
| `error_message` 변수        | 오류 문구를 변수에 담아 두고, `try` 뒤에서 `""`(빈 문자열)인지로 성공과 실패를 가릅니다.                                                     |
| 실패 시 `pop()`             | 방금 넣은 사용자 질문을 빼서 `messages`의 모양이 어긋나지 않게 합니다.                                                                       |
| `usage` 누적                | 성공할 때마다 입력·출력 Token과 비용을 `st.session_state`에 더합니다.                                                                        |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 17
git branch
```

예상 결과:

```text
On branch 16
nothing to commit, working tree clean
Switched to a new branch '17'
  01
  ...
  16
* 17
  main
```

### 실습 2. 두뇌 파일에 `ask_claude` 추가

`chatbot.py`의 맨 위 import 줄들이 있는 곳에 한 줄을 추가합니다. 기존 줄은 지우지 않습니다.

```python
import anthropic
```

`chatbot.py`의 맨 끝에 아래 함수를 추가합니다. 기존 함수(`get_answer`, `add_message`, `calculate_cost` 등)는 그대로 둡니다.

```python
def ask_claude(client, messages):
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
```

터미널 실습(브랜치 16)의 `ask` 함수와 다른 점은 `client`를 인자로 받는다는 것입니다. 터미널은 `tomllib`, 웹은 `st.secrets`로 키를 읽는데, 어느 쪽이든 만들어진 `client`만 넘기면 같은 함수를 쓸 수 있습니다.

확인:

```bash
python -c "from chatbot import ask_claude; print(ask_claude)"
```

예상 결과(숫자 부분은 다릅니다):

```text
<function ask_claude at 0x000001A2B3C4D5E0>
```

### 실습 3. 웹 화면에서 `st.secrets`로 client 만들기

`streamlit_app.py`의 import와 `set_page_config` 아래에 아래 줄을 추가했습니다. 이 단계에서는 답변이 아직 규칙표 그대로입니다.

```python
import anthropic
import streamlit as st
from chatbot import get_answer, add_message, calculate_cost, ask_claude

st.set_page_config(page_title="AI Chat Studio", page_icon="💬")

client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])
```

`st.secrets["ANTHROPIC_API_KEY"]`는 `.streamlit/secrets.toml`에서 값을 꺼냅니다. 프로젝트 최상위 폴더에서 `streamlit run`을 실행해야 이 파일이 찾아집니다. 키가 없거나 이름이 틀리면 화면에 오류가 뜨므로, 이 단계는 "화면이 오류 없이 뜨는가"로 확인합니다.

```bash
streamlit run streamlit_app.py
```

예상 결과: 이전과 똑같은 화면이 뜨고 `안녕`에 규칙표 답변이 나옵니다.

### 실습 4. 규칙표 대신 진짜 Claude가 답하게 하기

`if prompt:` 안쪽을 바꿉니다. 순서는 ① 사용자 질문을 `messages`에 넣기 ② `messages` 전체를 Claude에게 보내기 ③ 답변을 `messages`에 넣기 ④ `usage`로 비용 계산입니다.

```python
        add_message(st.session_state["messages"], "user", question)

        answer, in_tokens, out_tokens = ask_claude(client, st.session_state["messages"])

        add_message(st.session_state["messages"], "assistant", answer)
        cost = calculate_cost(in_tokens, out_tokens)
        st.session_state["total_cost"] = st.session_state["total_cost"] + cost
```

`answer, in_tokens, out_tokens = ask_claude(...)`는 함수가 돌려준 값 세 개를 왼쪽부터 순서대로 받는 문법입니다. (브랜치 16)

실행 후 `안녕, 내 이름은 지민이야.` → `내 이름이 뭐라고 했지?`를 입력합니다.

예상 결과(답변 문장은 매번 다릅니다):

- 답이 나오기까지 몇 초 걸립니다.
- 두 번째 질문에서 Claude가 "지민"이라고 답합니다.
- 메시지 개수가 `4`가 되고 누적 비용이 `$0.0000...` 형태로 표시됩니다.

### 실습 5. 오류 처리와 기다리는 표시 넣기

`try`/`except` 구조는 브랜치 15·16과 같습니다. 이번에는 오류 문구를 `error_message`에 담았다가 `try` 뒤에서 한 번에 처리합니다.

```python
        add_message(st.session_state["messages"], "user", question)

        error_message = ""

        try:
            with st.spinner("Claude가 생각하는 중..."):
                answer, in_tokens, out_tokens = ask_claude(client, st.session_state["messages"])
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
        else:
            add_message(st.session_state["messages"], "assistant", answer)
            cost = calculate_cost(in_tokens, out_tokens)
            st.session_state["total_cost"] = st.session_state["total_cost"] + cost
```

- `except`의 순서는 구체적인 오류가 먼저, 넓은 오류(`APIStatusError`)가 마지막입니다.
- 실패하면 `messages.pop()`으로 방금 넣은 사용자 질문을 뺍니다. 답변 없는 사용자 메시지가 남으면 다음 호출의 대화 모양이 어긋납니다.

**일부러 오류 내 보기:** `chatbot.py`의 `ask_claude` 안에서 `model="claude-haiku-5-5"`를 `model="claude-haiku-5-5-x"`로 잠깐 바꾸고 **서버를 껐다가 다시 시작**한 뒤 `안녕`을 입력합니다.

예상 결과:

```text
모델 이름을 찾을 수 없어요. 모델 이름을 확인해 주세요. 방금 질문은 취소되었습니다.
```

확인한 뒤 반드시 `model="claude-haiku-5-5"`로 되돌립니다.

```bash
grep -n "model=" chatbot.py
```

```text
NN:        model="claude-haiku-5-5",
```

### 실습 6. 대화 이어 가기와 기록 지우기

아래 순서로 입력합니다.

1. `안녕, 내 이름은 지민이야. 한 문장으로 답해 줘.`
2. `내 이름이 뭐라고 했지?`
3. 사이드바의 **대화 기록 지우기**를 누릅니다.
4. `내 이름이 뭐라고 했지?`

예상 결과:

- 2번: Claude가 "지민"이라고 답합니다. (지난 대화를 함께 보냈기 때문입니다.)
- 3번 직후: 대화가 사라지고 메시지 개수와 누적 비용이 `0`이 됩니다.
- 4번: Claude가 이름을 모른다고 답합니다. `messages`를 비웠으므로 보낼 지난 대화가 없기 때문입니다.

기억하는 것은 Claude가 아니라 대화를 쌓아 두었다가 매번 보내는 우리 프로그램입니다. (브랜치 16)

### 실습 7. 누적 입력·출력 Token 표시 (streamlit_app.py 최종 코드)

`total_input`, `total_output`을 `st.session_state`에 두고, 성공할 때마다 더하며, 기록 지우기 버튼에서 `0`으로 되돌립니다. 아래가 **`streamlit_app.py` 최종 전체 코드**입니다.

```python
import anthropic
import streamlit as st
from chatbot import add_message, calculate_cost, ask_claude

st.set_page_config(page_title="AI Chat Studio", page_icon="💬")

client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

st.title("AI Chat Studio Python")
st.caption("Claude와 대화하는 챗봇입니다.")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "total_cost" not in st.session_state:
    st.session_state["total_cost"] = 0

if "total_input" not in st.session_state:
    st.session_state["total_input"] = 0

if "total_output" not in st.session_state:
    st.session_state["total_output"] = 0

prompt = st.chat_input("메시지를 입력하세요")

if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        add_message(st.session_state["messages"], "user", question)

        error_message = ""

        try:
            with st.spinner("Claude가 생각하는 중..."):
                answer, in_tokens, out_tokens = ask_claude(client, st.session_state["messages"])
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
        else:
            add_message(st.session_state["messages"], "assistant", answer)
            cost = calculate_cost(in_tokens, out_tokens)
            st.session_state["total_cost"] = st.session_state["total_cost"] + cost
            st.session_state["total_input"] = st.session_state["total_input"] + in_tokens
            st.session_state["total_output"] = st.session_state["total_output"] + out_tokens

with st.sidebar:
    st.header("대화 정보")

    if st.button("대화 기록 지우기"):
        st.session_state["messages"] = []
        st.session_state["total_cost"] = 0
        st.session_state["total_input"] = 0
        st.session_state["total_output"] = 0

    st.write(f"누적 입력 Token: {st.session_state['total_input']}")
    st.write(f"누적 출력 Token: {st.session_state['total_output']}")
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

세 질문(자기소개, 취미, 요약)을 차례로 입력하면 질문마다 누적 입력 Token이 점점 더 크게 늘어납니다. 지난 대화가 매번 다시 입력으로 들어가기 때문입니다. 숫자는 실행할 때마다 다릅니다.

### 실습 8. 터미널 챗봇과 키 점검

`chatbot.py`에 `import anthropic`이 들어갔으므로 터미널 챗봇도 영향이 없는지 확인합니다.

```bash
python app.py
```

예상 결과: 이전처럼 규칙표로 답하고 `종료`로 끝납니다.

커밋 전에 실제 키가 파일에 섞였는지 검사합니다.

```bash
grep -rnE "sk-ant-[A-Za-z0-9_-]{20,}" README.md streamlit_app.py chatbot.py app.py claude_hello.py claude_chat.py claude_tokens.py requirements.txt
```

예상 결과: 아무것도 출력되지 않으면 정상입니다.

```bash
git status
```

```text
On branch 17
Changes not staged for commit:
        modified:   chatbot.py
        modified:   streamlit_app.py
```

`.streamlit/`과 `chat_history.json`은 목록에 나오면 안 됩니다.

### 질문과 답변

**Q. `grep -rnE "sk-ant-[A-Za-z0-9_-]{20,}" ...`에서 `-rnE`는 무엇입니까?**

옵션 세 개를 붙여 쓴 것입니다.

| 옵션 | 뜻                                            | 이 명령에서 하는 일                                                              |
| ---- | --------------------------------------------- | -------------------------------------------------------------------------------- |
| `-r` | recursive (하위 폴더까지)                     | 폴더가 주어지면 그 안까지 검색합니다. 지금은 파일 이름만 적어서 효과는 없습니다. |
| `-n` | line number (줄 번호 표시)                    | 찾은 줄의 번호를 같이 보여 줍니다.                                               |
| `-E` | Extended regular expression (확장 정규표현식) | 검색 패턴을 정규표현식으로 해석합니다. 없으면 `{20,}`가 글자 그대로 취급됩니다.  |

검색 패턴 `"sk-ant-[A-Za-z0-9_-]{20,}"`은 `sk-ant-`로 시작하고, 그 뒤에 영문 대소문자·숫자·`_`·`-` 중 한 글자가 **20개 이상** 이어지는 부분을 뜻합니다. README에 설명용으로 적은 `sk-ant-`는 뒤가 짧아서 걸리지 않고, 진짜 키처럼 긴 것만 걸립니다. 아무것도 출력되지 않으면 찾은 것이 없다는 뜻입니다.

### 자주 발생하는 오류

| 증상                                                                       | 원인과 해결                                                                                                                                                                     |
| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 화면에 `KeyError: 'ANTHROPIC_API_KEY'` 또는 `StreamlitSecretNotFoundError` | `secrets.toml`이 없거나 키 이름이 다릅니다. 프로젝트 최상위 폴더에서 `streamlit run`을 실행했는지, `.streamlit/secrets.toml`에 `ANTHROPIC_API_KEY = "..."`가 있는지 확인합니다. |
| `ModuleNotFoundError: No module named 'anthropic'`                         | 가상환경이 꺼져 있습니다. 프롬프트에 `(.venv)`가 보이는지 확인합니다.                                                                                                           |
| `ImportError: cannot import name 'ask_claude'`                             | `chatbot.py`에 함수를 추가하지 않았거나 저장하지 않았습니다.                                                                                                                    |
| `chatbot.py`를 고쳤는데 화면에 반영되지 않음                               | 서버가 옛 코드를 쓰고 있을 수 있습니다. `Ctrl+C`로 서버를 끄고 `streamlit run`을 다시 시작합니다.                                                                               |
| 오류가 났는데 메시지 개수가 줄지 않음                                      | `st.session_state["messages"].pop()` 줄이 빠졌는지 확인합니다.                                                                                                                  |
| 답이 중간에서 끊김                                                         | `max_tokens`가 작습니다. 값을 키우거나 `stop_reason`을 확인합니다.                                                                                                              |
| `NameError: name 'answer' is not defined`                                  | 실패했는데 `else` 안쪽이 아닌 곳에서 `answer`를 썼습니다. 성공했을 때(`else`)만 `answer`를 씁니다.                                                                              |
| 인증·모델·한도 오류                                                        | 브랜치 15 오류표를 확인합니다.                                                                                                                                                  |

### 확인 문제

**문제 1.** `ask_claude(client, messages)`가 `client`를 인자로 받게 만든 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

키를 읽는 방법이 화면마다 다르기 때문입니다. 터미널은 `tomllib`, 웹은 `st.secrets`로 읽습니다. 두뇌 파일이 키를 읽는 방법을 알 필요 없이 만들어진 `client`만 받으면 두 화면에서 같은 함수를 쓸 수 있습니다.

</details>

**문제 2.** 웹 화면에서 **대화 기록 지우기**를 누른 뒤 Claude가 이름을 모르는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

Claude는 지난 대화를 기억하지 못하고, 우리 프로그램이 `messages`에 쌓은 대화를 매번 함께 보내야 알 수 있기 때문입니다. 기록을 지우면 보낼 지난 대화가 없습니다.

</details>

**문제 3.** 호출이 실패했을 때 `st.session_state["messages"].pop()`을 하는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

방금 넣은 사용자 질문에 대한 답변이 없으므로 그대로 두면 `messages`의 마지막이 답변 없는 사용자 메시지로 남습니다. 다음 질문을 넣으면 사용자 메시지가 연달아 두 개가 되어 대화 모양이 어긋납니다.

</details>

**문제 4.** `st.spinner("Claude가 생각하는 중...")`은 어떤 역할을 합니까?

<details>
<summary>정답 보기</summary>

`with` 블록이 실행되는 동안(Claude의 응답을 기다리는 동안) 화면에 기다리는 표시와 문구를 보여 줍니다. 블록이 끝나면 사라집니다.

</details>

**문제 5.** 질문을 거듭할수록 누적 입력 Token이 점점 더 크게 늘어나는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

매 호출마다 지난 질문과 답변을 모두 다시 보내기 때문에, 지난 대화가 입력 Token으로 반복해서 청구되기 때문입니다.

</details>

**문제 6.** `grep -rnE "패턴" 파일...`에서 `-n`과 `-E`는 각각 무슨 뜻입니까?

<details>
<summary>정답 보기</summary>

`-n`은 찾은 줄의 번호를 함께 보여 주고, `-E`는 검색 패턴을 확장 정규표현식으로 해석합니다.

</details>

### 핵심 정리

- 두뇌 파일(`chatbot.py`)은 터미널과 웹이 함께 씁니다. 키 읽기와 화면 그리기는 각 화면 파일이 맡습니다.
- `ask_claude(client, messages)`는 `client`를 인자로 받아 답변 글과 입력·출력 Token 수를 돌려줍니다.
- 웹에서는 `st.secrets`로 키를 읽어 `client`를 만듭니다. 키는 코드나 README에 쓰지 않습니다.
- Claude에게는 `st.session_state["messages"]` 전체를 보냅니다. 기록을 지우면 Claude는 지난 대화를 잊습니다.
- 호출은 `try`/`except`로 감싸고, 오류 문구는 `st.error`로 보여 주며, 실패하면 `pop()`으로 방금 질문을 되돌립니다.
- 비용과 Token은 글자 수 어림이 아니라 응답의 `usage`로 누적합니다. 대화가 길어질수록 입력 Token이 크게 늘어납니다.
- `chatbot.py`를 고친 뒤 화면에 반영되지 않으면 서버를 껐다가 다시 시작합니다.
- 다음 브랜치(18)에서는 Claude에게 역할과 규칙을 주는 Prompt Engineering을 배웁니다.
