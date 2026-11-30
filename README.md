# AI Chat Studio Python

프로그래밍 경험이 없는 교육생을 위한 **137시간 AI 챗봇 및 AI 에이전트 개발 교육** 프로젝트입니다.
Python과 Streamlit으로 하나의 AI 챗봇 서비스를 처음부터 단계적으로 발전시키고, 최종적으로 인터넷에 배포합니다.

## 프로젝트 정보

| 항목          | 내용                                         |
| ------------- | -------------------------------------------- |
| 교육 시간     | 137시간                                      |
| 교육 방식     | 프로젝트 기반 실습 (작은 단계로 나누어 진행) |
| 개발 언어     | Python 3.12                                  |
| 화면 개발     | Streamlit                                    |
| AI 모델       | Anthropic Claude                             |
| AI 프레임워크 | LangChain, LangGraph                         |
| 데이터베이스  | Supabase PostgreSQL                          |
| 배포          | Streamlit Community Cloud                    |

## 브랜치 구성

각 브랜치는 이전 단계까지의 코드를 모두 포함하며, 브랜치마다 실행 가능한 프로젝트입니다.

| 브랜치 | 주제                                                | 시간 |
| ------ | --------------------------------------------------- | ---- |
| 01     | 개발 환경 + 첫 Python 프로그램                      | 3    |
| 02     | AI 기초(LLM, 챗봇 원리, API, Token) + Git 기본 흐름 | 2.5  |
| 03     | 변수·문자열·숫자                                    | 2.5  |
| 04     | 조건문                                              | 2.5  |
| 05     | 반복문                                              | 2.5  |
| 06     | 리스트                                              | 2.5  |
| 07     | 딕셔너리                                            | 2.5  |
| 08     | 함수                                                | 3    |
| 09     | 터미널 모의 챗봇 완성                               | 2.5  |
| 10     | 모듈·import와 예외 처리                             | 2.5  |
| 11     | JSON·파일 저장                                      | 2.5  |
| 12     | Streamlit 시작                                      | 2.5  |
| 13     | Session State                                       | 2.5  |
| 14     | Streamlit 채팅 화면                                 | 2.5  |
| 15     | API Key 보관 + Claude 첫 호출                       | 3    |
| 16     | 메시지 구조 + Token·비용 확인                       | 2.5  |
| 17     | Claude를 챗봇 화면에 연결                           | 2.5  |
| 18     | Prompt Engineering                                  | 3    |
| 19     | Context Engineering                                 | 2.5  |
| 20     | Generator와 yield                                   | 2    |
| 21     | write_stream 적용                                   | 2    |
| 22     | LangChain 시작                                      | 2.5  |
| 23     | PromptTemplate, OutputParser, LCEL                  | 2.5  |
| 24     | LangChain stream 적용 + 배포 리허설                 | 2.5  |
| 25     | Memory 원리                                         | 2    |
| 26     | 기록 제한과 새 대화                                 | 2    |
| 27     | DB 개념 + Supabase 테이블                           | 2.5  |
| 28     | SQL 기초                                            | 2.5  |
| 29     | Python SDK로 대화 저장·조회·삭제                    | 2.5  |
| 30     | 로그인·사용자별 데이터 분리                         | 2    |
| 31     | Structured Output                                   | 3    |
| 32     | Generative UI                                       | 2.5  |
| 33     | Tool Calling 기초                                   | 3    |
| 34     | 여러 도구와 오류 처리                               | 2.5  |
| 35     | RAG 개념 + 문서 로드·분할                           | 3    |
| 36     | Embedding과 pgvector 저장                           | 3    |
| 37     | 유사도 검색과 답변 생성                             | 2.5  |
| 38     | 출처 표시·검색 실패 처리                            | 2.5  |
| 39     | Multimodal (선택)                                   | 2    |
| 40     | Workflow + LangGraph 기초                           | 2.5  |
| 41     | 조건 분기·반복                                      | 2.5  |
| 42     | AI Agent                                            | 3.5  |
| 43     | Sub-Agent 최소 구조                                 | 3    |
| 44     | LangSmith Tracing·비용 확인                         | 2    |
| 45     | Evaluation·Guardrails·Prompt Injection              | 2    |
| 46     | MCP (강사 시연)                                     | 2    |
| 47     | 최종 프로젝트 기획·설계                             | 3    |
| 48     | 최종 프로젝트 구현 I                                | 5    |
| 49     | 최종 프로젝트 구현 II                               | 5    |
| 50     | 점검·README·시연 준비                               | 3    |
| 51     | 배포·오류 해결·시연                                 | 5    |
| 합계   |                                                     | 137  |

## 브랜치 사용 방법

특정 단원의 코드를 보려면 해당 브랜치로 이동합니다.

- 브랜치 이동: `git switch 02`
- 현재 브랜치 확인: `git branch`

## 보안 주의

API Key와 비밀번호는 절대 Git에 올리지 않습니다. `.env`, `.streamlit/secrets.toml` 파일은 `.gitignore`로 제외되어 있습니다.

## 단원별 교재

각 브랜치의 교육이 끝날 때마다 아래에 해당 단원의 교재가 추가됩니다.
수업 중 나온 질문은 **질문이 나온 순서대로, 해당 단계 바로 뒤에** 정리되어 있습니다.

---

## 브랜치 01. 개발 환경 + 첫 Python 프로그램 (3시간)

### 학습 목표

