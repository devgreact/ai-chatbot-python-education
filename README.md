## 24. LangChain 스트리밍 + 배포 리허설

> 브랜치: `24` / 학습 시간: 2.5시간

### 목표

- LangChain의 `llm.stream()`으로 답을 조각 단위로 받습니다.
- 체인(`prompt | llm`)에서도 `.stream()`을 쓰고, 파서가 있을 때와 없을 때 조각의 종류가 다른 것을 확인합니다.
- 조각(`AIMessageChunk`)을 `+`로 이어 붙여 스트리밍 중에도 Token 사용량을 얻습니다.
- `chatbot.py`에 `ask_chain_stream`을 만들어 웹 화면의 `st.write_stream`에 연결하고, 사이드바에서 엔진(Anthropic SDK / LangChain)을 바꿔 가며 비교합니다.
- Streamlit Community Cloud에 배포하고 Secrets에 API 키를 넣는 과정을 리허설합니다.

### 핵심 개념

| 개념                      | 설명                                                                                                                                          |
| ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `llm.stream(입력)`        | 답이 다 만들어진 뒤 한 번에 돌려주는 `invoke` 대신, 답을 조각 단위로 하나씩 내주는 제너레이터입니다. `for`문으로 꺼냅니다.                    |
| `AIMessageChunk`          | `AIMessage`의 조각 버전입니다. 글은 `.text`로 꺼냅니다.                                                                                       |
| `chain.stream(입력)`      | 체인도 `.stream()`으로 실행합니다. 입력은 `.invoke`와 같은 빈칸 값 딕셔너리입니다.                                                            |
| 파서와 조각               | 파서가 있는 체인(`prompt \| llm \| StrOutputParser()`)은 조각이 글(`str`)로, 파서가 없는 체인(`prompt \| llm`)은 `AIMessageChunk`로 나옵니다. |
| 조각 더하기               | `AIMessageChunk`끼리는 `+`로 더할 수 있고, 더하면 글이 이어 붙고 `usage_metadata`의 Token 수도 합쳐집니다.                                    |
| `full = None` 시작        | 더할 대상이 없는 처음에는 `None`으로 시작하고, `if full is None:`이면 첫 조각을 그대로 넣습니다.                                              |
| `ask_chain_stream`        | `ask_claude_stream`과 같은 모양(제너레이터 + `usage` 딕셔너리)의 LangChain 버전입니다. `st.write_stream`에 바로 넣을 수 있습니다.             |
| 엔진 선택                 | 사이드바 `selectbox`로 두 방식을 바꿔 가며 같은 화면에서 비교합니다.                                                                          |
| Streamlit Community Cloud | GitHub 저장소의 코드를 가져가 인터넷 주소로 실행해 주는 서비스입니다.                                                                         |
| Secrets                   | 클라우드의 설정 화면에 `secrets.toml` 내용을 붙여넣어 API 키를 전달합니다. 저장소에는 올리지 않습니다.                                        |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 24
git branch
```

예상 결과:

```text
On branch 23
nothing to commit, working tree clean
Switched to a new branch '24'
  01
  ...
  23
* 24
  main
```

### 실습 2. `llm.stream()`: 답이 조각으로 나오는 것 보기

프로젝트 최상위 폴더에 `langchain_stream.py`를 만듭니다.

```python
# LangChain 스트리밍 연습 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

chunk_count = 0
first_type = ""

for chunk in llm.stream("파이썬 리스트를 세 문장으로 설명해 줘."):
    if chunk_count == 0:
        first_type = type(chunk).__name__

    chunk_count = chunk_count + 1
    print(chunk.text, end="", flush=True)

