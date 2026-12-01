## 15. API Key + Claude 첫 호출

> 브랜치: `15` / 학습 시간: 3시간

### 목표

- API Key가 무엇인지 알고, **사용 한도를 먼저 정한 뒤** 키를 발급받습니다.
- 키를 코드가 아니라 `.streamlit/secrets.toml`에 두고 **Git에 올라가지 않는지** 확인합니다.
- `anthropic` 패키지로 터미널에서 **진짜 Claude에게 질문하고 답을 받습니다.**
- 응답에서 답변 글, 멈춘 이유, Token 사용량을 꺼내 읽습니다.
- API 오류를 종류별로 처리하고, 모델 이름과 단가를 공식 문서로 확인합니다.

### 핵심 개념

| 개념                          | 설명                                                                                                    |
| ----------------------------- | ------------------------------------------------------------------------------------------------------- |
| API                           | 프로그램이 다른 서버에 요청을 보내고 답을 받는 창구입니다.                                              |
| 요청 / 응답                   | 우리가 서버로 보내는 메시지 / 서버가 돌려주는 결과 (답변, Token 사용량 등)                              |
| API Key                       | "이 요청은 내 계정에서 보낸 것"임을 증명하는 비밀 문자열입니다. 비밀번호처럼 다룹니다.                  |
| 사용 한도                     | 한 달에 쓸 수 있는 최대 금액입니다. 한도에 도달하면 요청이 막힙니다.                                    |
| `.streamlit/secrets.toml`     | 키 같은 비밀 값을 두는 파일입니다. `.gitignore`에 등록되어 Git에 올라가지 않습니다.                     |
| TOML                          | `이름 = "값"` 모양의 설정 파일 형식입니다.                                                              |
| `tomllib`                     | TOML을 읽는 파이썬 기본 모듈입니다. 파일을 `"rb"`(바이너리 읽기)로 열어야 합니다.                       |
| `anthropic` 패키지            | Claude API를 함수 호출로 쓰게 해 주는 공식 파이썬 패키지(SDK)입니다.                                    |
| `client.messages.create(...)` | Claude에게 요청을 보내는 함수입니다. `model`, `max_tokens`, `messages`가 필요합니다.                    |
| `max_tokens`                  | 답변으로 받을 최대 Token 수입니다. 넘으면 답이 잘립니다.                                                |
| `response.content[0].text`    | 응답에서 답변 글을 꺼내는 방법입니다.                                                                   |
| `response.usage`              | 이번 호출에 쓰인 입력 Token 수(`input_tokens`)와 출력 Token 수(`output_tokens`)                         |
| `stop_reason`                 | 답이 멈춘 이유. `end_turn`은 정상 종료, `max_tokens`는 길이 제한으로 잘림                               |
| `try` / `except` 순서         | 위에서부터 검사해 처음 맞는 것 하나만 실행합니다. 구체적인 오류 종류를 위에, 넓은 종류를 아래에 둡니다. |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 15
git branch
```

예상 결과:

```text
On branch 14
nothing to commit, working tree clean
Switched to a new branch '15'
  01
  ...
  14
* 15
  main
```

### 실습 2. Console에서 사용 한도 설정과 API Key 발급

이번 실습은 브라우저에서만 합니다. 코드는 없습니다.

**A. 사용 한도 먼저**

1. `https://platform.claude.com/settings/spend-limits`를 엽니다.
2. **Monthly spend limit** 옆의 **Adjust limit** 또는 **Set limit**을 눌러 한도를 정합니다. 연습용이므로 작은 금액을 권합니다. 한도는 현재 등급(tier)의 상한을 넘을 수 없습니다.
3. 설정한 한도에 도달하면 요청이 HTTP 400 `invalid_request_error`로 돌아오고, 메시지는 `You have reached your specified API usage limits.`로 시작합니다.

**B. API Key 발급**

