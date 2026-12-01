## 18. Prompt Engineering

> 브랜치: `18` / 학습 시간: 3시간

### 목표

- 같은 주제라도 **지시문(프롬프트)을 어떻게 쓰느냐**에 따라 답의 길이, 내용, 비용이 달라지는 것을 실험으로 확인합니다.
- 항상 적용되는 역할과 규칙을 주는 **`system` 프롬프트**를 API에 넣는 방법을 익힙니다.
- system 프롬프트의 구성 요소(역할, 대상, 규칙, 형식)와 **예시(few-shot)** 의 효과를 비교합니다.
- 웹 챗봇에서 **성격(system 프롬프트)을 골라** 대화할 수 있게 합니다.

### 핵심 개념

| 개념                           | 설명                                                                                                                               |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------- |
| 프롬프트(prompt)               | Claude에게 주는 지시문입니다. 지금까지는 `user` 메시지의 `content`였습니다.                                                        |
| 구체적인 지시                  | 대상, 길이, 방식을 적어 주면 Claude가 추측하지 않고 원하는 답에 가깝게 씁니다.                                                     |
| `system` 프롬프트              | 대화 내내 적용되는 역할과 규칙입니다. `messages` 안이 아니라 `client.messages.create(...)`의 **별도 인자** `system=`으로 보냅니다. |
| system의 구성 요소             | 역할(누구인가), 대상(누구에게 말하는가), 규칙(길이, 비유 등), 형식(출력 모양)을 담습니다.                                          |
| 예시(few-shot)                 | 규칙과 함께 "사용자 입력 → 원하는 답" 예시를 보여 주는 방식입니다. 형식뿐 아니라 얼마나 자세히 쓸지의 기준도 알려 줍니다.          |
| system도 매번 청구             | `system`은 호출할 때마다 입력 Token으로 청구됩니다. 길어질수록 입력 비용이 늘어납니다.                                             |
| 함수 인자 기본값               | `def ask_claude(client, messages, system_prompt="")`처럼 기본값을 주면, 인자를 안 넘긴 기존 호출도 그대로 동작합니다.              |
| 여러 줄 글 `"""..."""`         | 따옴표 세 개로 감싸면 줄바꿈이 그대로 들어간 글이 됩니다.                                                                          |
| `st.selectbox("라벨", 선택지)` | 드롭다운 목록을 그리고 **고른 값**을 돌려줍니다.                                                                                   |
| 이중 반복                      | `for` 안에 `for`를 넣어 조합을 모두 실험합니다.                                                                                    |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 18
git branch
```

예상 결과:

```text
On branch 17
nothing to commit, working tree clean
Switched to a new branch '18'
  01
  ...
  17
* 18
  main
```

### 실습 2. 지시문에 따라 달라지는 답과 비용

프로젝트 최상위 폴더에 `prompt_test.py`를 만듭니다. 같은 주제를 막연하게, 그리고 구체적으로 물어 비교합니다.

```python
# 프롬프트에 따라 답이 달라지는 것 확인 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

prompts = [
    "파이썬 리스트에 대해 알려줘.",
    "파이썬 리스트를 초등학생도 이해할 수 있게, 비유를 하나 들어서 두 문장으로 설명해 줘.",
]