print()
print("조각 종류:", first_type)
print("조각 개수:", chunk_count)
```

```bash
python langchain_stream.py
```

예상 결과(답과 조각 개수는 실행마다 다릅니다):

```text
(세 문장의 설명이 타자 치듯 나옵니다)
조각 종류: AIMessageChunk
조각 개수: NN
```

- 브랜치 21의 `stream.text_stream`은 글만 내주었지만, LangChain은 조각 객체를 내주고 글은 `.text`로 꺼냅니다.
- `print(..., end="", flush=True)`는 브랜치 20에서 배운 대로 줄바꿈 없이 바로 화면에 찍습니다.

### 실습 3. 체인 스트리밍: 파서가 있을 때와 없을 때

프로젝트 최상위 폴더에 `lc_stream_chain.py`를 만듭니다.

```python
# 체인 스트리밍: 파서가 있을 때와 없을 때 비교 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 {role}입니다. 모든 답은 {count}문장으로 합니다."),
    ("human", "{question}"),
])

inputs = {"role": "파이썬 선생님", "count": 2, "question": "딕셔너리가 뭐야?"}

chain_with_parser = prompt | llm | StrOutputParser()
chain_without_parser = prompt | llm

print("[파서가 있는 체인]")
first_type = ""
for chunk in chain_with_parser.stream(inputs):
    if first_type == "":
        first_type = type(chunk).__name__
    print(chunk, end="", flush=True)
print()
print("조각 종류:", first_type)

print("\n[파서가 없는 체인]")
first_type = ""
for chunk in chain_without_parser.stream(inputs):
    if first_type == "":
        first_type = type(chunk).__name__
    print(chunk.text, end="", flush=True)
print()
print("조각 종류:", first_type)
```

```bash
python lc_stream_chain.py
```

예상 결과(답은 실행마다 다릅니다):

```text
[파서가 있는 체인]
(두 문장의 설명이 조금씩 나옵니다)
조각 종류: str

[파서가 없는 체인]
(두 문장의 설명이 조금씩 나옵니다)
조각 종류: AIMessageChunk
```

- 파서가 있는 쪽은 조각이 이미 글이라 `chunk.text`가 아니라 `chunk`를 그대로 출력합니다.
- `first_type == ""`이면 아직 첫 조각을 못 본 상태라는 뜻입니다.

### 실습 4. 스트리밍하면서 Token 사용량 얻기

조각은 `+`로 더할 수 있습니다. 조각을 받을 때마다 `full`에 더해 두고, 다 받은 뒤 `full.usage_metadata`를 읽습니다. 프로젝트 최상위 폴더에 `lc_stream_usage.py`를 만듭니다.

```python
# 스트리밍하면서 Token 사용량 얻기 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from chatbot import calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 간결한 도우미입니다. 모든 답은 두 문장으로 합니다."),
    ("human", "{question}"),
])

chain = prompt | llm

full = None

for chunk in chain.stream({"question": "파이썬 튜플이 뭐야?"}):
    print(chunk.text, end="", flush=True)

    if full is None:
        full = chunk
    else:
        full = full + chunk

print()

usage = full.usage_metadata
in_tokens = usage["input_tokens"]
out_tokens = usage["output_tokens"]

print("이어 붙인 전체 글이 위 답변과 같은가?", len(full.text) > 0)
print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token, 비용 ${calculate_cost(in_tokens, out_tokens):.8f}")
```

```bash
python lc_stream_usage.py
```

예상 결과(답과 숫자는 실행마다 다릅니다):

```text
(두 문장의 설명이 조금씩 나옵니다)
이어 붙인 전체 글이 위 답변과 같은가? True
입력 NN Token, 출력 NN Token, 비용 $0.0000NNNN
```

- 가짜 조각 `안`(출력 Token 1)과 `녕`(출력 Token 9)을 더하면 글 `안녕`, 출력 Token 10이 되는 것을 확인했습니다.
- 스트리밍이든 `invoke`든 같은 질문의 비용은 거의 같습니다.

### 실습 5. 두뇌 파일에 `ask_chain_stream` 추가

`chatbot.py`의 **맨 끝**에 아래 코드를 추가합니다. 기존 코드는 건드리지 않습니다. (`chat_prompt`는 브랜치 23에서 만든 것입니다.) 브랜치 21의 `ask_claude_stream`과 같은 모양이라 `st.write_stream`에 바로 넣을 수 있습니다.

```python
def ask_chain_stream(llm, messages, system_prompt="", usage=None):
    if system_prompt == "":
        system_prompt = "당신은 도움이 되는 도우미입니다."

    chain = chat_prompt | llm
    full = None

    for chunk in chain.stream({"system_prompt": system_prompt, "history": messages}):
        if chunk.text != "":
            yield chunk.text

        if full is None:
            full = chunk
        else:
            full = full + chunk

    if usage is not None and full is not None:
        usage["input_tokens"] = full.usage_metadata["input_tokens"]
        usage["output_tokens"] = full.usage_metadata["output_tokens"]
