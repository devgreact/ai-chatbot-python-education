## 44. LangSmith: Agent의 실행 과정을 화면으로 보기

> 브랜치: `44` · 이 단계에서 만든 파일: `scripts/trace_hello.py`, `scripts/trace_agent.py`, `scripts/trace_hide.py`, `chatbot.py`(`build_tool_agent`에 `name` 인자, `enable_tracing`, `enable_hiding` 추가), `.streamlit/secrets.toml`(`LANGSMITH_API_KEY` 한 줄 추가, **Git에 올리지 않음**)

### 이 단계의 목표

- **LangSmith**(Agent가 일한 과정을 웹 화면에 기록해 주는 서비스)에 가입하고, 권한이 작은 **추적 전용 API 키**를 만든다.
- 환경변수 몇 개로 Claude 호출 한 번을 추적해서 화면에 뜨는 것을 확인한다.
- 43단계의 단일 Agent와 팀장+전문가를 추적해서, 화면의 **나무 구조와 숫자**가 우리가 직접 센 장부와 같은지 대조한다.
- 질문과 답이 서버에 저장되는 문제를 **숨기기**로 막고, 숨기면 무엇이 사라지는지 본다.
- 추적 켜기와 숨기기를 `chatbot.py`에 함수로 정리한다.

### 핵심 개념

| 낱말                          | 한마디로                                                                                                  | 이 단계의 예                                                                                           |
| ----------------------------- | --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| LangSmith                     | Agent의 실행 기록(**트레이스**)을 모아서 웹 화면으로 보여 주는 외부 서비스                                | `smith.langchain.com`                                                                                  |
| 트레이스(trace)               | 질문 하나가 처리되는 동안 일어난 일 전체의 기록. 안쪽에 Claude 호출과 도구 호출이 나무 모양으로 들어 있다 | `Traces` 목록의 한 줄                                                                                  |
| agent / 환경                  | 기록을 모아 두는 칸. 화면에서 agent를 만들고(ID는 나중에 못 바꿈) 환경(`local` 등)을 고른다               | `shop-assistan`, `local`                                                                               |
| 추적 전용 키                  | **트레이스를 보내는 일만 할 수 있는** API 키. `lsv2_tr_`로 시작한다                                       | `LANGSMITH_API_KEY`                                                                                    |
| 개인 액세스 토큰(PAT)         | 만든 사람의 **모든 권한**을 가진 키. 가입 화면이 자동으로 만들어 주기도 한다                              | 자동으로 만들어진 키가 `lsv2_pt_`로 시작했다(문서에는 이 접두사 설명이 없어, 개인 토큰으로 **보인다**) |
| 환경변수                      | 프로그램 바깥에서 값을 전달하는 이름표. LangSmith는 이것으로 추적을 켠다                                  | `LANGSMITH_TRACING=true`                                                                               |
| `wait_for_all_tracers()`      | 뒤에서 보내던 추적 기록을 프로그램이 끝나기 전에 다 보낼 때까지 기다린다                                  | `finally` 블록                                                                                         |
| 이름표(tags)와 메모(metadata) | 트레이스에 붙이는 꼬리표. 걸러 보기에 쓴다                                                                | `tags=["single"]`                                                                                      |
| 숨기기                        | 입력, 출력, 메모를 서버로 **보내지 않는** 설정                                                            | `LANGSMITH_HIDE_INPUTS` 등                                                                             |