- 개발 도구(Git, VSCode, Git Bash, Python 3.12)를 준비한다.
- GitHub 저장소를 만들고 첫 커밋을 올린다.
- 프로젝트 전용 가상환경을 만들고 활성화한다.
- 첫 Python 프로그램을 작성하고 실행한다.

### 1. 개발 도구 준비

Git, VSCode, Git Bash는 이미 설치된 것을 사용합니다. Python은 **3.12.10**을 새로 설치했습니다.
PC에 3.14가 있어도 삭제하지 않고 함께 둡니다. 배포할 Streamlit Community Cloud에서 3.14가 일부 라이브러리와 맞지 않는 문제가 있어, 이 교육에서는 **3.12로 통일**합니다.

확인 명령어:

```bash
git --version
code --version
py -0p
py -3.12 --version
```

### 2. 저장소 만들기

1. 프로젝트 폴더 `ai-chatbot-python-education`을 만들고 VSCode로 엽니다.
2. GitHub에서 비어 있는 저장소를 만듭니다. (README, .gitignore를 미리 추가하지 않습니다.)
3. `git init -b main`으로 저장소를 시작하고, `.gitignore`와 `README.md`를 만들어 첫 커밋을 올립니다.

핵심 개념:

| 개념         | 뜻                                                          |
| ------------ | ----------------------------------------------------------- |
| `git add`    | 저장할 파일을 담는다                                        |
| `git commit` | 담은 내용을 이력으로 기록한다                               |
| `git push`   | 내 PC의 이력을 GitHub로 올린다                              |
| `.gitignore` | Git이 추적하지 않을 파일 목록 (API Key, 가상환경 등을 보호) |

### 3. 브랜치와 가상환경

```bash
git switch -c 01
py -3.12 -m venv .venv
source .venv/Scripts/activate
python --version
which python
```

활성화되면 프롬프트 앞에 `(.venv)`가 보입니다. 새 터미널을 열 때마다 활성화 명령을 다시 실행해야 합니다.

### 질문과 답변

**Q. `py -3.12 -m venv .venv`는 무엇이고, 왜 하나요?**
Python 3.12로 이 프로젝트 전용 작업실(`.venv`)을 만드는 명령입니다.
버전을 3.12로 고정하고, 프로젝트끼리 라이브러리가 섞이지 않게 하며,
나중에 `requirements.txt`로 같은 환경을 다시 만들 수 있게 해 줍니다.

**Q. `which python`은 왜 하나요?**
지금 실행되는 Python의 실제 위치를 확인하는 명령입니다.
경로가 `.venv/Scripts/python`으로 끝나면 가상환경 안에서 실행 중입니다.

### 4. 첫 Python 프로그램

프로젝트 폴더 바로 아래에 `app.py`를 만듭니다.

**파일: `app.py`**

```python
# AI Chat Studio Python - 첫 번째 프로그램

print("AI Chat Studio Python에 오신 것을 환영합니다!")

# 사용자가 입력한 이름을 name 이라는 변수에 저장합니다.
name = input("이름을 입력하세요: ")

print(name, "님, 반갑습니다.")
print("앞으로 이 프로그램을 AI 챗봇으로 키워 나갑니다.")
```

새로운 Python 문법:

| 문법         | 뜻                                   |
| ------------ | ------------------------------------ |
| `print(...)` | 괄호 안의 내용을 화면에 출력         |
| `"글자"`     | 따옴표로 감싼 글자(문자열)           |
| `input(...)` | 입력을 기다렸다가 입력한 값을 돌려줌 |
| `name = ...` | 값에 이름을 붙여 저장(변수)          |
| `# 설명`     | 주석. Python이 무시하는 메모         |

실행 방법:

```bash
python app.py
```

예상 실행 결과 (`홍길동` 입력 시):

```text
AI Chat Studio Python에 오신 것을 환영합니다!
이름을 입력하세요: 홍길동
홍길동 님, 반갑습니다.
앞으로 이 프로그램을 AI 챗봇으로 키워 나갑니다.
```

### 질문과 답변

**Q. `app.py`는 어디에 만드나요?**
프로젝트 폴더 바로 아래에 만듭니다. `.venv` 폴더 안에 만들지 않도록 주의하세요.

**Q. 왜 파일 이름이 `app.py`인가요?**
Python의 규칙이 아니라 관례입니다. Streamlit 실행과 배포에서 메인 파일로 쓰고,
앞으로 계속 자라나는 프로젝트의 중심 파일이라서 처음부터 이 이름으로 시작합니다.

**Q. `python app.py`를 실행했는데 아무것도 안 나와요.**
`app.py`가 비어 있거나 저장되지 않은 경우입니다. 탭 이름 옆의 하얀 점(●)이 없는지 확인하고
`Ctrl + S`로 저장한 뒤, `cat app.py`로 내용이 보이는지 확인하세요.

### 파일 구조

```text
ai-chatbot-python-education/
├── .venv/        (Git에 올리지 않음)
├── .gitignore
├── README.md
└── app.py
```

### 확인 문제

1. 가상환경을 만드는 이유를 한 가지 말해 보세요.
2. `input()`은 어떤 일을 하나요?

<details>
<summary>정답 보기</summary>

1. 프로젝트마다 Python 버전과 라이브러리를 따로 관리할 수 있다. (다른 프로젝트와 섞이지 않는다.)
2. 사용자가 키보드로 입력할 때까지 기다렸다가, 입력한 글자를 돌려준다.