for prompt in prompts:
    messages = []
    add_message(messages, "user", prompt)

    answer, in_tokens, out_tokens = ask_claude(client, messages)

    print("\n----------------------------------------")
    print("질문:", prompt)
    print("답변:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
```

```bash
python prompt_test.py
```

실행 결과(답변 내용은 실행마다 다릅니다):

```text
----------------------------------------
질문: 파이썬 리스트에 대해 알려줘.
답변: (제목과 표가 섞인 긴 설명 ... 표 중간에서 끊김)
입력 26 Token, 출력 1000 Token

----------------------------------------
질문: 파이썬 리스트를 초등학생도 이해할 수 있게, 비유를 하나 들어서 두 문장으로 설명해 줘.
답변: 파이썬 리스트는 번호가 붙은 사물함이 나란히 늘어선 복도와 같아요. 각 사물함에 물건을 넣어두고 0번, 1번, 2번처럼 번호로 꺼내 쓸 수 있고, 필요하면 사물함을 더 붙이거나 물건을 바꿔 넣을 수도 있어요.
입력 59 Token, 출력 131 Token
```

|            | 막연한 질문   | 구체적인 질문 |
| ---------- | ------------- | ------------- |
| 입력 Token | 26            | 59            |
| 출력 Token | **1000**      | 131           |
| 비용       | `$0.00050260` | `$0.00007140` |

- 첫 답의 출력이 `1000`인 것은 `max_tokens=1000`에 **닿아서 중간에 잘렸다**는 뜻입니다.
- 비용은 약 7배 차이입니다. `(26 × 0.10 + 1000 × 0.50) ÷ 1,000,000 = $0.0005026`, `(59 × 0.10 + 131 × 0.50) ÷ 1,000,000 = $0.0000714`입니다.
- 막연하게 물으면 Claude가 대상, 길이, 형식을 **추측**해서 길게 씁니다. 입력이 조금 늘어도 출력 단가가 입력의 5배라서 출력을 줄이는 쪽이 이득입니다.

### 질문과 답변

**Q. 지금 전체 과정이 어떻게 되는지 보여 주세요.**

전체는 51개 브랜치입니다. 구간별로 정리하면 다음과 같습니다.

| 구간               | 브랜치 | 내용                                                                                                                           |
| ------------------ | ------ | ------------------------------------------------------------------------------------------------------------------------------ |
| 파이썬 기초        | 01~11  | 환경, AI 기초 + Git, 변수·문자열·숫자, 조건문, 반복문, 리스트, 딕셔너리, 함수, 터미널 모의 챗봇, 모듈·예외처리, JSON·파일 저장 |
| Streamlit 화면     | 12~14  | Streamlit 시작, Session State, 채팅 화면                                                                                       |
| Claude 연결        | 15~19  | API Key + 첫 호출, 메시지 구조 + Token·비용, Claude를 화면에 연결, Prompt Engineering, Context Engineering                     |
| 스트리밍·LangChain | 20~24  | Generator/yield, write_stream, LangChain 시작, PromptTemplate/OutputParser/LCEL, LangChain stream + 배포 리허설                |
| 기억·저장(DB)      | 25~30  | Memory 원리, 기록 제한·새 대화, DB + Supabase 테이블, SQL 기초, Python SDK 저장·조회·삭제, 로그인·RLS                          |
| 구조화·도구        | 31~34  | Structured Output, Generative UI, Tool Calling, 여러 도구·오류 처리                                                            |
| RAG                | 35~39  | RAG 개념 + 문서 로드·분할, Embedding + pgvector, 유사도 검색·답변, 출처·검색 실패, Multimodal(선택)                            |
| 워크플로·에이전트  | 40~43  | Workflow + LangGraph, 분기·반복, AI Agent, Sub-Agent                                                                           |
| 품질·확장          | 44~46  | LangSmith, Evaluation·Guardrails, MCP(시연)                                                                                    |
| 최종 프로젝트      | 47~51  | 기획, 구현 I·II, 점검·시연 준비, 배포·시연                                                                                     |

### 실습 3. `ask_claude`에 `system_prompt` 추가

`chatbot.py`에서 기존 `ask_claude` 함수 전체를 아래 함수로 바꿉니다. `system_prompt`가 비어 있으면(`""`) `system`을 보내지 않으므로 기존 호출은 그대로 동작합니다.

```python
def ask_claude(client, messages, system_prompt=""):
    if system_prompt == "":
        response = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=1000,
            messages=messages,
        )
    else:
        response = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=1000,
            system=system_prompt,
            messages=messages,
        )

    # content에는 생각 블록 등이 섞일 수 있으므로 글(text) 블록만 이어 붙입니다.
    text = ""
    for block in response.content:
        if block.type == "text":
            text = text + block.text

    return text, response.usage.input_tokens, response.usage.output_tokens