```

- `if chunk.text != "":`는 글이 없는 빈 조각(Token 정보만 담긴 조각)을 화면에 내보내지 않으려는 것입니다.
- `full is not None`은 조각이 하나도 안 온 경우 `full.usage_metadata`에서 오류가 나지 않도록 막습니다.
- 같은 모양의 함수를 가짜 모델로 실행해 글 `안녕`, 입력 50, 출력 10이 나오는 것을 확인했습니다.

프로젝트 최상위 폴더에 `lc_stream_chat.py`를 만들어 터미널에서 테스트합니다.

```python
# ask_chain_stream으로 이어서 대화하기 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import add_message, ask_chain_stream, calculate_cost, personas, build_system_prompt

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

system_prompt = build_system_prompt(personas["간결한 도우미"])

messages = []
total_cost = 0

print("스트리밍 체인 챗봇입니다. 끝내려면 '종료'를 입력하세요.")

while True:
    question = input("\n나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    add_message(messages, "user", question)

    usage = {}
    answer = ""

    try:
        print("Claude: ", end="", flush=True)
        for text in ask_chain_stream(llm, messages, system_prompt, usage=usage):
            print(text, end="", flush=True)
            answer = answer + text
        print()
    except anthropic.APIError as e:
        messages.pop()
        print("\n오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    add_message(messages, "assistant", answer)

    cost = calculate_cost(usage["input_tokens"], usage["output_tokens"])
    total_cost = total_cost + cost

    print(f"이번 호출: 입력 {usage['input_tokens']} Token, 출력 {usage['output_tokens']} Token, 비용 ${cost:.8f}")
    print(f"누적 비용: ${total_cost:.8f}")

print(f"\n대화를 마칩니다. 쌓인 메시지 개수: {len(messages)}")
```

```bash
python lc_stream_chat.py
```

`안녕, 내 이름은 지민이야.` → `내 이름이 뭐라고 했지?` → `종료` 순서로 입력합니다.

예상 결과(답과 숫자는 실행마다 다릅니다):

```text
스트리밍 체인 챗봇입니다. 끝내려면 '종료'를 입력하세요.

나: 안녕, 내 이름은 지민이야.
Claude: (글이 조금씩 나옵니다)
이번 호출: 입력 NNN Token, 출력 NN Token, 비용 $0.0000NNNN
누적 비용: $0.0000NNNN

나: 내 이름이 뭐라고 했지?
Claude: (지민이라는 답이 조금씩 나옵니다)
이번 호출: 입력 NNN Token, 출력 NN Token, 비용 $0.0000NNNN
누적 비용: $0.0000NNNN

나: 종료

대화를 마칩니다. 쌓인 메시지 개수: 4
```

### 실습 6. 웹 화면에 연결: 엔진 선택

`streamlit_app.py`에서 **바뀌는 4곳**입니다. (이 파일의 나머지 부분은 브랜치 21과 같습니다.)

**변경 1.** 맨 위 `import` 줄들 사이에 한 줄을 추가하고, `from chatbot import ...` 줄의 이름 목록 끝에 `ask_chain_stream`을 추가합니다.

```python
from langchain_anthropic import ChatAnthropic
```

**변경 2.** `client = anthropic.Anthropic(...)` 줄 바로 아래에 추가합니다.

```python
llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=st.secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
```

**변경 3.** 첫 번째 사이드바 블록에서 페르소나 `selectbox` 바로 아래에 추가합니다. (`with st.sidebar:` 블록 안이므로 들여쓰기를 페르소나 줄과 똑같이 맞춥니다.)

```python
    engine = st.selectbox("엔진", ["Anthropic SDK", "LangChain"])
```

**변경 4.** `answer = st.write_stream(ask_claude_stream(client, st.session_state.messages, system_prompt, usage=usage))` 줄을 아래 6줄로 바꿉니다. 이 줄은 `with st.chat_message("assistant"):` 안에 있으므로, 새 줄들도 같은 들여쓰기로 맞춥니다.

```python
if engine == "LangChain":
    stream = ask_chain_stream(llm, st.session_state.messages, system_prompt, usage=usage)
else:
    stream = ask_claude_stream(client, st.session_state.messages, system_prompt, usage=usage)

answer = st.write_stream(stream)
```

- 기존 오류 처리(`except anthropic....`)는 고치지 않습니다. LangChain의 오류는 anthropic 오류의 한 종류라서 같은 `except`에 잡힙니다.
- 엔진 선택 위젯은 `if prompt:`보다 **먼저** 만들어져야 합니다.

```bash
streamlit run streamlit_app.py
```

1. 엔진이 `Anthropic SDK`인 상태로 `안녕, 내 이름은 지민이야.`를 질문합니다.
2. 엔진을 `LangChain`으로 바꾸고 `내 이름이 뭐라고 했지?`를 질문합니다.
3. 사이드바의 Token과 비용이 두 엔진 모두에서 올라가는지 확인합니다.

예상 결과: 두 엔진 모두 스트리밍으로 답하고, 이전 대화를 기억하며, 비용이 누적됩니다. 엔진을 바꿔도 대화 기록은 유지됩니다.

#### 질문과 답변

**Q. 변경 4의 코드에서 `messages`가 정의되지 않았다(`"messages" is not defined`)는 오류가 납니다.**

A. 이 파일에서 대화 기록은 `messages`라는 변수가 아니라 `st.session_state.messages`에 들어 있기 때문입니다. `st.session_state`는 화면이 다시 실행되어도 값이 남는 저장 공간이고, 그 안의 `messages` 항목이 대화 기록입니다. `ask_claude_stream`, `ask_chain_stream` 두 줄 모두 `messages` 자리에 `st.session_state.messages`를 넣어야 합니다. 어떤 이름을 써야 할지 모르겠으면, 바꾸기 전 원래 줄에서 `client,` 뒤에 쓰여 있던 값을 그대로 쓰면 됩니다.

### 실습 7. 배포 준비 점검

Streamlit Community Cloud는 GitHub 저장소의 파일을 가져가 실행합니다. 그래서 필요한 라이브러리는 `requirements.txt`에, 비밀 파일은 저장소 밖에 있어야 합니다.

```bash
cat requirements.txt
cat .gitignore
git ls-files | grep -E "secrets|\.env|chat_history|\.venv"
git check-ignore -v .streamlit/secrets.toml chat_history.json .venv
pip list | grep -iE "^(streamlit|anthropic|langchain-anthropic|langchain-core) "
```

실제 결과:

```text
streamlit
anthropic
langchain-anthropic
```

- `.gitignore`에 `.venv/`, `.env`, `.streamlit/secrets.toml`, `chat_history.json`이 들어 있습니다.
- `git ls-files | grep ...`는 **아무것도 출력하지 않았습니다.** 비밀 파일이 Git에 올라가 있지 않다는 뜻입니다.
- `git check-ignore -v`는 세 경로가 각각 `.gitignore`의 어느 줄 때문에 무시되는지 보여 줍니다.
- 잘 돌아간 버전 기록: anthropic 2.15.0, langchain-anthropic 1.7.13, langchain-core 1.8.5, streamlit 1.67.0

### 실습 8. Streamlit Community Cloud 배포

먼저 키 노출을 점검하고 코드를 GitHub에 올립니다.

```bash
grep -rnE "sk-ant-[A-Za-z0-9_-]{20,}" *.py README.md requirements.txt
git add .
git commit -m "24: LangChain 스트리밍, ask_chain_stream, 웹 화면 엔진 선택"
git push -u origin 24
```

첫 명령은 아무것도 출력되지 않아야 합니다. 그다음 `share.streamlit.io`에서 배포합니다.

1. GitHub 계정으로 로그인하고 오른쪽 위 **Create app**을 누릅니다.
2. `Yup, I have an app`을 누르고 아래 값을 입력합니다.

| 항목           | 값                                      |
| -------------- | --------------------------------------- |
| Repository     | `devgreact/ai-chatbot-python-education` |
| Branch         | `24`                                    |
| Main file path | `streamlit_app.py`                      |

3. **Advanced settings**에서 Python 버전(기본값 3.12)을 확인하고, **Secrets** 칸에 `.streamlit/secrets.toml`의 내용(`ANTHROPIC_API_KEY = "..."`)을 붙여넣은 뒤 **Save**를 누릅니다.
4. **Deploy**를 누르고 몇 분 기다립니다.
5. 배포된 주소에서 두 엔진으로 질문하고, 스트리밍과 기억, 비용 누적을 확인합니다.

참고 문서: [앱 배포하기](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), [Secrets 관리](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management), [GitHub 계정 연결](https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started/connect-your-github-account)

주의할 점:

- Secrets에 넣은 키는 **채팅이나 README에 붙여넣지 않습니다.** 저장소에는 `secrets.toml`을 올리지 않습니다.
- 배포된 주소를 아는 사람은 누구나 챗봇을 쓸 수 있고, 비용은 키 주인에게 청구됩니다. 리허설이 끝나면 앱을 삭제하거나 Anthropic 콘솔에서 사용 한도를 낮게 설정합니다.
- 배포 화면에서 **세 칸이 모두 빨간색**(`This repository does not exist`, `This branch does not exist`, `This file does not exist`)이 나오면 브랜치나 파일 문제가 아니라 저장소를 못 찾는 것입니다. 저장소가 **비공개(Private)** 이면 클라우드에 비공개 저장소 접근 권한을 추가해야 합니다. 왼쪽 위 GitHub 사용자 이름 → Settings → Linked accounts → Source control의 `Connect here` → `Authorize streamlit` 순서입니다. 로그인한 GitHub 계정이 저장소 주인 계정인지도 확인합니다.

### 자주 발생하는 오류

| 증상                                                                              | 원인과 해결                                                                                                                                                                                        |
| --------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `"messages" is not defined`                                                       | 대화 기록 변수 이름이 다릅니다. `st.session_state.messages`를 씁니다.                                                                                                                              |
| 배포 화면의 `This repository does not exist` (브랜치·파일도 빨간색)               | 저장소를 못 찾는 상태입니다. 비공개 저장소 접근 권한(Linked accounts → Connect here → Authorize streamlit)과 로그인한 GitHub 계정을 확인합니다. 배포하려면 저장소에 대한 관리자 권한이 필요합니다. |
| 배포 로그에 `ModuleNotFoundError`                                                 | `requirements.txt`에 라이브러리가 빠졌습니다. 저장소에 올라간 `requirements.txt`를 확인하고 다시 push합니다.                                                                                       |
| 배포된 앱에서 키 오류 (`KeyError`, 인증 오류)                                     | Secrets 내용이 `ANTHROPIC_API_KEY = "..."` 모양인지 확인합니다. 배포 후 수정은 앱 설정의 `View or update your secrets`에서 합니다. 바로 적용되지 않으면 앱을 재시작합니다.                         |
| `NameError: name 'ask_chain_stream' is not defined`                               | `streamlit_app.py`의 `from chatbot import ...` 줄에 `ask_chain_stream`을 추가하지 않았습니다.                                                                                                      |
| `NameError: name 'engine' is not defined`                                         | 사이드바의 엔진 `selectbox`를 만들지 않았거나 `if prompt:`보다 아래에 있습니다.                                                                                                                    |
| 스트리밍 중 `AttributeError: 'NoneType' object has no attribute 'usage_metadata'` | `full`이 `None`인 채로 읽었습니다. `full is not None` 확인이 빠졌습니다.                                                                                                                           |
| 인증·모델·한도 오류                                                               | 브랜치 15 오류표를 확인합니다.                                                                                                                                                                     |

### 확인 문제

**문제 1.** `llm.invoke(...)`와 `llm.stream(...)`의 차이는 무엇입니까?

<details>
<summary>정답 보기</summary>

`invoke`는 답이 다 완성된 뒤 한 번에 돌려주고, `stream`은 답을 조각(`AIMessageChunk`) 단위로 하나씩 내주는 제너레이터입니다. `for`문으로 꺼내며 화면에 바로 보여 줄 수 있습니다.

</details>

**문제 2.** 체인에 `StrOutputParser`가 있을 때와 없을 때 `.stream()`이 내주는 조각의 종류는 각각 무엇입니까?

<details>
<summary>정답 보기</summary>

파서가 있으면 글(`str`), 없으면 `AIMessageChunk`입니다. 파서가 없을 때 글은 `chunk.text`로 꺼냅니다.

</details>

**문제 3.** 스트리밍 중에 Token 사용량을 얻으려면 어떻게 합니까?

<details>
<summary>정답 보기</summary>

조각(`AIMessageChunk`)은 `+`로 더할 수 있습니다. 조각을 받을 때마다 `full = full + chunk`로 이어 붙이고, 다 받은 뒤 `full.usage_metadata`에서 입력·출력 Token을 읽습니다. 처음에는 `full = None`으로 시작하고 `if full is None:`일 때 첫 조각을 그대로 넣습니다.

</details>

**문제 4.** `ask_chain_stream`이 `ask_claude_stream`과 같은 모양이어서 좋은 점은 무엇입니까?

<details>
<summary>정답 보기</summary>

둘 다 제너레이터이고 `usage` 딕셔너리에 Token을 담아 주므로, 웹 화면에서 `st.write_stream(...)`에 넣는 함수만 바꾸면 나머지 코드(오류 처리, 비용 계산)를 고치지 않고 엔진을 바꿀 수 있습니다.

</details>

**문제 5.** 배포할 때 `secrets.toml`을 GitHub에 올리지 않고 API 키를 클라우드에 전달하려면 어떻게 합니까?

<details>
<summary>정답 보기</summary>

배포 화면의 Advanced settings에 있는 **Secrets** 칸에 `secrets.toml`의 내용을 붙여넣고 Save를 누릅니다. 코드는 로컬에서와 똑같이 `st.secrets["ANTHROPIC_API_KEY"]`로 읽습니다. 배포 후 수정은 앱 설정의 `View or update your secrets`에서 합니다.

</details>

**문제 6.** 배포된 챗봇을 리허설이 끝난 뒤에도 그대로 두면 어떤 위험이 있습니까?

<details>
<summary>정답 보기</summary>

주소를 아는 사람은 누구나 챗봇을 쓸 수 있고, 그 비용은 Secrets에 넣은 API 키의 주인에게 청구됩니다. 리허설이 끝나면 앱을 삭제하거나, Anthropic 콘솔에서 사용 한도를 낮게 설정합니다.

</details>

### 핵심 정리

- `llm.stream()`과 `chain.stream()`은 답을 조각 단위로 내주는 제너레이터입니다. 글은 `.text`로 꺼냅니다.
- 파서가 있으면 조각이 글(`str`), 없으면 `AIMessageChunk`입니다.
- `AIMessageChunk`는 `+`로 이어 붙일 수 있고, 이어 붙이면 `usage_metadata`로 Token 수를 얻습니다.
- `ask_chain_stream`은 `ask_claude_stream`과 같은 모양이라 `st.write_stream`에 바로 넣을 수 있고, 사이드바 `selectbox`로 엔진을 바꿔 비교합니다.
- 배포는 코드를 GitHub에 push → Community Cloud에서 저장소, 브랜치, 파일 경로 지정 → Secrets에 키 입력 순서로 합니다. 비밀 파일은 저장소에 올리지 않습니다.
- 배포된 앱은 주소를 아는 누구나 쓸 수 있으니 리허설 뒤 삭제하거나 사용 한도를 걸어 둡니다.
- 다음 브랜치(25)에서는 Memory의 원리를 배웁니다.