LangSmith 문서는 LangChain 사용자가 `LANGSMITH_TRACING`과 `LANGSMITH_API_KEY`로 추적을 켠다고 설명하고([문서](https://docs.langchain.com/langsmith/trace-with-langchain)), 입력과 출력은 `LANGSMITH_HIDE_INPUTS`, `LANGSMITH_HIDE_OUTPUTS`로 숨긴다고 설명합니다([문서](https://docs.langchain.com/langsmith/mask-inputs-outputs)). 개인 플랜은 한 달 **5,000 트레이스**까지 무료이고, 카드를 등록하기 전까지는 그 한도에서 멈춘다고 [청구 문서](https://docs.langchain.com/langsmith/billing)에 적혀 있습니다. **이 과정에서는 카드를 등록하지 않습니다.**

#### 질문과 답변

**Q. (화면에 뜬 안내) `Autocompact now defaults to 400k tokens`는 무엇인가요?**

우리 프로젝트와 상관없는 **Claude 앱의 안내**입니다. 대화가 아주 길어지면 앞부분을 요약해서 줄이는 "자동 압축"이 있는데, 이 압축이 일어나는 기준이 기존 100만 토큰 근처에서 **40만 토큰 근처**로 바뀐다는 내용입니다. 안내문에는 대부분의 작업에서 품질은 비슷하고 긴 대화에서 사용량과 비용이 줄어든다고 되어 있습니다. 버튼은 `Apply (all models)`(모든 모델에 적용), `Apply (Opus 5.5 only)`, `Keep 1M`(기존 유지) 세 가지이고, 나중에 `/autocompact`로 바꿀 수 있습니다. 어느 쪽을 눌러도 코드나 Git, 이 과정의 진행에는 영향이 없습니다.

**Q. LangSmith에서 `Settings` 메뉴가 어디 있나요?**

API 키를 만드는 곳은 설정 화면의 `Access and Security` > `API Keys`입니다(화면에서 확인). 서비스 화면 구성은 자주 바뀌므로 메뉴 위치를 외우지 말고, 사이드바를 펼쳐 보거나 계정(프로필) 메뉴를 확인해 보세요. 못 찾겠으면 화면을 캡처해서 질문하세요. **이때 API 키가 나오는 화면은 가려서 캡처합니다.**

---

### 실습 1. 가입과 추적 전용 API 키 만들기

1. 브라우저에서 `smith.langchain.com`에 가입합니다(Google, GitHub, 이메일 중 하나). 카드 입력 화면이 나오면 **등록하지 않습니다.**
2. 가입 후 화면의 **`Connect an agent`** 에서 agent를 만듭니다. 이 단계에서는 이름 `shop-assistan`, ID `shop-assistan`, 타입 `Default`로 만들었습니다. **ID는 나중에 바꿀 수 없다**고 화면에 적혀 있으니 철자를 확인하세요(이 단계에서는 `t`가 하나 빠진 채로 만들어졌고 그대로 썼습니다. 교재 기준 권장 ID는 `shop-assistant`).
3. 이어지는 화면은 API 키를 **자동으로 만들어 그대로 보여 줍니다.** 이 키는 추적 전용 키의 접두사(`lsv2_tr_`)가 아니라 `lsv2_pt_`로 시작했고, 키 목록에서는 종류가 `Personal`, 만료 `Never`, 설명이 `Auto created during…`로 표시되었습니다. 즉 **개인 액세스 토큰으로 보이는** 키입니다. 개인 액세스 토큰은 만든 사람의 권한을 그대로 물려받아서, 새어 나가면 피해가 큽니다.
4. `Settings` > `API Keys`에서 자동으로 만들어진 `lsv2_pt_` 키를 모두 **삭제**하고, **`+ API Key`** 로 종류를 **Tracing Only**, 만료 기간을 짧게(예: 90일)로 해서 새로 만듭니다. 키는 **만든 직후 한 번만** 보이므로 창을 닫기 전에 복사합니다.
5. `.streamlit/secrets.toml` 맨 아래에 한 줄을 추가합니다. **이 파일은 Git에 올리지 않습니다.**

```toml
LANGSMITH_API_KEY = "여기에_복사한_키"
```

6. 키가 들어갔는지 **앞 9글자와 길이만** 확인합니다. 키 전체는 출력하지 않습니다.

```bash
python -c "import tomllib; k = tomllib.load(open('.streamlit/secrets.toml','rb'))['LANGSMITH_API_KEY']; print(k[:9], len(k))"
```

**실제 출력** (추적 전용 키로 교체한 뒤)

```text
lsv2_tr_ 51
```

`langsmith` 패키지는 `langchain-core`가 이미 설치해 두므로 새로 설치할 것이 없었습니다(`pip show langsmith`: 버전 0.16.4, `Required-by: langchain-core`).

### 실습 2. 첫 추적: Claude 호출 한 번

환경변수를 Claude를 처음 부르기 **전에** 설정하고, 프로그램이 끝나기 전에 `wait_for_all_tracers()`로 기록을 다 보냅니다. `try ... finally`는 오류가 나도 `finally` 아래를 항상 실행합니다.

**경로:** `scripts/trace_hello.py`

```python
# LangSmith로 Claude 호출 한 번 추적하기 (터미널 실습)
# 실행: python -m scripts.trace_hello

import os
import tomllib

import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.tracers.langchain import wait_for_all_tracers

from chatbot import get_message_text

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)

    # 추적 설정은 Claude를 처음 부르기 전에 환경변수로 정해 둡니다.
    os.environ["LANGSMITH_TRACING"] = "true"
    os.environ["LANGSMITH_API_KEY"] = secrets["LANGSMITH_API_KEY"]
    os.environ["LANGSMITH_ENDPOINT"] = "https://api.smith.langchain.com"
    os.environ["LANGSMITH_AGENT_ID"] = "shop-assistan"
    os.environ["LANGSMITH_AGENT_ENVIRONMENT"] = "local"

    llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=200)
    try:
        answer = llm.invoke("쇼핑몰 안내 도우미라고 한 문장으로 자기소개해 주세요.")
        print("답:", get_message_text(answer))
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
    finally:
        wait_for_all_tracers()  # 프로그램이 끝나기 전에 추적 기록을 다 보냅니다
    print("추적을 보냈어요. LangSmith 화면에서 확인하세요.")
```

**실행**

```bash
python -m scripts.trace_hello
```

**화면에서 확인한 것** (터미널 출력은 이 단계 기록에 남기지 못했습니다)

| 확인                                     | 결과                                                                                                  |
| ---------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| `shop-assistan` > Tracing의 `local` 환경 | `ChatAnthropic` 한 줄이 생김 (초록 체크 = 성공)                                                       |
| Input / Output                           | `human: 쇼핑몰 안내 도우미…` / `ai: 안녕하세요, 저는 쇼핑몰 …` (질문과 답이 서버에 **그대로 저장됨**) |
| 화면 상단 `Retention`                    | `14d` 로 표시됨 (보관 기간으로 보이나 문서로 확인하지는 않았다)                                       |

### 실습 3. Agent 전체를 추적하고 장부와 대조하기

43단계의 단일 Agent와 팀장+전문가를 같은 네 질문으로 돌리면서, 추적에 이름표(`tags`)와 메모(`metadata`)를 붙입니다. `with ls.tracing_context(...)`는 블록 안에서만 설정이 켜집니다. 모델 호출 횟수와 토큰은 43단계의 `UsageCounter`(Claude 호출이 끝날 때마다 숫자를 더하는 장부)로 같이 셉니다. 이 파일은 `enable_tracing`을 `chatbot.py`에서 가져옵니다(실습 5).

**경로:** `scripts/trace_agent.py`

```python
# 단일 Agent와 팀장+전문가의 실행 과정을 LangSmith로 추적하기 (터미널 실습)
# 실행: python -m scripts.trace_agent

import getpass
import tomllib

import anthropic
import langsmith as ls
from langchain_core.tracers.langchain import wait_for_all_tracers
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (
    ask_tool_agent,
    auth_sign_in,
    auth_sign_out,
    build_tool_agent,
    create_gemini_client,
    enable_tracing,
    make_doc_llm,
    tools,
)
from scripts.agent_docs import SYSTEM_PROMPT, make_doc_search_tool
from scripts.compare_single_team import UsageCounter, make_llm, measure
from scripts.subagent_real import QUESTIONS, ask_boss, build_team

def run_labeled(label, question, run):
    # run()을 실행하는 동안 만들어지는 추적에 이름표(tags)와 메모(metadata)를 붙입니다.
    with ls.tracing_context(tags=[label], metadata={"question": question}):
        return run()

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    enable_tracing(secrets)
    key = secrets["ANTHROPIC_API_KEY"]
    gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
    supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

    # 단일 Agent: 모델 호출 장부 2개 (Agent 본인, 문서 검색 안쪽)
    single_c, single_inner_c = UsageCounter(), UsageCounter()
    single_search = make_doc_search_tool(gemini, supabase, make_doc_llm(make_llm(key, single_inner_c)), [])
    single = build_tool_agent(make_llm(key, single_c), tool_list=tools + [single_search], system_prompt=SYSTEM_PROMPT)

    # 팀장+전문가: 모델 호출 장부 4개 (팀장, 계산 전문가, 문서 전문가, 문서 검색 안쪽)
    boss_c, calc_c, doc_c, team_inner_c = UsageCounter(), UsageCounter(), UsageCounter(), UsageCounter()
    team_search = make_doc_search_tool(gemini, supabase, make_doc_llm(make_llm(key, team_inner_c)), [])
    boss = build_team(make_llm(key, boss_c), make_llm(key, calc_c), make_llm(key, doc_c), team_search, [])

    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    try:
        for question in QUESTIONS:
            print(f"\n질문: {question}")

            answer, calls, in_t, out_t, sec = measure(
                lambda: run_labeled("single", question, lambda: ask_tool_agent(single, question)[0]),
                [single_c, single_inner_c],
            )
            print(f" 단일      : Claude {calls}번 / 입력 {in_t} / 출력 {out_t} / {sec:.1f}초")

            answer, calls, in_t, out_t, sec = measure(
                lambda: run_labeled("team", question, lambda: ask_boss(boss, question)[0]),
                [boss_c, calc_c, doc_c, team_inner_c],
            )
            print(f" 팀장+전문가: Claude {calls}번 / 입력 {in_t} / 출력 {out_t} / {sec:.1f}초")
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
    finally:
        wait_for_all_tracers()  # 프로그램이 끝나기 전에 추적 기록을 다 보냅니다

    auth_sign_out(supabase)
    print("\n추적을 보냈어요. LangSmith 화면에서 확인하세요.")
```

**실행** (이메일과 비밀번호를 직접 입력하므로 혼자 실행합니다)

```bash
python -m scripts.trace_agent
```

**실제 출력** (이메일은 가렸습니다)

```text
이메일: ***
비밀번호:

질문: 17 곱하기 23은 얼마야?
 단일      : Claude 2번 / 입력 2132 / 출력 85 / 1.5초
 팀장+전문가: Claude 4번 / 입력 3198 / 출력 250 / 3.3초

질문: 교환은 어떤 경우에 되나요?
 단일      : Claude 3번 / 입력 3736 / 출력 418 / 4.1초
 팀장+전문가: Claude 7번 / 입력 8339 / 출력 1876 / 9.4초

질문: 문서에서 배송비 규정을 찾아서, 25000원짜리 상품 하나를 사면 상품값과 배송비를 합쳐 얼마인지 계산해 줘.
 단일      : Claude 4번 / 입력 5349 / 출력 746 / 5.3초
 팀장+전문가: Claude 5번 / 입력 4856 / 출력 1141 / 8.5초

질문: 오늘 서울 날씨는 어때요?
 단일      : Claude 1번 / 입력 1030 / 출력 271 / 1.7초
 팀장+전문가: Claude 1번 / 입력 674 / 출력 353 / 2.3초

추적을 보냈어요. LangSmith 화면에서 확인하세요.
```

**LangSmith 화면**

- 목록에 `LangGraph` 줄이 8개 생겼습니다(질문 4개 × 2방식). 이름이 모두 `LangGraph`라 구분이 어렵습니다(`create_agent`가 만드는 그래프 이름). 입력이 `user:`로 시작하는 줄이 팀장+전문가, `human:`으로 시작하는 줄이 단일 Agent였습니다.
- `17 곱하기 23은 얼마야?`의 팀 줄을 열면 아래 나무가 보였습니다.

| 순서 | 화면                                                                                         | 누구                                     |
| ---- | -------------------------------------------------------------------------------------------- | ---------------------------------------- |
| 1    | `model` 1.06초 → `claude-haiku-5-5` 토큰 819                                                 | 팀장이 "계산 전문가에게 맡기겠다"고 결정 |
| 2    | `tools` > `ask_calc_expert` 1.72초 (안에 `model` 0.95초/874, `multiply`, `model` 0.76초/897) | 계산 전문가                              |
| 3    | `model` 0.54초 → 토큰 858                                                                    | 팀장이 보고를 받아 최종 답 작성          |

**우리 장부와 LangSmith 숫자는 같았습니다.**

| 항목        | LangSmith 화면               | 터미널(`UsageCounter`)      |
| ----------- | ---------------------------- | --------------------------- |
| Claude 호출 | 4번 (819, 874, 897, 858)     | `Claude 4번`                |
| 토큰 합계   | 819 + 874 + 897 + 858 = 3448 | 입력 3198 + 출력 250 = 3448 |
| 시간        | 1.06 + 1.72 + 0.54 = 3.32초  | `3.3초`                     |

**읽은 것**

- 네 질문 합계는 단일이 10번 / 입력 12247 / 출력 1520 / 약 12.6초, 팀이 17번 / 입력 17067 / 출력 3620 / 약 23.5초입니다. 토큰(입력+출력)은 팀이 약 1.5배, 시간은 약 1.9배입니다(43단계 측정은 1.3배, 2.0배). 시간 합계는 질문별 반올림 값을 더한 것입니다.
- **팀 구조는 실행마다 더 흔들립니다.** 교환 질문에서 팀은 43단계 측정에서 5번 / 입력 4943이었는데 이번에는 7번 / 입력 8339였습니다. 단일은 3741 → 3736으로 거의 같았습니다. 이유는 추적 화면으로 더 확인해야 합니다.
- 도구를 쓰지 않는 날씨 질문의 입력은 두 번 모두 1030(단일), 674(팀)로 같았습니다.
- 코드를 따로 쓰지 않아도 호출마다의 시간과 토큰, 도구에 넘긴 값(`task: 17 곱하기 23은 얼마인지 계산해 주세요.`)이 화면에 보입니다. 우리 장부는 합계만 알려 줍니다.

### 실습 4. 이름 붙이기와 입력·출력 숨기기

`create_agent(..., name="...")`으로 추적 이름을 정합니다. 숨기기는 환경변수 3개를 켜는 것입니다. 이 설정은 **그 프로그램이 실행되는 동안에만** 적용되므로 따로 끌 필요가 없습니다. 터미널에서 파일 이름 뒤에 적은 글자는 `sys.argv`로 읽습니다(`open` 또는 `hide`). 전화번호 `010-0000-0000`은 일부러 만든 가짜 값입니다.

숨기기가 실제로 데이터를 빼는지 확인하려고, 프로그램이 내보내는 데이터를 제 컴퓨터의 임시 서버로 받아 열어 봤습니다(가짜 Claude 사용, LangSmith 서버가 아님).

| 설정                          | 확인한 결과                                                                                |
| ----------------------------- | ------------------------------------------------------------------------------------------ |
| 숨기지 않음                   | 전송 데이터에 전화번호가 **그대로 들어 있음**                                              |
| `HIDE_INPUTS`, `HIDE_OUTPUTS` | 질문과 답 글자가 **사라짐**                                                                |
| 위 둘만 켠 상태               | 메모(`metadata`)에 넣은 글자는 **그대로 전송됨** → `LANGSMITH_HIDE_METADATA`도 켜야 사라짐 |
| 이름(`name`), 이름표(`tags`)  | 숨기기를 켜도 **그대로 전송됨**                                                            |
| Claude API 키                 | 전송 데이터에 **들어 있지 않음**                                                           |

**경로:** `scripts/trace_hide.py`

```python
# 추적에 이름을 붙이고, 질문과 답을 LangSmith에 보내지 않게 숨기기 (터미널 실습)
# 실행: python -m scripts.trace_hide open   (그대로 보냄)
#       python -m scripts.trace_hide hide   (입력, 출력, 메모를 숨김)

import sys
import tomllib

import anthropic
import langsmith as ls
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.tracers.langchain import wait_for_all_tracers

from chatbot import enable_hiding, enable_tracing, get_message_text, tools

QUESTION = "제 전화번호는 010-0000-0000이에요. 그리고 17 곱하기 23은 얼마예요?"

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("open", "hide"):
        print("사용법: python -m scripts.trace_hide open  또는  python -m scripts.trace_hide hide")
        raise SystemExit(1)

    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    enable_tracing(secrets)
    if mode == "hide":
        enable_hiding()

    llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=300)
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="당신은 친절한 한국어 도우미입니다. 계산은 도구로 확인해서 답하세요.",
        name=f"hide_test_{mode}",  # 추적 화면에 보이는 이름
    )
    try:
        with ls.tracing_context(tags=[mode], metadata={"mode": mode}):
            result = agent.invoke({"messages": [{"role": "user", "content": QUESTION}]}, config={"recursion_limit": 25})
        print("답:", get_message_text(result["messages"][-1]))
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
    finally:
        wait_for_all_tracers()  # 프로그램이 끝나기 전에 추적 기록을 다 보냅니다
    print(f"추적을 보냈어요 ({mode}). LangSmith 화면에서 hide_test_{mode}를 찾으세요.")
```

**실행** (하나씩 따로)

```bash
python -m scripts.trace_hide open
```

```bash
python -m scripts.trace_hide hide
```

**실제 출력**

```text
$ python -m scripts.trace_hide open
답: 전화번호 010-0000-0000 잘 알겠습니다.

17 곱하기 23은 **391**입니다.
추적을 보냈어요 (open). LangSmith 화면에서 hide_test_open를 찾으세요.

$ python -m scripts.trace_hide hide
답: 알려주신 전화번호는 010-0000-0000으로 기록해 두었습니다.

17 곱하기 23은 391입니다.
추적을 보냈어요 (hide). LangSmith 화면에서 hide_test_hide를 찾으세요.
```

`hide` 실행에서 Claude가 "기록해 두었습니다"라고 말했지만, 우리 프로그램에는 전화번호를 저장하는 기능이 없습니다. **하지 않은 일을 한 것처럼 말한 것**입니다.

**`hide_test_hide` 화면에서 확인한 것**

| 항목      | 화면                                                                                                                                         |
| --------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| 이름      | `hide_test_hide` (`LangGraph`가 아님)                                                                                                        |
| 이름표    | `Tags`에 `hide`                                                                                                                              |
| `Output`  | 비어 있음                                                                                                                                    |
| 메모      | `mode` 항목이 없음. `ls_run_depth`와 실행 환경(파이썬 3.12.10, Windows, 라이브러리 버전)만 있음                                              |
| 나무 구조 | `model` 1.16초 → `ChatAnthropic` → `tools` → `multiply` → `model` 0.85초 → `ChatAnthropic`. 구조, 도구 이름, 걸린 시간은 남아 있음           |
| 토큰      | `ChatAnthropic` 줄 옆에 **토큰 수가 없음** (실습 3의 팀 트레이스에는 `819` 같은 수가 있었음). 토큰이 출력 안에 들어 있기 때문으로 **추정**함 |

`Input` 탭은 이 화면 기록에서 확인하지 못했습니다(위의 임시 서버 확인에서는 질문 글자가 빠졌습니다).

숨기면 개인정보는 지키지만, 오류가 났을 때 **무슨 질문과 답이었는지 볼 수 없고 토큰 숫자도 사라집니다.** 비용 분석은 `UsageCounter` 같은 우리 장부가 맡아야 합니다. 또 이름, 이름표, 숨기지 않은 메모는 그대로 올라가므로 **개인정보를 넣지 않습니다.**

### 실습 5. `chatbot.py`로 정리하기

`chatbot.py` 위쪽에 `import os`가 이미 있었습니다(없으면 맨 위에 추가). `build_tool_agent`는 정의 줄 끝에 `name=None`을 더하고, 마지막 `create_agent(...)`에 `name=name`을 더했습니다(이름을 안 주면 이전과 똑같이 동작합니다).

```python
def build_tool_agent(llm, tool_list=None, system_prompt=AGENT_SYSTEM_PROMPT,
                     max_rounds=MAX_AGENT_ROUNDS, max_total_calls=MAX_AGENT_TOOL_CALLS, name=None):
    ...
    return create_agent(model=llm, tools=tool_list, system_prompt=system_prompt, middleware=middleware, name=name)
```

파일 맨 끝에 추가한 함수입니다.

```python
def enable_tracing(secrets, agent_id="shop-assistan"):
    # LangSmith 추적을 켭니다. Claude를 처음 부르기 전에 한 번만 호출합니다.
    os.environ["LANGSMITH_TRACING"] = "true"
    os.environ["LANGSMITH_API_KEY"] = secrets["LANGSMITH_API_KEY"]
    os.environ["LANGSMITH_ENDPOINT"] = "https://api.smith.langchain.com"
    os.environ["LANGSMITH_AGENT_ID"] = agent_id
    os.environ["LANGSMITH_AGENT_ENVIRONMENT"] = "local"

def enable_hiding():
    # 추적 기록에서 입력(질문), 출력(답), 메모(metadata)를 서버로 보내지 않게 합니다. enable_tracing 다음에 호출합니다.
    os.environ["LANGSMITH_HIDE_INPUTS"] = "true"
    os.environ["LANGSMITH_HIDE_OUTPUTS"] = "true"
    os.environ["LANGSMITH_HIDE_METADATA"] = "true"
```

**확인**

```bash
python -c "import scripts.trace_agent, scripts.trace_hide; print('가져오기 성공')"
grep -n "def enable_tracing\|def enable_hiding" chatbot.py scripts/*.py
python -m scripts.subagent_safety
python -m scripts.trace_hide hide
```

`가져오기 성공`이 나왔고, `grep`은 `chatbot.py:1129`, `chatbot.py:1137`의 두 줄만 나왔으며, `subagent_safety`는 43단계와 같은 출력, `trace_hide hide`는 정상 동작했습니다.

---

### 자주 발생하는 오류

| 증상                                                                   | 원인                                                                                                                     | 해결                                                                                          |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------- |
| `bash: [200~python: command not found` (이 단계에서 실제로 발생)       | 터미널이 붙여넣기를 표시하는 제어 문자 `[200~`가 명령 앞에 끼어 들어옴                                                   | 명령을 직접 입력하거나 `↑`로 불러와 앞뒤의 `[200~`, `~`를 지우고 다시 실행한다                |
| 키가 `lsv2_tr_`가 아니라 `lsv2_pt_`로 시작함 (이 단계에서 실제로 확인) | 가입 화면이 키를 **자동으로** 만들었고(키 목록에 `Personal`, `Auto created during…`), 추적 전용 키가 아닌 개인 키로 보임 | `Settings` > `API Keys`에서 자동으로 만들어진 키를 삭제하고 **Tracing Only** 키를 새로 만든다 |
| 스크린샷에 API 키 전체가 찍힘 (이 단계에서 실제로 발생)                | `Create a LangSmith API key` 화면이 키를 그대로 보여 줌                                                                  | 그 키를 **즉시 삭제**하고 새로 만든다. 앞으로 키가 나오는 부분은 가리고 캡처한다              |
| Agent ID의 철자를 틀림 (`shop-assistan`) (이 단계에서 실제로 발생)     | Agent ID는 만든 뒤 **바꿀 수 없다**고 화면에 적혀 있음                                                                   | 그대로 쓰거나, 새 agent를 하나 더 만들어 ID를 맞춘다                                          |
| 트레이스 이름이 모두 `LangGraph`로 보임 (이 단계에서 실제로 확인)      | `create_agent`가 만드는 그래프의 기본 이름                                                                               | `create_agent(..., name="...")` 또는 `build_tool_agent(..., name="...")`로 이름을 준다        |
| 숨기기를 켰는데 질문 글자가 서버로 감 (제 환경에서 일부러 일으킴)      | 질문을 **메모(`metadata`)나 이름표(`tags`)** 안에 넣음. `HIDE_INPUTS`는 입력만 숨김                                      | 메모에는 개인정보를 넣지 않고, 메모도 숨기려면 `LANGSMITH_HIDE_METADATA=true`를 켠다          |

---

### 확인 문제

**1.** LangSmith의 **트레이스**란 무엇인가요? 5번 실습의 `17 곱하기 23` 팀 트레이스에는 무엇이 들어 있었나요?

<details>
<summary>정답 보기</summary>

질문 하나가 처리되는 동안 일어난 일 전체의 기록입니다. 팀 트레이스에는 팀장의 Claude 호출 2번, `ask_calc_expert` 도구 안의 계산 전문가 Claude 호출 2번과 `multiply` 도구 호출이 나무 모양으로 들어 있었고, 호출마다 걸린 시간과 토큰이 보였습니다.

</details>

**2.** 추적을 켜려면 최소한 어떤 환경변수가 필요한가요? 왜 Claude를 처음 부르기 **전에** 설정해야 하나요?

<details>
<summary>정답 보기</summary>

`LANGSMITH_TRACING=true`와 `LANGSMITH_API_KEY`입니다(이 단계에서는 agent를 구분하려고 `LANGSMITH_AGENT_ID`, `LANGSMITH_AGENT_ENVIRONMENT`, `LANGSMITH_ENDPOINT`도 같이 설정). 추적 설정은 Claude 호출이 일어날 때 읽히므로, 호출 뒤에 설정하면 그 호출은 기록되지 않습니다.

</details>

**3.** `lsv2_pt_`로 시작하는 키와 `lsv2_tr_`로 시작하는 키는 무엇이 다른가요? 왜 추적 전용 키를 쓰나요?

<details>
<summary>정답 보기</summary>

`lsv2_pt_` 키는 이 단계에서 `Personal`로 표시된 개인 키(만든 사람의 모든 권한을 물려받는 개인 액세스 토큰으로 보임)이고, `lsv2_tr_` 키는 트레이스를 보내고 프로젝트를 만드는 일만 할 수 있는 추적 전용 키입니다. 키가 새어 나갔을 때 피해가 작도록 가장 작은 권한의 키를 씁니다.

</details>

**4.** `wait_for_all_tracers()`는 왜 `finally` 블록에 넣나요?

<details>
<summary>정답 보기</summary>

LangChain은 추적 기록을 뒤에서 보내기 때문에, 프로그램이 먼저 끝나면 일부 기록이 사라질 수 있습니다. `finally`에 두면 Claude 호출 중 오류가 나도 프로그램이 끝나기 전에 기록을 다 보내도록 기다립니다.

</details>

**5.** 입력과 출력 숨기기를 켰는데도 개인정보가 서버에 올라갈 수 있는 경우는 무엇인가요? 숨기면 무엇을 잃나요?

<details>
<summary>정답 보기</summary>

개인정보를 **메모(`metadata`)**, **이름표(`tags`)**, **이름(`name`)**에 넣은 경우입니다. 메모는 `LANGSMITH_HIDE_METADATA`를 켜야 숨겨지고, 이름표와 이름은 숨겨지지 않았습니다. 숨기면 오류가 났을 때 어떤 질문과 답이었는지 볼 수 없고, 호출별 토큰 수도 화면에서 사라졌습니다. 비용은 `UsageCounter` 같은 장부로 따로 재야 합니다.

</details>

**6.** 5번 실습에서 `UsageCounter` 장부와 LangSmith 화면의 숫자를 대조해서 알게 된 것은 무엇인가요?

<details>
<summary>정답 보기</summary>

`17 곱하기 23` 팀 트레이스에서 Claude 호출 4번, 토큰 합계 3448(입력 3198 + 출력 250), 시간 약 3.3초가 두 쪽에서 같았습니다. 직접 만든 장부의 집계가 맞다는 확인이고, 추적 서비스는 이런 숫자를 코드 없이 호출마다 나눠서 보여 준다는 장점이 있습니다.

</details>

---

### 핵심 정리

- **LangSmith**를 켜면 Agent의 실행 과정(Claude 호출, 도구 호출, 시간, 토큰)이 웹 화면에 나무 구조로 기록된다. 환경변수 몇 개로 켜고, 우리 코드는 거의 바꾸지 않는다.
- API 키는 **추적 전용(`lsv2_tr_`)**으로 만든다. 가입 화면이 자동으로 만든 `lsv2_pt_` 키는 권한이 크므로 삭제한다. 키는 `secrets.toml`에만 두고, 채팅과 스크린샷과 Git에 올리지 않는다.
- 우리가 직접 센 장부(`UsageCounter`)와 LangSmith 숫자는 같았다. 팀 구조는 같은 질문도 실행마다 호출 횟수가 달라질 수 있다(교환 질문 5번 → 7번).
- 추적을 켜면 **질문, 답, 도구가 찾은 문서 글이 외부 서버에 저장**된다. 연습 데이터만 보내고, 실제 개인정보가 있으면 `LANGSMITH_HIDE_INPUTS`, `LANGSMITH_HIDE_OUTPUTS`, `LANGSMITH_HIDE_METADATA`로 숨긴다. 이름과 이름표에는 개인정보를 넣지 않는다.
- 숨기면 오류 단서와 호출별 토큰 수도 같이 사라진다. 개인 플랜은 한 달 5,000 트레이스 무료이고, 카드를 등록하지 않는다.
- `chatbot.py`에 `enable_tracing`, `enable_hiding`을 추가하고 `build_tool_agent`가 `name`을 받게 했다. 가짜 Claude로는 동작을 확인했고, **배포한 Streamlit 앱에는 추적을 켜지 않았다.**

### 참고 자료

- [LangSmith를 LangChain으로 추적하기 (환경변수, 선택적 추적, `wait_for_all_tracers`)](https://docs.langchain.com/langsmith/trace-with-langchain)
- [LangSmith 관측 빠른 시작 (agent, 환경, 지역 엔드포인트)](https://docs.langchain.com/langsmith/observability-quickstart)
- [LangSmith 계정과 API 키 만들기 (개인 토큰, 추적 키, 서비스 키)](https://docs.langchain.com/langsmith/create-account-api-key)
- [LangSmith 입력·출력 숨기기와 마스킹 (`LANGSMITH_HIDE_INPUTS`, `LANGSMITH_HIDE_OUTPUTS`, `LANGSMITH_HIDE_METADATA`)](https://docs.langchain.com/langsmith/mask-inputs-outputs)
- [LangSmith 청구와 무료 트레이스 한도](https://docs.langchain.com/langsmith/billing)