1. `platform.claude.com/settings/keys`에서 **Create key**를 누릅니다.
2. "Where does your code run?"을 묻는 창이 나오면 **Somewhere else**(API 키 사용)를 고릅니다.

| 선택지                                         | 우리 프로젝트에 맞나요?                                       |
| ---------------------------------------------- | ------------------------------------------------------------- |
| Your own machine (`ant` CLI 로그인, 키 불필요) | 아니요. 키를 `secrets.toml`에 넣는 방식이 아닙니다.           |
| Cloud or Kubernetes                            | 아니요. AWS·Google Cloud 같은 클라우드 연결용입니다.          |
| CI pipeline                                    | 아니요. 자동 빌드 환경용입니다.                               |
| **Somewhere else**                             | **예.** Streamlit 앱과 배포(브랜치 24)는 API 키로 인증합니다. |

3. 키 이름(예: `ai-chat-studio-dev`), **Expires**(교육 기간 끝, 나중에 변경 불가), **Linked account**(본인 이름 옆 `(you)`), **Scope**(기본값)를 정합니다.
4. 전체 키는 **딱 한 번만** 표시됩니다. 복사해서 3단계에서 `secrets.toml`에 붙여넣습니다.

> 키는 채팅, 코드 파일, README, 메모 파일에 **절대** 적지 않습니다.