```

```bash
python -c "from chatbot import ask_claude; print(ask_claude)"
```

```text
<function ask_claude at 0x000001A2B3C4D5E0>
```

### 실습 4. system 프롬프트 있음/없음 비교

`prompt_test.py`를 아래 코드로 바꿉니다. 같은 질문을 `system` 없이, 그리고 선생님 역할의 `system`을 주고 보냅니다.

```python
# system 프롬프트에 따라 답이 달라지는 것 확인 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

teacher_prompt = """당신은 파이썬을 처음 배우는 초등학생을 가르치는 친절한 선생님입니다.
규칙:
1. 답은 최대 세 문장으로 합니다.
2. 어려운 용어에는 일상 속 비유를 하나 들어 설명합니다.
3. 마지막 문장은 학생에게 하는 질문으로 끝냅니다."""

system_prompts = ["", teacher_prompt]
question = "리스트가 뭐야?"

for system_prompt in system_prompts:
    messages = []
    add_message(messages, "user", question)

    answer, in_tokens, out_tokens = ask_claude(client, messages, system_prompt)

    if system_prompt == "":
        label = "system 없음"
    else:
        label = "system 있음"

    print("\n----------------------------------------")
    print(f"[{label}] 질문: {question}")
    print("답변:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
```

```bash
python prompt_test.py
```

예상 결과(답변은 실행마다 다릅니다):

```text
----------------------------------------
[system 없음] 질문: 리스트가 뭐야?
답변: (무슨 리스트인지 되묻거나 여러 뜻을 길게 설명)
입력 NN Token, 출력 NNN Token

----------------------------------------
[system 있음] 질문: 리스트가 뭐야?
답변: (비유가 있는 세 문장 이내의 설명, 마지막은 질문)
입력 NN Token, 출력 NN Token
```

- `리스트`만으로는 무슨 리스트인지 모호합니다. `system`이 없으면 되묻거나 여러 뜻을 설명할 수 있습니다.
- `system`으로 "파이썬을 가르치는 선생님"이라는 맥락과 규칙(세 문장 이내, 비유, 질문으로 끝)을 주면 그에 맞게 답합니다.
- `system`이 있는 쪽은 입력 Token이 글자 수만큼 늘어납니다. `system`도 매 호출마다 입력으로 청구됩니다.

### 실습 5. 규칙만 vs 규칙 + 예시

프로젝트 최상위 폴더에 `prompt_examples.py`를 만듭니다. 영어 단어 하나를 말하면 `뜻 / 예문 / 번역` 세 줄로 답하게 하되, 규칙만 쓴 경우와 예시를 함께 보여 준 경우를 비교합니다.

```python
# 규칙만 vs 규칙 + 예시 비교 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

rule_only = """당신은 영어 단어 선생님입니다.
사용자가 영어 단어를 말하면 아래 세 줄 형식으로만 답합니다.
뜻: (한국어 뜻)
예문: (영어 예문 한 개)
번역: (예문의 한국어 번역)"""

rule_with_example = """당신은 영어 단어 선생님입니다.
사용자가 영어 단어를 말하면 아래 세 줄 형식으로만 답합니다.
뜻: (한국어 뜻)
예문: (영어 예문 한 개)
번역: (예문의 한국어 번역)

예시:
사용자: apple
답변:
뜻: 사과
예문: I eat an apple every morning.
번역: 나는 매일 아침 사과를 먹는다."""

system_prompts = [rule_only, rule_with_example]
labels = ["규칙만", "규칙 + 예시"]
words = ["library", "borrow"]

for index in range(len(system_prompts)):
    for word in words:
        messages = []
        add_message(messages, "user", word)

        answer, in_tokens, out_tokens = ask_claude(client, messages, system_prompts[index])

        print("\n----------------------------------------")
        print(f"[{labels[index]}] 단어: {word}")
        print(answer)
        print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
```

```bash
python prompt_examples.py
```

실행 결과(답변은 실행마다 다릅니다):

```text
----------------------------------------
[규칙만] 단어: library
뜻: 도서관, 서재
예문: I often go to the library on weekends to read books.
번역: 나는 주말마다 책을 읽으러 도서관에 자주 간다.
입력 108 Token, 출력 64 Token

----------------------------------------
[규칙만] 단어: borrow
뜻: 빌리다, 빌려주다 (상대에게서 물건을 빌리는 것을 뜻하며, 문맥에 따라 '빌려주다'의 의미로도 쓰일 수 있음)
예문: Can I borrow your pen for a moment?
번역: 잠깐 네 펜 좀 빌려도 될까?
입력 110 Token, 출력 121 Token

----------------------------------------
[규칙 + 예시] 단어: library
뜻: 도서관
예문: I often go to the library to study on weekends.
번역: 나는 주말에 공부하러 도서관에 자주 간다.
입력 168 Token, 출력 55 Token

----------------------------------------
[규칙 + 예시] 단어: borrow
뜻: 빌리다
예문: Can I borrow your pen for a moment?
번역: 잠깐 네 펜을 빌려도 될까?
입력 170 Token, 출력 53 Token
```

|              | 규칙만        | 규칙 + 예시   |
| ------------ | ------------- | ------------- |
| library 출력 | 64 Token      | 55 Token      |
| borrow 출력  | 121 Token     | 53 Token      |
| 비용 합계    | `$0.00011430` | `$0.00008780` |

- **형식(세 줄)은 4개 모두 지켰습니다.** 이번에는 규칙만으로도 형식은 충분했습니다.
- 차이는 **내용의 정도**였습니다. `규칙만`의 `borrow` 뜻에는 괄호 설명이 길게 붙었고, 예시를 보여 준 쪽은 `빌리다`로 간결했습니다. 예시는 형식뿐 아니라 얼마나 자세히 쓸지의 기준도 알려 줍니다.
- 예시 때문에 입력은 늘었지만 출력이 줄어 합계는 오히려 더 쌌습니다. 출력 단가가 입력의 5배이기 때문입니다.
- **주의:** `규칙만`의 `borrow` 뜻에 나온 `빌려주다`는 틀린 설명입니다. 빌려주다는 `lend`이고 `borrow`는 빌리다입니다. Claude의 답도 틀릴 수 있으므로 확인이 필요합니다.

### 실습 6. 성격 모음 `personas` 만들기

`chatbot.py`의 맨 끝에 아래 딕셔너리를 추가합니다. 이름(키)에 system 프롬프트(값)를 연결합니다. 값이 `""`인 `기본 챗봇`은 `system`을 보내지 않으므로 지금까지의 챗봇과 같습니다.

```python
personas = {
    "기본 챗봇": "",
    "파이썬 선생님": """당신은 파이썬을 처음 배우는 초등학생을 가르치는 친절한 선생님입니다.
규칙:
1. 답은 최대 세 문장으로 합니다.
2. 어려운 용어에는 일상 속 비유를 하나 들어 설명합니다.
3. 마지막 문장은 학생에게 하는 질문으로 끝냅니다.""",
    "영어 단어 선생님": """당신은 영어 단어 선생님입니다.
사용자가 영어 단어를 말하면 아래 세 줄 형식으로만 답합니다.
뜻: (한국어 뜻)
예문: (영어 예문 한 개)
번역: (예문의 한국어 번역)

예시:
사용자: apple
답변:
뜻: 사과
예문: I eat an apple every morning.
번역: 나는 매일 아침 사과를 먹는다.""",
    "간결한 도우미": "당신은 간결한 도우미입니다. 모든 답은 두 문장 이내로, 핵심만 말합니다.",
}
```

```bash
python -c "from chatbot import personas; print(personas.keys())"
```

```text
dict_keys(['기본 챗봇', '파이썬 선생님', '영어 단어 선생님', '간결한 도우미'])
```

### 실습 7. 웹 화면에서 성격 고르기 (streamlit_app.py 최종 코드)

사이드바에 `st.selectbox`를 두고, 고른 이름으로 `personas[persona_name]`을 꺼내 `ask_claude`의 세 번째 인자로 넘깁니다. **선택 상자는 `if prompt:` 블록보다 위에** 있어야 처리할 때 고른 값을 쓸 수 있으므로 사이드바 블록을 위쪽에 하나 더 만들었습니다. 아래가 **`streamlit_app.py` 최종 전체 코드**입니다.

```python
import anthropic
import streamlit as st
from chatbot import add_message, calculate_cost, ask_claude, personas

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

with st.sidebar:
    st.header("챗봇 성격")
    persona_name = st.selectbox("성격을 고르세요", list(personas))

prompt = st.chat_input("메시지를 입력하세요")

if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        add_message(st.session_state["messages"], "user", question)

        system_prompt = personas[persona_name]
        error_message = ""

        try:
            with st.spinner("Claude가 생각하는 중..."):
                answer, in_tokens, out_tokens = ask_claude(
                    client, st.session_state["messages"], system_prompt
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

```bash
streamlit run streamlit_app.py
```

확인 순서:

1. `기본 챗봇` 상태에서 `리스트가 뭐야?`를 입력합니다.
2. **대화 기록 지우기**를 누르고 `파이썬 선생님`을 고른 뒤 같은 질문을 입력합니다.

예상 결과(답은 실행마다 다릅니다): 1번은 되묻거나 여러 뜻을 길게 설명하고, 2번은 세 문장 이내, 비유, 질문으로 끝나는 선생님 말투로 답합니다.

### 실습 8. 대화 도중에 성격 바꾸기

대화 기록을 지우지 않고 아래 순서로 입력합니다.

1. `기본 챗봇` 상태에서 `파이썬 리스트가 뭐야?`
2. `영어 단어 선생님`으로 바꾸고 `travel`
3. `간결한 도우미`로 바꾸고 `파이썬은 왜 인기가 많아?`

예상 결과(답은 실행마다 다릅니다):

- 2번: 앞에 파이썬 대화가 있어도 `뜻:` / `예문:` / `번역:` 세 줄 형식으로 답합니다.
- 3번: 앞의 대화와 상관없이 두 문장 이내로 답합니다.
- 누적 입력 Token은 단계마다 커집니다. 지난 대화와 `system`이 매번 함께 청구되기 때문입니다.

`system`은 호출할 때마다 새로 보내므로, 성격을 바꾸면 **다음 호출부터** 새 규칙이 적용됩니다. 쌓인 `messages`는 그대로 함께 전달됩니다.

### 자주 발생하는 오류

| 증상                                                                    | 원인과 해결                                                                                                                            |
| ----------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `TypeError: ask_claude() takes 2 positional arguments but 3 were given` | `chatbot.py`의 `ask_claude`를 `system_prompt=""`가 있는 새 버전으로 바꾸지 않았습니다. 바꾸고 저장한 뒤 서버를 껐다가 다시 시작합니다. |
| `ImportError: cannot import name 'personas'`                            | `chatbot.py` 끝에 `personas`를 추가하지 않았거나 저장하지 않았습니다.                                                                  |
| `NameError: name 'persona_name' is not defined`                         | 선택 상자(`st.selectbox`)가 `if prompt:` 블록보다 **아래**에 있습니다. 위로 올립니다.                                                  |
| `SyntaxError` (`personas` 근처)                                         | 따옴표 `"""`를 닫지 않았거나 항목 뒤 쉼표(`,`)가 빠졌습니다.                                                                           |
| `KeyError: '...'` (`personas[...]`)                                     | 드롭다운에 보이는 이름과 딕셔너리의 키가 철자까지 같아야 합니다.                                                                       |
| 규칙대로 답하지 않음                                                    | 규칙이 모호하거나 서로 부딪힙니다. 규칙을 번호로 나누어 구체적으로 쓰고, 예시를 추가합니다.                                            |
| 답이 중간에서 끊김                                                      | `max_tokens`에 닿았습니다. 값을 키우거나 지시문으로 답 길이를 제한합니다.                                                              |
| `chatbot.py`를 고쳤는데 반영되지 않음                                   | 서버가 옛 코드를 쓰고 있을 수 있습니다. `Ctrl+C`로 끄고 `streamlit run`을 다시 시작합니다.                                             |
| 인증·모델·한도 오류                                                     | 브랜치 15 오류표를 확인합니다.                                                                                                         |

### 확인 문제

**문제 1.** `system` 프롬프트와 `user` 메시지는 API에 어떻게 다르게 넣습니까?

<details>
<summary>정답 보기</summary>

`user` 메시지는 `messages` 리스트 안에 `{"role": "user", "content": ...}`로 넣고, `system`은 `client.messages.create(...)`의 **별도 인자** `system=`으로 보냅니다.

</details>

**문제 2.** 막연한 질문 `파이썬 리스트에 대해 알려줘.`가 비용이 더 큰 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

Claude가 대상, 길이, 형식을 추측해서 답을 길게 쓰기 때문에 **출력 Token**이 크게 늘고, 출력 단가가 입력 단가의 5배라 비용이 큽니다. 이번 실험에서는 출력이 `max_tokens`(1000)까지 닿아 약 7배 차이가 났습니다.

</details>

**문제 3.** 규칙과 함께 예시를 보여 주면 어떤 점이 좋아집니까?

<details>
<summary>정답 보기</summary>

원하는 형식뿐 아니라 얼마나 자세히 쓸지의 기준도 알려 주어, 답이 예시처럼 간결하고 일정해지는 경향이 있습니다. 이번 실험에서 `borrow`의 뜻이 `빌리다`로 간결해졌습니다.

</details>

**문제 4.** `def ask_claude(client, messages, system_prompt="")`에서 `system_prompt=""`처럼 기본값을 준 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

세 번째 인자를 넘기지 않는 기존 호출(`ask_claude(client, messages)`)도 오류 없이 그대로 동작하게 하기 위해서입니다. 인자를 안 넘기면 `""`로 처리되어 `system`을 보내지 않습니다.

</details>

**문제 5.** 선택 상자(`st.selectbox`)를 `if prompt:` 블록 위에 둔 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

Streamlit은 코드를 위에서 아래로 실행하므로, 질문을 처리하는 `if prompt:` 안에서 고른 성격(`persona_name`)을 쓰려면 그보다 먼저 선택 상자가 실행되어 값이 만들어져 있어야 하기 때문입니다.

</details>

**문제 6.** `system` 프롬프트가 길어지면 비용에 어떤 영향이 있습니까?

<details>
<summary>정답 보기</summary>

`system`도 매 호출마다 입력 Token으로 청구되므로, 길어질수록 호출마다 입력 비용이 늘어납니다.

</details>

### 핵심 정리

- 지시문을 구체적으로 쓰면 답이 원하는 쪽으로 좁혀지고, 출력이 줄어 비용도 줄어듭니다.
- 항상 적용할 역할과 규칙은 `system=` 인자로 한 번에 줍니다. `messages`와는 별도입니다.
- system 프롬프트는 역할, 대상, 규칙, 형식으로 구성하고, 규칙은 번호로 나누어 구체적으로 씁니다.
- 예시를 함께 보여 주면 형식과 답의 정도가 더 일정해지는 경향이 있습니다.
- `system`도 매번 입력 Token으로 청구됩니다.
- 함수 인자에 기본값을 주면 기존 코드를 고치지 않고 기능을 추가할 수 있습니다.
- `st.selectbox`로 고른 이름에 해당하는 system 프롬프트를 `personas` 딕셔너리에서 꺼내 씁니다. 성격을 바꾸면 다음 호출부터 적용됩니다.
- Claude의 답은 틀릴 수 있으므로 중요한 내용은 확인합니다.
- 다음 브랜치(19)에서는 Claude에게 어떤 정보를 어떻게 넣어 줄지, 즉 Context Engineering을 배웁니다.