출처: [Rate limits](https://platform.claude.com/docs/en/api/rate-limits), [Get your Claude API key](https://platform.claude.com/docs/en/get-api-key)

### 실습 3. secrets.toml에 키 저장하고 Git에 안 올라가는지 확인

프로젝트 최상위 폴더에 `.streamlit` 폴더를 만들고 그 안에 `secrets.toml`을 만듭니다. `여기에_발급받은_키`는 실제 키로 바꿉니다. 큰따옴표는 지우지 않습니다.

```toml
# 이 파일은 Git에 올리지 않습니다 (.gitignore에 등록되어 있음)
ANTHROPIC_API_KEY = "여기에_발급받은_키"
```

Git이 이 파일을 무시하는지 확인합니다.

```bash
git check-ignore -v .streamlit/secrets.toml
git status
```

예상 결과(줄 번호는 다를 수 있습니다):

```text
.gitignore:10:.streamlit/secrets.toml   .streamlit/secrets.toml

On branch 15
nothing to commit, working tree clean
```

키를 **출력하지 않고** 점검합니다. 터미널에서 `python`을 입력해 한 줄씩 입력합니다.

```python
import tomllib
with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

key = secrets["ANTHROPIC_API_KEY"]
key.startswith("sk-ant-")
len(key) > 20
exit()
```

예상 결과:

```text
>>> key.startswith("sk-ant-")
True
>>> len(key) > 20
True
```

`startswith("글자")`는 문자열이 그 글자로 시작하면 `True`입니다. `print(key)`를 쓰지 않는 것이 핵심입니다. 키가 화면과 터미널 기록에 남지 않게 하기 위해서입니다.

### 질문과 답변

**Q. 파이썬에서는 어떻게 키 관리를 하나?**

**A.** 파이썬 언어에 정해진 키 관리 기능이 따로 있는 것은 아니고, 널리 쓰는 방식이 있습니다. 공통 원칙은 **키를 코드에 직접 쓰지 않고, 코드 바깥에 두고 실행할 때 읽어 오는 것**입니다.

| 방식                                  | 읽는 법                           | 특징                                                                                                                       |
| ------------------------------------- | --------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| 환경 변수                             | `os.environ["ANTHROPIC_API_KEY"]` | 가장 기본적인 방식입니다. 터미널에서 `export ANTHROPIC_API_KEY="..."`로 설정하고, 그 터미널 창에서만 유효합니다.           |
| 설정 파일 (`.env`, `secrets.toml` 등) | 파일을 읽어서 사용                | `.gitignore`에 넣어 Git에 안 올라가게 합니다. 우리 프로젝트는 `.streamlit/secrets.toml`을 씁니다.                          |
| 비밀 관리 서비스                      | 서비스가 제공하는 방법            | 실제 운영에서 쓰는 방식입니다. 우리 프로젝트에서는 Streamlit Community Cloud의 Secrets 화면이 이 역할을 합니다(브랜치 24). |
| 코드에 직접 쓰기                      | `key = "sk-ant-..."`              | **절대 금지**입니다. Git으로 GitHub에 올라가면 유출됩니다.                                                                 |

```python
import os

key = os.environ["ANTHROPIC_API_KEY"]   # 없으면 KeyError
key = os.getenv("ANTHROPIC_API_KEY")    # 없으면 None
```

Anthropic SDK는 `ANTHROPIC_API_KEY` 환경 변수를 자동으로 읽습니다. 우리가 `secrets.toml`을 쓰는 이유는 ① Streamlit과 한 세트(로컬은 파일, 배포는 Secrets 화면, 코드는 `st.secrets[...]`), ② 터미널을 껐다 켜도 남고, ③ `.gitignore` 보호가 이미 되어 있기 때문입니다. 다만 공식 문서는 키를 일반 텍스트 파일이 아니라 비밀 관리 서비스에 두라고도 권합니다. 지금의 `secrets.toml`은 내 컴퓨터에서만 쓰는 학습·개발용 타협이고, 실제 운영에서는 비밀 관리 서비스가 더 안전합니다.

출처: [Get your Claude API key](https://platform.claude.com/docs/en/get-api-key)

**Q. yaml이 뭐지?**

**A.** YAML(야믈)은 설정 값을 사람이 읽기 쉽게 적는 파일 형식입니다. JSON, TOML과 같은 종류이고 확장자는 `.yaml` 또는 `.yml`입니다. 같은 내용을 세 형식으로 적으면 이렇게 다릅니다.

```json
{ "name": "홍길동", "tags": ["a", "b"] }
```

```toml
name = "홍길동"
tags = ["a", "b"]
```

```yaml
name: 홍길동
tags:
  - a
  - b
```

| 형식 | 모양                             | 우리 프로젝트에서                |
| ---- | -------------------------------- | -------------------------------- |
| JSON | 중괄호 `{}`와 따옴표             | `chat_history.json` (브랜치 11)  |
| TOML | `이름 = "값"`                    | `.streamlit/secrets.toml` (지금) |
| YAML | `이름: 값`, 들여쓰기로 구조 표현 | 지금은 쓰지 않음                 |

YAML은 들여쓰기(공백, 탭 아님)로 구조를 나타내고, 리스트는 `- 항목`으로 적습니다. GitHub Actions, Docker Compose, 쿠버네티스 같은 도구의 설정 파일에 많이 쓰입니다. 이 과정에서 따로 배우지 않습니다.

**Q. toml이 뭐지?**

**A.** TOML(토믈)은 설정 값을 `이름 = 값` 모양으로 적는 파일 형식입니다. "Tom's Obvious, Minimal Language"의 줄임말이고 확장자는 `.toml`입니다. 최소한의 규칙만 두어 사람이 읽고 쓰기 쉽습니다.

```toml
# 이 줄은 주석입니다 (# 로 시작)

name = "홍길동"          # 글자는 큰따옴표
age = 30                 # 숫자는 따옴표 없이
is_admin = false         # 참/거짓은 true, false (소문자)
tags = ["a", "b"]        # 리스트는 대괄호

[database]               # 대괄호 제목으로 묶음(섹션)을 만듭니다
host = "localhost"
port = 5432
```

| 규칙            | 설명                                                                    |
| --------------- | ----------------------------------------------------------------------- |
| `이름 = 값`     | 등호 양옆 공백은 있어도 되고 없어도 됩니다.                             |
| 글자는 큰따옴표 | 따옴표를 빼면 오류(`TOMLDecodeError`)입니다.                            |
| 주석은 `#`      | 파이썬 주석과 같습니다.                                                 |
| `[제목]`        | 값들을 묶음으로 나눕니다. 파이썬에서는 딕셔너리 안의 딕셔너리가 됩니다. |

`tomllib`이 TOML을 딕셔너리로 바꿔 주므로 `secrets["ANTHROPIC_API_KEY"]`처럼 딕셔너리 읽기로 꺼냅니다. `tomllib`은 파이썬 3.11부터 기본으로 들어 있습니다.

### 실습 4. anthropic 패키지 설치와 requirements.txt

가상환경이 켜져 있는지(`(.venv)`) 확인한 뒤 설치합니다.

```bash
pip install anthropic
pip show anthropic
python -c "import anthropic; print(anthropic.__version__)"
```

예상 결과(버전 숫자는 설치 시점에 따라 다를 수 있습니다):

```text
Name: anthropic
Version: 2.15.0
Summary: The official Python library for the anthropic API
...
2.15.0
```

`requirements.txt`의 `streamlit` 아래에 한 줄을 추가합니다.

```text
streamlit
anthropic
```

`python -c "코드"`는 파일을 만들지 않고 한 줄짜리 코드를 바로 실행합니다. `requirements.txt`에 적으면 다른 컴퓨터나 배포 서버에서 같은 패키지를 한 번에 설치할 수 있습니다. 버전 고정은 브랜치 24에서 `pip freeze`로 합니다.

### 실습 5. 터미널에서 Claude 첫 호출

프로젝트 최상위 폴더에 `claude_hello.py`를 만듭니다.

```python
# Claude 첫 호출 (터미널 실습)

import tomllib
import anthropic

# 1. secrets.toml에서 키 읽기 (키는 화면에 출력하지 않습니다)
with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

# 2. 클라이언트 만들기
client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

# 3. 요청 보내기
response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=200,
    messages=[
        {"role": "user", "content": "안녕! 한 문장으로 자기소개를 해 줘."},
    ],
)

# 4. 답변 글 꺼내서 출력하기
print(response.content[0].text)
```

실행(프로젝트 최상위 폴더에서):

```bash
python claude_hello.py
```

예상 결과(답변은 Claude가 매번 새로 만들어서 실행할 때마다 다릅니다):

```text
안녕하세요! 저는 Claude이고, 궁금한 것을 도와드리는 AI 어시스턴트예요.
```

- `model`: 어떤 Claude 모델에게 물을지. 이번에는 `"claude-haiku-5-5"`를 씁니다.
- `max_tokens`: 답변의 최대 Token 수입니다. 이 길이에 도달하면 답이 중간에서 끊깁니다.
- `messages`: 브랜치 07에서 만든 `{"role": "user", "content": "..."}` 리스트와 같은 모양입니다. 앞으로 웹 챗봇의 `st.session_state["messages"]`를 이 자리에 그대로 넘깁니다.
- `response.content[0].text`: 응답의 `content`는 리스트이고, 첫 칸 `[0]`의 `.text`가 답변 글입니다.
- 키 파일 경로가 현재 위치 기준이라서 프로젝트 최상위 폴더에서 실행해야 합니다.
- 여러 줄로 나눈 함수 호출은 괄호 안에서 줄을 바꿔도 되고, 마지막 값 뒤의 `,`도 허용됩니다.

### 질문과 답변

**Q. `"rb"`는 뭔가?**

**A.** `open(파일, "rb")`의 `"rb"`는 파일을 여는 방식(모드)입니다. `r`은 **r**ead(읽기), `b`는 **b**inary(바이너리, 글자로 바꾸지 않은 원본 바이트)입니다.

| 모드                   | 읽으면                                              | 예                            |
| ---------------------- | --------------------------------------------------- | ----------------------------- |
| `"r"` (글자 모드)      | 파이썬이 `encoding="utf-8"`로 글자로 바꿔서 줍니다. | `"안녕"`                      |
| `"rb"` (바이너리 모드) | 바꾸지 않고 바이트 그대로 줍니다.                   | `b'\xec\x95\x88\xeb\x85\x95'` |

```python
"안녕".encode("utf-8")
len("안녕".encode("utf-8"))
```

```text
b'\xec\x95\x88\xeb\x85\x95'
6
```

한글 한 글자가 3바이트라서 두 글자가 6바이트입니다. `b'...'`는 글자가 아니라 바이트라는 표시입니다. `tomllib`은 파일을 직접 UTF-8로 해석하도록 설계되어 있어서 원본 바이트를 받아야 합니다. `"r"`로 열면 `TypeError: File must be opened in binary mode`가 납니다. 인코딩 지정(`encoding=...`)은 바이너리 모드에서는 쓰지 않습니다. 글자 파일(`memo.txt`, `chat_history.json`)은 `"r"`, `"w"`, `"a"` + `encoding="utf-8"`, TOML 파일과 이미지·PDF처럼 글자가 아닌 파일은 `"rb"`, `"wb"`를 씁니다.

### 실습 6. 응답 구조 읽기

`claude_hello.py`를 아래 코드로 바꿉니다.

```python
# Claude 응답 구조 살펴보기 (터미널 실습)

import tomllib
import anthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=200,
    messages=[
        {"role": "user", "content": "Token이 뭔지 두 문장으로 설명해 줘."},
    ],
)

print("답변:", response.content[0].text)
print("모델:", response.model)
print("멈춘 이유:", response.stop_reason)
print("입력 Token:", response.usage.input_tokens)
print("출력 Token:", response.usage.output_tokens)
```

`max_tokens=200` 실행 결과(답변 내용과 Token 수는 실행할 때마다 다릅니다):

```text
답변: Token은 AI 언어 모델이 텍스트를 처리할 때 사용하는 최소 단위로, 단어, 형태소, 글자 조각 등이 될 수 있습니다. 모델은 입력 문장을 이러한 토큰들로 나눈 뒤 숫자로 바꿔서 계산하고, 그 결과를 다시 토큰 단위로 생성해 텍스트를 만듭니다.
모델: claude-haiku-5-5
멈춘 이유: end_turn
입력 Token: 31
출력 Token: 148
```

답을 일부러 자르는 실험: `max_tokens=20`으로 바꿔 실행합니다.

```text
답변: Token은 AI 언어 모델이 텍스트를
모델: claude-haiku-5-5
멈춘 이유: max_tokens
입력 Token: 31
출력 Token: 20
```

| 꺼내는 법                      | 뜻                                                       |
| ------------------------------ | -------------------------------------------------------- |
| `response.content[0].text`     | 답변 글                                                  |
| `response.model`               | 실제로 답한 모델 이름                                    |
| `response.stop_reason`         | `end_turn`(정상 종료) / `max_tokens`(길이 제한으로 잘림) |
| `response.usage.input_tokens`  | 입력 Token 수                                            |
| `response.usage.output_tokens` | 출력 Token 수                                            |

- 두 문장 답변이 한글 글자로는 130자 안팎인데 출력 Token은 148개입니다. **Token 수와 글자 수는 다릅니다.**
- `max_tokens`가 작으면 비용은 줄지만 답이 문장 중간에서 잘릴 수 있습니다.
- 비용은 입력 Token과 출력 Token의 양으로 계산됩니다. 이 두 숫자가 진짜 비용 계산의 재료입니다.
- 실험 후에는 `max_tokens=200`으로 되돌립니다.

### 실습 7. 오류 처리 (최종 코드)

아래가 이 브랜치의 **최종 `claude_hello.py` 전체 코드**입니다.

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
    print("답변:", response.content[0].text)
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

예상 결과:

```text
정상:                답변: 안녕하세요! 반가워요.        (내용은 매번 다름)

실험 A (모델 이름 model="claude-haiku-9-9"):
                     모델 이름을 찾을 수 없어요. model 값을 확인해 주세요.

실험 B (키 api_key="sk-ant-wrong-key"):
                     키가 올바르지 않아요. secrets.toml의 키를 확인해 주세요.
```

실험 후에는 모델 이름과 `api_key=secrets["ANTHROPIC_API_KEY"]`를 꼭 원래대로 되돌립니다.

| 오류 종류             | 의미                                                                         |
| --------------------- | ---------------------------------------------------------------------------- |
| `AuthenticationError` | 키가 틀렸습니다. (HTTP 401)                                                  |
| `NotFoundError`       | 모델 이름 등을 찾을 수 없습니다. (HTTP 404)                                  |
| `BadRequestError`     | 요청이 잘못되었습니다. 사용 한도에 도달했을 때도 이 오류(HTTP 400)로 옵니다. |
| `APIConnectionError`  | 서버에 연결하지 못했습니다. (인터넷, 방화벽 등)                              |
| `APIStatusError`      | 그 밖의 상태 코드 오류 전체를 아우르는 상위 종류입니다.                      |

`except`는 위에서 아래로 검사해서 **처음 맞는 것 하나만** 실행합니다. `AuthenticationError`, `NotFoundError`, `BadRequestError`는 `APIStatusError`의 하위 종류라서, 상위 종류를 맨 위에 두면 모든 오류가 거기서 걸려 구체적인 안내가 실행되지 않습니다. 구체적인 것을 위에, 넓은 것을 아래에 둡니다. `APIConnectionError`는 서버에 닿지 못한 경우라 `APIStatusError`의 하위 종류가 아닙니다. 이 구조는 브랜치 17에서 웹 챗봇에 그대로 재사용합니다.

### 실습 8. 모델 이름과 단가를 공식 문서로 확인

공식 가격 문서 기준 단가입니다. 가격은 바뀔 수 있으니 공식 문서가 기준입니다.

| 모델       | API ID              | 입력 (100만 Token당)                | 출력 (100만 Token당)                |
| ---------- | ------------------- | ----------------------------------- | ----------------------------------- |
| Haiku 5.5  | `claude-haiku-5-5`  | $0.10 (프롬프트 100,000 Token 이하) | $0.50 (프롬프트 100,000 Token 이하) |
| Sonnet 5.5 | `claude-sonnet-5-5` | $2                                  | $10                                 |
| Opus 5.5   | `claude-opus-5-5`   | $4                                  | $20                                 |

- Haiku 5.5는 프롬프트가 100,000 Token을 넘으면 입력 $0.50, 출력 $2.50으로 올라갑니다. 높은 단가는 그 요청 전체에 적용됩니다. 우리 챗봇 질문은 100,000 Token에 한참 못 미치므로 $0.10 / $0.50 구간입니다.
- 입력과 출력 Token은 단가가 서로 다르고, 출력이 입력의 약 5배입니다.
- `chatbot.py`의 `calculate_cost` 기본값(`0.10`, `0.50`)이 Haiku 5.5의 100,000 Token 이하 구간 단가와 같습니다.

`chatbot.py`의 `calculate_cost`에서 주석 한 줄을 고쳤습니다. 코드는 그대로입니다.

```python
def calculate_cost(input_tokens, output_tokens, input_price=0.10, output_price=0.50):
    # 단가: 100만 Token당 달러. Claude Haiku 5.5의 입력 100,000 Token 이하 구간 기준 (공식 가격 문서에서 확인)
    return (input_tokens * input_price + output_tokens * output_price) / 1000000
```

6단계의 입력 31 Token, 출력 148 Token으로 계산합니다.

```python
from chatbot import calculate_cost
calculate_cost(31, 148)
calculate_cost(31, 148, 2, 10)
calculate_cost(31, 148, 4, 20)
```

```text
7.709999999999999e-05
0.001542
0.003084
```

| 모델       | 같은 요청(입력 31, 출력 148)의 비용 |
| ---------- | ----------------------------------- |
| Haiku 5.5  | $0.00007710                         |
| Sonnet 5.5 | $0.00154200 (Haiku의 약 20배)       |
| Opus 5.5   | $0.00308400 (Haiku의 약 40배)       |

`7.709999999999999e-05`는 `0.0000771`에 컴퓨터 계산 오차가 섞인 지수 표기이고, `e-05`는 소수점을 왼쪽으로 5칸 옮긴다는 뜻입니다. 화면에는 `f"{값:.8f}"`로 `0.00007710`처럼 보여 줍니다. 계산식은 `(입력 Token × 입력 단가 + 출력 Token × 출력 단가) ÷ 1,000,000`입니다. 모델에 따라 같은 요청의 비용이 크게 다르므로, 실습 기본 모델로 가장 저렴한 Haiku 5.5를 씁니다. 지금까지 챗봇 화면에서 쓰던 `len(question)`(글자 수) 계산은 어림값이었고, 진짜 Token 수는 `response.usage`에서 얻습니다. 이를 챗봇 화면에 연결하는 것은 브랜치 16~17에서 합니다.

출처: [Pricing](https://platform.claude.com/docs/en/about-claude/pricing), [Models overview](https://platform.claude.com/docs/en/about-claude/models/overview)

### 자주 발생하는 오류

| 증상                                                                   | 원인과 해결                                                                               |
| ---------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| `FileNotFoundError: ... secrets.toml`                                  | 프로젝트 최상위 폴더가 아닌 곳에서 실행했습니다. `cd`로 이동합니다.                       |
| `ModuleNotFoundError: No module named 'anthropic'`                     | 가상환경이 꺼져 있습니다. `source .venv/Scripts/activate` 후 다시 실행합니다.             |
| `tomllib.TOMLDecodeError`                                              | `secrets.toml`의 큰따옴표가 빠졌거나 형식이 틀렸습니다.                                   |
| `KeyError: 'ANTHROPIC_API_KEY'`                                        | `secrets.toml`의 이름 철자(대소문자, 밑줄)가 다릅니다.                                    |
| `TypeError: File must be opened in binary mode`                        | `tomllib.load`용 파일을 `"r"`로 열었습니다. `"rb"`로 엽니다.                              |
| `anthropic.AuthenticationError` (401)                                  | 키가 틀렸거나 잘못 복사됐습니다. 따옴표·공백을 확인하고 필요하면 새 키를 발급합니다.      |
| `anthropic.NotFoundError`                                              | 모델 이름 철자가 틀렸습니다. `"claude-haiku-5-5"`를 확인합니다.                           |
| `BadRequestError` + `You have reached your specified API usage limits` | 설정한 사용 한도에 도달했습니다. Console의 Spend limits에서 확인합니다.                   |
| `anthropic.APIConnectionError`                                         | 인터넷 연결, 방화벽, 프록시를 확인합니다.                                                 |
| `AttributeError: 'list' object has no attribute 'text'`                | `response.content.text`처럼 `[0]`을 빼먹었습니다. `response.content[0].text`입니다.       |
| 답이 중간에 끊김                                                       | `max_tokens`가 작습니다. `stop_reason`이 `max_tokens`인지 확인하고 값을 키웁니다.         |
| 모든 오류가 마지막 `APIStatusError` 안내로만 나옴                      | `APIStatusError`를 맨 위에 두었습니다. 구체적인 종류를 위에 둡니다.                       |
| `git status`에 `.streamlit/`이 보임                                    | `.gitignore`에 `.streamlit/secrets.toml`이 없습니다. 커밋하지 말고 바로 확인합니다.       |
| 키가 Git에 올라감                                                      | 즉시 Console에서 그 키를 삭제하고 새로 발급합니다. 올라간 키는 이미 노출된 것으로 봅니다. |

### 확인 문제

**문제 1.** API Key를 코드 안에 `key = "sk-ant-..."`처럼 직접 쓰면 안 되는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

코드는 Git으로 GitHub에 올라가고, 키가 올라가면 누구나 내 계정으로 요금이 청구되는 요청을 보낼 수 있기 때문입니다. 키는 `.streamlit/secrets.toml`처럼 `.gitignore`에 등록된 파일에 둡니다.

</details>

**문제 2.** `tomllib.load(file)`을 쓰려면 파일을 어떤 모드로 열어야 합니까?

<details>
<summary>정답 보기</summary>

`"rb"` (바이너리 읽기) 입니다. `tomllib`이 파일을 직접 UTF-8로 해석하도록 설계되어 있어 원본 바이트를 받아야 하기 때문입니다.

</details>

**문제 3.** `response.stop_reason`이 `"max_tokens"`이면 어떤 일이 일어난 것입니까?

<details>
<summary>정답 보기</summary>

답변이 `max_tokens` 한도에 도달해서 문장 중간에 잘렸다는 뜻입니다. 정상 종료는 `"end_turn"`입니다.

</details>

**문제 4.** `except anthropic.APIStatusError`를 `except anthropic.AuthenticationError`보다 위에 두면 안 되는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

`AuthenticationError`는 `APIStatusError`의 하위 종류라서, 상위 종류를 위에 두면 키 오류도 그 줄에서 먼저 걸려 구체적인 안내가 실행되지 않기 때문입니다. `except`는 위에서부터 처음 맞는 것 하나만 실행합니다.

</details>

**문제 5.** 입력 Token 100, 출력 Token 200일 때 Haiku 5.5(입력 $0.10, 출력 $0.50, 100만 Token당)의 비용은 얼마입니까?

<details>
<summary>정답 보기</summary>

`(100 × 0.10 + 200 × 0.50) ÷ 1,000,000 = 110 ÷ 1,000,000 = 0.00011` 달러입니다. `$0.00011000`으로 표시합니다.

</details>

**문제 6.** 응답에서 입력·출력 Token 수는 어디에서 꺼냅니까?

<details>
<summary>정답 보기</summary>

`response.usage.input_tokens`와 `response.usage.output_tokens` 입니다.

</details>

### 핵심 정리

- API Key는 비밀번호와 같습니다. **사용 한도를 먼저 정하고** 키를 만들며, 키는 코드가 아니라 `.streamlit/secrets.toml`에만 둡니다. 이 파일이 Git에 안 올라가는지 `git check-ignore`로 확인합니다.
- `anthropic.Anthropic(api_key=...)`로 클라이언트를 만들고 `client.messages.create(model, max_tokens, messages)`로 요청합니다. `messages`는 브랜치 07의 메시지 모양과 같습니다.
- 답변은 `response.content[0].text`, 멈춘 이유는 `response.stop_reason`, Token 사용량은 `response.usage`에서 꺼냅니다.
- Token 수는 글자 수와 다릅니다. 비용은 입력 Token과 출력 Token의 양으로 계산되고, 출력 단가가 더 비쌉니다.
- 오류는 `try` / `except`로 종류별로 처리하고, 구체적인 종류를 위에 둡니다.
- Haiku 5.5(`claude-haiku-5-5`)는 입력 $0.10, 출력 $0.50(100만 Token당, 프롬프트 100,000 Token 이하)이며 `calculate_cost` 기본값과 같습니다. 가격은 공식 가격 문서가 기준입니다.
- 아직 챗봇 화면은 규칙표 답변입니다. Claude를 화면에 연결하는 것은 브랜치 16~17에서 합니다.
