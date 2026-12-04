## 43. Sub-Agent: 팀장과 전문가로 일을 나누기

> 브랜치: `43` · 이 단계에서 만든 파일: `scripts/subagent_fake.py`, `scripts/subagent_real.py`, `scripts/compare_single_team.py`, `scripts/subagent_safety.py`, `chatbot.py`(import 1줄, 프롬프트 3개, 클래스 2개와 함수 4개 추가)

### 이 단계의 목표

- **Sub-Agent**(전문가 Agent를 도구처럼 부르는 팀장 Agent) 구조가 무엇인지 안다.
- 가짜 Claude로 구조를 눈으로 확인하고, 진짜 Claude로 팀장이 누구에게 일을 맡기는지 본다.
- 같은 질문을 **단일 Agent(42단계)**와 **팀장+전문가**로 돌려 호출 횟수, 토큰, 시간을 비교한다.
- 팀 구조에서만 생기는 위험(전문가의 오류, 끝없는 반복, 호출 횟수 곱셈)을 일부러 일으켜 보고 막는다.
- 막는 장치를 `chatbot.py`로 옮긴다.

### 핵심 개념

| 낱말                 | 한마디로                                                                | 이 단계의 예                                             |
| -------------------- | ----------------------------------------------------------------------- | -------------------------------------------------------- |
| Sub-Agent            | 다른 Agent가 **도구처럼 부르는** 전문가 Agent                           | 계산 전문가, 문서 전문가                                 |
| 팀장(supervisor)     | 전문가를 도구로 들고 있고, 일을 맡기고 보고를 모아 답하는 Agent         | `ask_calc_expert`, `ask_doc_expert` 두 도구를 가진 Agent |
| 도구로 포장하기      | 전문가 `invoke`를 `@tool` 함수 안에 넣어 팀장의 도구로 만드는 것        | `make_expert_tool`, `make_safe_expert_tool`              |
| 보고                 | 전문가의 **마지막 말** 하나. 팀장은 전문가가 중간에 한 일을 보지 못한다 | `result["messages"][-1]`                                 |
| 콜백(callback)       | Claude 호출의 시작이나 끝에 **자동으로 불리는** 함수 묶음               | `UsageCounter`, `CallBudget`                             |
| `CallBudget`         | 팀 전체가 Claude를 부를 수 있는 횟수의 **예산 장부**                    | `CallBudget(max_calls=12)`                               |
| `raise_error = True` | 콜백 안의 오류를 삼키지 않고 위로 올려 보내는 설정                      | `CallBudget`의 한 줄                                     |

LangChain 문서는 Sub-Agent를 이렇게 설명합니다([문서](https://docs.langchain.com/oss/python/langchain/multi-agent/subagents)). 팀장이 전문가를 도구로 부르고, 전문가는 이전 대화를 기억하지 않으며, 팀장은 전문가의 **마지막 메시지만** 봅니다. 장점으로는 전문가마다 **맥락이 분리되는 것**과 **팀장이 길을 한곳에서 정하는 것**이 나오고, 도구가 몇 개 안 될 때는 Agent 하나로 충분하다고 권합니다.

#### 질문과 답변

**Q. `if __name__ == "__main__":`의 의미는?**

**한 줄 요약:** "이 파일을 **직접 실행했을 때만** 아래 코드를 실행하라"는 뜻입니다.

요리책(파일) 한 권에 **레시피**(함수)와 **"오늘의 시연 요리"**(실행 코드)가 같이 들어 있다고 해 봅시다.

| 상황                                           | 일어나는 일                               |
| ---------------------------------------------- | ----------------------------------------- |
| 그 책을 펴서 "이 책대로 요리하자" (직접 실행)  | 시연 요리까지 만듭니다                    |
| 다른 요리사가 레시피 하나만 빌려 감 (`import`) | 레시피만 가져가고 시연 요리는 안 만듭니다 |

파이썬은 파일마다 `__name__`이라는 이름표를 자동으로 붙입니다.

| 파일을 어떻게 썼나                          | `__name__`의 값                    |
| ------------------------------------------- | ---------------------------------- |
| `python -m scripts.hello`처럼 **직접 실행** | `"__main__"`                       |
| 다른 파일이 `import`로 **가져옴**           | 그 파일의 이름 (`"scripts.hello"`) |

작은 파일 두 개로 확인했습니다.

```python
# scripts/hello.py
print("hello.py 맨 위: __name__ =", __name__)

def greet():
    return "안녕하세요"

if __name__ == "__main__":
    print("직접 실행됐어요:", greet())
```

```python
# scripts/other.py
from scripts.hello import greet
print("other.py에서 가져옴:", greet())
```

```text
$ python -m scripts.hello
hello.py 맨 위: __name__ = __main__
직접 실행됐어요: 안녕하세요

$ python -m scripts.other
hello.py 맨 위: __name__ = scripts.hello
other.py에서 가져옴: 안녕하세요
```

가져온 쪽(`other`)에서는 `"직접 실행됐어요"` 줄이 **나오지 않았습니다.** 함수 `greet`만 가져다 쓴 것입니다.

우리 프로젝트에서는 `scripts/subagent_real.py` 맨 위에 `make_expert_tool`, `build_team`, `ask_boss` 같은 **함수 정의**가 있고, 맨 아래 `if __name__ == "__main__":` 안에 **실행 코드**(키 읽기, 로그인, 질문 돌리기)가 있습니다. 그래서 `compare_single_team.py`가 `from scripts.subagent_real import build_team`으로 함수만 가져와도 로그인이 저절로 시작되지 않습니다. 이 줄 없이 실행 코드를 맨 바깥에 쓰면, 파일을 `import`하는 순간 이메일과 비밀번호를 묻기 시작합니다.

`__name__`과 `"__main__"`의 밑줄 두 개씩은 파이썬이 **자기가 쓰려고 정해 둔 이름**이라는 표시입니다.

---

### 실습 1. 가짜 Claude로 팀장과 전문가 구조 보기

API 호출 없이 구조만 확인합니다. 42단계의 `ScriptedClaude`(정해 둔 답을 차례로 돌려주는 가짜 Claude)를 팀장, 계산 전문가, 문서 전문가에게 하나씩 줍니다.

핵심은 `make_expert_tool`입니다. 전문가 Agent를 `@tool` 함수 안에서 `invoke`하고, 전문가의 **마지막 말**만 돌려줍니다. 팀장은 이 함수를 평범한 도구로 봅니다. `@tool(name, description=description)`으로 도구 이름과 설명글을 직접 정해 줍니다. 설명글은 팀장 Claude가 누구에게 맡길지 고르는 단서입니다.

**경로:** `scripts/subagent_fake.py`

```python
# 팀장과 전문가(Sub-Agent) 구조를 가짜 Claude로 확인하기 (터미널 실습, API 호출 없음)
# 실행: python -m scripts.subagent_fake

from langchain.agents import create_agent
from langchain_core.messages import ToolMessage
from langchain_core.tools import tool

from chatbot import add, get_message_text, multiply
from scripts.agent_lib_test import ScriptedClaude, call, reply

@tool
def search_documents(question: str) -> str:
    """쇼핑몰 안내 문서에서 답을 찾아 줍니다. (연습용 가짜 검색)"""
    return "배송비는 3,000원이며, 30,000원 이상 구매하면 무료입니다."

def make_expert_tool(name, description, expert):
    # 전문가 Agent를 도구 하나로 포장해서 돌려줍니다.
    @tool(name, description=description)
    def ask_expert(task: str) -> str:
        result = expert.invoke({"messages": [{"role": "user", "content": task}]})
        return get_message_text(result["messages"][-1])  # 전문가의 마지막 말만 돌려줍니다

    return ask_expert

def run_case(title, question, boss_replies, calc_replies, doc_replies):
    boss_model = ScriptedClaude(replies=boss_replies)
    calc_model = ScriptedClaude(replies=calc_replies)
    doc_model = ScriptedClaude(replies=doc_replies)

    calc_expert = create_agent(model=calc_model, tools=[multiply, add],
                               system_prompt="당신은 계산 전문가입니다. 계산은 도구로 하고, 결과를 마지막 말에 담으세요.")
    doc_expert = create_agent(model=doc_model, tools=[search_documents],
                              system_prompt="당신은 문서 전문가입니다. 문서를 검색하고, 찾은 내용을 마지막 말에 담으세요.")
    boss = create_agent(
        model=boss_model,
        tools=[
            make_expert_tool("ask_calc_expert", "계산이 필요한 일을 계산 전문가에게 맡깁니다.", calc_expert),
            make_expert_tool("ask_doc_expert", "쇼핑몰 규정을 문서 전문가에게 물어봅니다.", doc_expert),
        ],
        system_prompt="당신은 팀장입니다. 직접 계산하거나 검색하지 말고, 알맞은 전문가에게 맡긴 뒤 결과를 모아 답하세요.",
    )

    final = boss.invoke({"messages": [{"role": "user", "content": question}]})
    print(f"\n[{title}] 질문: {question}")
    reports = [m for m in final["messages"] if isinstance(m, ToolMessage)]
    for report in reports:
        print(f" 팀장이 받은 보고: {report.name} -> {get_message_text(report)}")
    if len(reports) == 0:
        print(" 팀장이 받은 보고: (없음)")
    print(f" 팀장의 최종 답: {get_message_text(final['messages'][-1])}")
    total = boss_model.count + calc_model.count + doc_model.count
    print(f" 모델 호출 횟수: 팀장 {boss_model.count} / 계산 전문가 {calc_model.count} / 문서 전문가 {doc_model.count} / 합계 {total}")

if __name__ == "__main__":
    run_case(
        "1. 계산을 맡김", "17 곱하기 23은 얼마야?",
        boss_replies=[reply(calls=[call("ask_calc_expert", {"task": "17 곱하기 23을 계산해 주세요"}, 1)]),
                      reply("17 곱하기 23은 391입니다.")],
        calc_replies=[reply(calls=[call("multiply", {"a": 17, "b": 23}, 1)]), reply("391입니다.")],
        doc_replies=[],
    )
    run_case(
        "2. 아무에게도 안 맡김", "안녕하세요",
        boss_replies=[reply("안녕하세요! 무엇을 도와드릴까요?")],
        calc_replies=[],
        doc_replies=[],
    )
    run_case(
        "3. 두 전문가에게 한 번에 맡김", "배송비 규정을 찾아서 25000원 상품의 총액을 알려 줘.",
        boss_replies=[reply(calls=[call("ask_doc_expert", {"task": "배송비 규정을 찾아 주세요"}, 1),
                                   call("ask_calc_expert", {"task": "25000과 3000을 더해 주세요"}, 2)]),
                      reply("배송비는 3,000원이어서 총액은 28,000원입니다.")],
        calc_replies=[reply(calls=[call("add", {"a": 25000, "b": 3000}, 1)]), reply("28000입니다.")],
        doc_replies=[reply(calls=[call("search_documents", {"question": "배송비 규정"}, 1)]),
                     reply("배송비는 3,000원이고 30,000원 이상이면 무료입니다.")],
    )
```

**실행**

```bash
python -m scripts.subagent_fake
```

**실제 출력**

```text
[1. 계산을 맡김] 질문: 17 곱하기 23은 얼마야?
 팀장이 받은 보고: ask_calc_expert -> 391입니다.
 팀장의 최종 답: 17 곱하기 23은 391입니다.
 모델 호출 횟수: 팀장 2 / 계산 전문가 2 / 문서 전문가 0 / 합계 4

[2. 아무에게도 안 맡김] 질문: 안녕하세요
 팀장이 받은 보고: (없음)
 팀장의 최종 답: 안녕하세요! 무엇을 도와드릴까요?
 모델 호출 횟수: 팀장 1 / 계산 전문가 0 / 문서 전문가 0 / 합계 1

[3. 두 전문가에게 한 번에 맡김] 질문: 배송비 규정을 찾아서 25000원 상품의 총액을 알려 줘.
 팀장이 받은 보고: ask_doc_expert -> 배송비는 3,000원이고 30,000원 이상이면 무료입니다.
 팀장이 받은 보고: ask_calc_expert -> 28000입니다.
 팀장의 최종 답: 배송비는 3,000원이어서 총액은 28,000원입니다.
 모델 호출 횟수: 팀장 2 / 계산 전문가 2 / 문서 전문가 2 / 합계 6
```

계산 한 번을 시키는 데 Claude를 4번 부릅니다(팀장 2 + 전문가 2). 전문가를 거칠 때마다 **호출이 곱해지는** 구조입니다.

### 실습 2. 진짜 Claude로 팀장과 전문가 돌리기

계산 전문가는 `tools`(곱셈, 덧셈, 나눗셈, 글자 수, 시각), 문서 전문가는 42단계의 문서 검색 도구(`search_documents`)를 가집니다. 팀장은 두 전문가를 부르는 도구 2개만 가집니다. 세 Agent의 역할 안내문(`CALC_PROMPT`, `DOC_PROMPT`, `BOSS_PROMPT`)은 실습 5에서 `chatbot.py`로 옮기므로, 아래 코드는 옮긴 뒤의 모습입니다(맨 위 `from chatbot import` 줄).

`make_expert_tool`에 `log`가 더해졌습니다. 전문가가 맡은 일과 쓴 도구를 따로 기록해서, 팀장이 받는 보고에는 없는 **전문가의 중간 과정**을 볼 수 있게 합니다.

**경로:** `scripts/subagent_real.py`

```python
# 진짜 Claude로 팀장과 전문가(Sub-Agent) 실행하기 (터미널 실습)
# 실행: python -m scripts.subagent_real

import getpass
import tomllib

import anthropic
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (BOSS_PROMPT, CALC_PROMPT, DOC_PROMPT, auth_sign_in, auth_sign_out, create_gemini_client,
                     get_message_text, make_doc_llm, tools)
from scripts.agent_docs import make_doc_search_tool

def make_expert_tool(name, description, expert, log):
    # 전문가 Agent를 도구 하나로 포장합니다. 전문가가 한 일은 log에 따로 기록합니다. (3단계 함수에 기록 기능을 더함)
    @tool(name, description=description)
    def ask_expert(task: str) -> str:
        result = expert.invoke({"messages": [{"role": "user", "content": task}]}, config={"recursion_limit": 25})
        used = []
        for message in result["messages"]:
            if isinstance(message, AIMessage):
                for tool_call in message.tool_calls:
                    used.append(f"{tool_call['name']}({tool_call['args']})")
        log.append({"expert": name, "task": task, "used": used})
        return get_message_text(result["messages"][-1])

    return ask_expert

def build_team(boss_llm, calc_llm, doc_llm, search_tool, log):
    # 계산 전문가, 문서 전문가, 팀장을 만들어 팀장을 돌려줍니다.
    calc_expert = create_agent(model=calc_llm, tools=tools, system_prompt=CALC_PROMPT)
    doc_expert = create_agent(model=doc_llm, tools=[search_tool], system_prompt=DOC_PROMPT)
    boss_tools = [
        make_expert_tool("ask_calc_expert", "계산, 지금 시각, 글자 수 세기를 계산 전문가에게 맡깁니다.", calc_expert, log),
        make_expert_tool("ask_doc_expert", "쇼핑몰 규정(배송, 환불, 교환, 회원 등급)을 문서 전문가에게 물어봅니다.", doc_expert, log),
    ]
    return create_agent(model=boss_llm, tools=boss_tools, system_prompt=BOSS_PROMPT)

def ask_boss(boss, question):
    # 돌려주는 값: (팀장의 최종 답, 팀장이 받은 보고 목록 [(전문가 이름, 보고 글)])
    final = boss.invoke({"messages": [{"role": "user", "content": question}]}, config={"recursion_limit": 50})
    reports = []
    for message in final["messages"]:
        if isinstance(message, ToolMessage):
            reports.append((message.name, get_message_text(message)))
    answer = get_message_text(final["messages"][-1])
    if answer == "":
        answer = "답을 만들지 못했어요."
    return answer, reports

QUESTIONS = [
    "17 곱하기 23은 얼마야?",
    "교환은 어떤 경우에 되나요?",
    "문서에서 배송비 규정을 찾아서, 25000원짜리 상품 하나를 사면 상품값과 배송비를 합쳐 얼마인지 계산해 줘.",
    "오늘 서울 날씨는 어때요?",
]

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
    supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
    llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)

    expert_log = []
    doc_log = []
    search_tool = make_doc_search_tool(gemini, supabase, make_doc_llm(llm), doc_log)
    boss = build_team(llm, llm, llm, search_tool, expert_log)

    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    try:
        for question in QUESTIONS:
            expert_log.clear()
            doc_log.clear()
            print(f"\n질문: {question}")
            answer, reports = ask_boss(boss, question)
            for item in expert_log:
                used = ", ".join(item["used"]) if item["used"] else "(도구 안 씀)"
                print(f" [{item['expert']}] 맡은 일: {item['task']} / 쓴 도구: {used}")
            for name, text in reports:
                print(f" 팀장이 받은 보고: {name} -> {text}")
            if len(reports) == 0:
                print(" 팀장이 받은 보고: (없음)")
            print(f"답: {answer}")
            for item in doc_log:
                print(f" 문서 검색 안쪽 Claude: 상태 {item['status']} / 입력 {item['in']} / 출력 {item['out']}")
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)

    auth_sign_out(supabase)
```

**실행** (이메일과 비밀번호를 직접 입력하므로 다른 명령과 함께 붙여넣지 않고 혼자 실행합니다)

```bash
python -m scripts.subagent_real
```

**실제 출력**

```text
질문: 17 곱하기 23은 얼마야?
 [ask_calc_expert] 맡은 일: 17 곱하기 23은 얼마인지 계산해 주세요. / 쓴 도구: multiply({'a': 17, 'b': 23})
 팀장이 받은 보고: ask_calc_expert -> 17 곱하기 23은 391입니다.
답: 17 곱하기 23은 **391**입니다.

질문: 교환은 어떤 경우에 되나요?
 [ask_doc_expert] 맡은 일: 쇼핑몰 교환 규정을 알려주세요. 교환이 가능한 경우와 불가능한 경우, 교환 신청 기간, 조건(상품 상태, 배송비 부담 등)을 포함해 주세요. / 쓴 도구: search_documents({'question': '쇼핑몰 교환 규정: 교환이 가능한 경우와 불가능한 경우, 교환 신청 기간, 상품 상태 조건, 배송비 부담'}), search_documents({'question': '교환이 불가능한 경우와 교환 상품의 상태 조건(사용 여부, 포장, 택 등)은 무엇인가요?'})
 팀장이 받은 보고: ask_doc_expert -> 쇼핑몰 안내 문서에서 찾은 교환 규정은 다음과 같습니다.

**1. 교환 가능한 경우**
- 상품이 불량이거나 잘못 배송된 경우

**2. 교환 신청 기간**
- 상품을 받은 날부터 30일 안

**3. 배송비 부담**
- 불량이거나 잘못 배송된 경우: 초록상점이 부담합니다.
- 단순 변심으로 교환하는 경우: 왕복 배송비 6,000원을 고객이 부담합니다.

**확인되지 않은 내용**
- **교환이 불가능한 경우**: 문서에서 찾지 못했습니다.
- **상품 상태 조건**(사용 여부, 포장, 택 등): 문서에서 찾지 못했습니다.

이 두 항목은 문서에 없으므로 제가 확인해서 말씀드릴 수 없습니다. 고객센터에 문의하시면 정확한 기준을 확인하실 수 있습니다.

**출처:** docs/shop_guide.txt #3 (교환 및 배송비 관련 항목). 교환 불가 조건과 상품 상태 조건은 별도 검색을 했지만 관련 내용이 없었습니다.
답: 교환 규정 문서에서 확인된 내용은 다음과 같습니다.

**교환이 되는 경우**
- 상품이 불량이거나 잘못 배송된 경우

**교환 신청 기간**
- 상품을 받은 날부터 30일 이내

**배송비**
- 불량이거나 잘못 배송된 경우: 초록상점이 부담합니다.
- 단순 변심으로 교환하는 경우: 왕복 배송비 6,000원을 고객이 부담합니다.

문서에 단순 변심 교환의 배송비가 적혀 있으므로 단순 변심 교환도 가능한 것으로 보이지만, 교환 가능 조건에는 불량과 오배송만 나와 있어 명확하지 않습니다. 또한 교환이 불가능한 경우와 상품 상태 조건(사용 여부, 포장, 택 등)은 문서에서 확인되지 않았습니다.

정확한 기준은 고객센터에 문의해 주시면 확인하실 수 있습니다. 교환을 원하시는 상품이 있다면 상황(불량, 오배송, 단순 변심 중 어느 경우인지)을 알려주세요. 그에 맞춰 더 구체적으로 안내해 드리겠습니다.
 문서 검색 안쪽 Claude: 상태 ok / 입력 1520 / 출력 277
 문서 검색 안쪽 Claude: 상태 not_found / 입력 1508 / 출력 91

질문: 문서에서 배송비 규정을 찾아서, 25000원짜리 상품 하나를 사면 상품값과 배송비를 합쳐 얼마인지 계산해 줘.
 [ask_doc_expert] 맡은 일: 쇼핑몰 배송비 규정을 찾아 주세요. 기본 배송비, 무료 배송 기준 금액(조건), 조건에 따른 배송비 금액을 정확히 알려 주세요. 특히 상품 금액 25000원일 때 배송비가 얼마인지 확인해 주세요. / 쓴 도구: search_documents({'question': '쇼핑몰 배송비 규정: 기본 배송비, 무료 배송 기준 금액 및 조건, 조건별 배송비'})
 팀장이 받은 보고: ask_doc_expert -> 상품 금액이 25,000원이면 **배송비는 3,000원**입니다.

**배송비 규정 (출처: docs/shop_guide.txt #2, docs/membership.txt #2)**

- **기본 배송비:** 3,000원
- **무료 배송 기준:** 30,000원 이상 구매 시 무료
- **추가 배송비:** 제주 및 도서 산간 지역은 배송비가 2,000원 더 붙습니다.
- **우수 등급 예외:** 최근 6개월간 100,000원 이상 구매한 우수 등급 회원은 배송비가 항상 무료입니다.

**25,000원 주문에 적용하면**

- 30,000원 미만이므로 무료 배송 기준에 해당하지 않습니다.
- 일반 지역이면 배송비 3,000원입니다.
- 제주 또는 도서 산간 지역이면 3,000원에 2,000원이 더해져 5,000원입니다.
- 우수 등급 회원이면 배송비는 0원입니다.

문서에는 제주 지역 주문이 30,000원 이상일 때처럼 여러 조건이 겹치는 경우의 규정은 없습니다. 그런 경우는 확인할 수 없습니다.
답: **상품 25,000원 + 배송비 3,000원 = 총 28,000원**입니다.

배송비는 문서(docs/shop_guide.txt #2, docs/membership.txt #2)에 따라 다음과 같이 적용됩니다.

- **기본 배송비:** 3,000원
- **무료 배송 기준:** 30,000원 이상 구매 시 무료입니다. 25,000원은 이 기준에 못 미칩니다.
- **제주 및 도서 산간 지역:** 배송비가 2,000원 추가되어 총 5,000원이 되며, 이 경우 합계는 30,000원입니다.
- **우수 등급 회원:** 최근 6개월간 100,000원 이상 구매한 회원은 배송비가 항상 무료이므로, 이 경우 합계는 25,000원입니다.

문서에는 제주 지역이면서 30,000원 이상 주문하는 등 여러 조건이 겹치는 경우에 대한 규정이 없으니, 그런 상황이라면 고객센터에 확인하시는 것이 좋습니다.
 문서 검색 안쪽 Claude: 상태 ok / 입력 1450 / 출력 282

질문: 오늘 서울 날씨는 어때요?
 팀장이 받은 보고: (없음)
답: 죄송하지만 저는 실시간 날씨 정보를 확인할 수 없어서 오늘 서울 날씨를 정확히 알려드리기 어렵습니다. 기상청 날씨누리(weather.go.kr)나 네이버·카카오 날씨 검색에서 바로 확인하실 수 있습니다.

쇼핑몰 관련해서는 배송, 환불, 교환, 회원 등급 규정이나 주문 건에 대해 도와드릴 수 있습니다. 궁금하신 점이 있으면 말씀해 주세요.
```

**읽은 것**

- 곱셈은 계산 전문가가 `multiply`로 처리했고, 날씨는 팀장이 아무에게도 맡기지 않고 직접 답했습니다(42단계 단일 Agent와 같은 판단).
- **팀장이 질문을 부풀렸습니다.** 사용자는 "교환은 어떤 경우에 되나요?"라고 물었는데, 팀장이 문서 전문가에게 "교환이 불가능한 경우, 상품 상태 조건도 포함해 주세요"라고 맡겼습니다. 전문가는 검색을 한 번 더 했고, 그 검색은 `not_found`였습니다(안쪽 Claude 입력 1508 토큰이 빈손). 사람을 한 단계 끼우면 요청이 전달되면서 커집니다.
- **팀장이 직접 덧셈을 했습니다.** 팀장 안내문에 "직접 계산하지 말라"고 썼지만 배송비 질문에서 계산 전문가를 부르지 않았습니다. 이번에는 답이 맞았습니다. 안내문은 **부탁이지 강제가 아닙니다.**
- 교환 질문의 최종 답에는 출처가 없습니다(문서 전문가의 보고에는 있었습니다). 출처 표기는 Claude가 매번 다시 쓰므로, 층이 하나 더 생기면 달라질 수 있습니다.

### 실습 3. 단일 Agent와 팀장+전문가 비교하기

같은 네 질문을 두 방식으로 돌려 Claude 호출 횟수, 입력/출력 토큰, 걸린 시간을 잽니다. 모델마다 `UsageCounter`(Claude 호출이 끝날 때마다 `on_llm_end`가 불려 횟수와 토큰을 더하는 장부)를 따로 붙여서, 누가 몇 번 불렀는지 나눠 셉니다. 단일 Agent는 42단계의 `build_tool_agent`를 **진짜 Claude로 처음** 돌립니다.

**경로:** `scripts/compare_single_team.py`

```python
# 단일 Agent와 팀장+전문가 구조를 같은 질문으로 비교하기: 호출 횟수, 토큰, 시간 (터미널 실습)
# 실행: python -m scripts.compare_single_team

import getpass
import time
import tomllib

import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.callbacks import BaseCallbackHandler
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (
    ask_tool_agent,
    auth_sign_in,
    auth_sign_out,
    build_tool_agent,
    create_gemini_client,
    make_doc_llm,
    tools,
)
from scripts.agent_docs import SYSTEM_PROMPT, make_doc_search_tool
from scripts.subagent_real import QUESTIONS, ask_boss, build_team

# 답에 꼭 들어 있어야 하는 글. 없으면 틀린 답으로 봅니다. (None이면 확인하지 않음)
MUST_CONTAIN = {
    "17 곱하기 23은 얼마야?": ["391"],
    "문서에서 배송비 규정을 찾아서, 25000원짜리 상품 하나를 사면 상품값과 배송비를 합쳐 얼마인지 계산해 줘.": ["28,000", "28000"],
}

class UsageCounter(BaseCallbackHandler):
    # Claude를 부를 때마다 횟수와 토큰을 세는 장부입니다. 모델 하나에 하나씩 붙입니다.
    def __init__(self):
        self.calls = 0
        self.in_tokens = 0
        self.out_tokens = 0

    def reset(self):
        self.calls = 0
        self.in_tokens = 0
        self.out_tokens = 0

    def on_llm_end(self, response, **kwargs):
        self.calls = self.calls + 1
        for generations in response.generations:
            for generation in generations:
                usage = getattr(generation.message, "usage_metadata", None) or {}
                self.in_tokens = self.in_tokens + usage.get("input_tokens", 0)
                self.out_tokens = self.out_tokens + usage.get("output_tokens", 0)

def total(counters):
    # (호출 횟수, 입력 토큰, 출력 토큰)의 합
    return (
        sum(c.calls for c in counters),
        sum(c.in_tokens for c in counters),
        sum(c.out_tokens for c in counters),
    )

def measure(run, counters):
    # run()을 실행하고 (답, 호출 횟수, 입력 토큰, 출력 토큰, 걸린 초)를 돌려줍니다.
    for counter in counters:
        counter.reset()
    start = time.perf_counter()
    answer = run()
    seconds = time.perf_counter() - start
    calls, in_tokens, out_tokens = total(counters)
    return answer, calls, in_tokens, out_tokens, seconds

def is_correct(question, answer):
    words = MUST_CONTAIN.get(question)
    if words is None:
        return "-"
    return "O" if any(word in answer for word in words) else "X"

def make_llm(api_key, counter):
    return ChatAnthropic(model="claude-haiku-5-5", api_key=api_key, max_tokens=1000, callbacks=[counter])

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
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

    sums = {"단일": [0, 0, 0, 0.0], "팀장+전문가": [0, 0, 0, 0.0]}
    try:
        for question in QUESTIONS:
            print(f"\n질문: {question}")

            holder = {}
            def run_single():
                answer, steps, in_tokens, out_tokens = ask_tool_agent(single, question)
                holder["agent_in"] = in_tokens
                return answer
            answer, calls, in_t, out_t, sec = measure(run_single, [single_c, single_inner_c])
            check = "일치" if holder["agent_in"] == single_c.in_tokens else "불일치"
            print(f" 단일      : Claude {calls}번 / 입력 {in_t} / 출력 {out_t} / {sec:.1f}초 / 정답 포함 {is_correct(question, answer)}"
                  f" (Agent 본인 {single_c.calls}번, 안쪽 {single_inner_c.calls}번, 토큰 검산 {check})")
            for i, value in enumerate([calls, in_t, out_t, sec]):
                sums["단일"][i] = sums["단일"][i] + value

            answer, calls, in_t, out_t, sec = measure(
                lambda: ask_boss(boss, question)[0], [boss_c, calc_c, doc_c, team_inner_c]
            )
            print(f" 팀장+전문가: Claude {calls}번 / 입력 {in_t} / 출력 {out_t} / {sec:.1f}초 / 정답 포함 {is_correct(question, answer)}"
                  f" (팀장 {boss_c.calls}, 계산 {calc_c.calls}, 문서 {doc_c.calls}, 안쪽 {team_inner_c.calls}번)")
            for i, value in enumerate([calls, in_t, out_t, sec]):
                sums["팀장+전문가"][i] = sums["팀장+전문가"][i] + value
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)

    print("\n네 질문 합계")
    for name, (calls, in_t, out_t, sec) in sums.items():
        print(f" {name}: Claude {calls}번 / 입력 {in_t} / 출력 {out_t} / {sec:.1f}초")
    single_total = sums["단일"][1] + sums["단일"][2]
    team_total = sums["팀장+전문가"][1] + sums["팀장+전문가"][2]
    if single_total > 0:
        print(f" 토큰(입력+출력) 비율: 팀장+전문가가 단일의 {team_total / single_total:.1f}배")
    if sums["단일"][3] > 0:
        print(f" 시간 비율: 팀장+전문가가 단일의 {sums['팀장+전문가'][3] / sums['단일'][3]:.1f}배")

    auth_sign_out(supabase)
```

**실행** (이메일과 비밀번호를 직접 입력하므로 혼자 실행합니다. 몇 분 걸릴 수 있습니다)

```bash
python -m scripts.compare_single_team
```

**실제 출력** (이메일은 가렸습니다)

```text
이메일: ***
비밀번호:

질문: 17 곱하기 23은 얼마야?
 단일      : Claude 2번 / 입력 2132 / 출력 85 / 1.4초 / 정답 포함 O (Agent 본인 2번, 안쪽 0번, 토큰 검산 일치)
 팀장+전문가: Claude 4번 / 입력 3168 / 출력 220 / 3.2초 / 정답 포함 O (팀장 2, 계산 2, 문서 0, 안쪽 0번)

질문: 교환은 어떤 경우에 되나요?
 단일      : Claude 3번 / 입력 3741 / 출력 427 / 3.9초 / 정답 포함 - (Agent 본인 2번, 안쪽 1번, 토큰 검산 일치)
 팀장+전문가: Claude 5번 / 입력 4943 / 출력 1363 / 8.7초 / 정답 포함 - (팀장 2, 계산 0, 문서 2, 안쪽 1번)

질문: 문서에서 배송비 규정을 찾아서, 25000원짜리 상품 하나를 사면 상품값과 배송비를 합쳐 얼마인지 계산해 줘.
 단일      : Claude 4번 / 입력 5299 / 출력 724 / 5.4초 / 정답 포함 O (Agent 본인 3번, 안쪽 1번, 토큰 검산 일치)
 팀장+전문가: Claude 5번 / 입력 5211 / 출력 1467 / 10.4초 / 정답 포함 O (팀장 2, 계산 0, 문서 2, 안쪽 1번)

질문: 오늘 서울 날씨는 어때요?
 단일      : Claude 1번 / 입력 1030 / 출력 260 / 1.6초 / 정답 포함 - (Agent 본인 1번, 안쪽 0번, 토큰 검산 일치)
 팀장+전문가: Claude 1번 / 입력 674 / 출력 335 / 2.2초 / 정답 포함 - (팀장 1, 계산 0, 문서 0, 안쪽 0번)

네 질문 합계
 단일: Claude 10번 / 입력 12202 / 출력 1496 / 12.2초
 팀장+전문가: Claude 15번 / 입력 13996 / 출력 3385 / 24.4초
 토큰(입력+출력) 비율: 팀장+전문가가 단일의 1.3배
 시간 비율: 팀장+전문가가 단일의 2.0배
```

| 질문          | 방식        | Claude 호출 | 입력  | 출력 | 시간   |
| ------------- | ----------- | ----------- | ----- | ---- | ------ |
| 17 곱하기 23  | 단일        | 2           | 2132  | 85   | 1.4초  |
|               | 팀장+전문가 | 4           | 3168  | 220  | 3.2초  |
| 교환          | 단일        | 3           | 3741  | 427  | 3.9초  |
|               | 팀장+전문가 | 5           | 4943  | 1363 | 8.7초  |
| 배송비 + 계산 | 단일        | 4           | 5299  | 724  | 5.4초  |
|               | 팀장+전문가 | 5           | 5211  | 1467 | 10.4초 |
| 서울 날씨     | 단일        | 1           | 1030  | 260  | 1.6초  |
|               | 팀장+전문가 | 1           | 674   | 335  | 2.2초  |
| **합계**      | 단일        | 10          | 12202 | 1496 | 12.2초 |
|               | 팀장+전문가 | 15          | 13996 | 3385 | 24.4초 |

**읽은 것** (한 번 잰 값이라 다시 돌리면 달라집니다)

- 도구 6개짜리 이 예제에서는 단일 Agent가 **더 빠르고(2.0배), 토큰도 적었고(1.3배), 정답은 같았습니다.** 문서가 "도구가 적으면 Agent 하나"를 권하는 것과 맞는 결과입니다.
- 가장 큰 차이는 **출력 토큰(2.3배)**입니다. 전문가가 보고서를 쓰고 팀장이 다시 풀어 쓰기 때문입니다(교환 질문 출력 427 → 1363).
- 입력 토큰은 항상 늘지는 않았습니다. 위임이 필요 없는 날씨 질문은 팀장이 더 적었습니다(674 대 1030). 팀장은 도구가 2개뿐이라 매 호출에 실리는 도구 설명이 짧기 때문으로 **추정**합니다(따로 재지는 않았습니다).
- 배송비 질문에서 팀장은 이번에도 계산 전문가를 부르지 않았습니다(실습 2와 같음).
- `토큰 검산 일치`는 단일 Agent의 `ask_tool_agent` 합계와 장부 합계가 같다는 뜻입니다. 문서 검색 안쪽의 Claude도 장부에 잡힙니다.
- 한도에 걸리는 경우는 진짜 Claude로 시험하지 못했습니다.

### 실습 4. 팀 구조의 안전장치

팀 구조에서만 생기는 위험을 가짜 Claude로 일부러 일으킵니다. API 비용이 없습니다.

| 새로 나오는 것          | 하는 일                                                                                                               |
| ----------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `CallBudget`            | 팀 전체가 Claude를 부를 수 있는 횟수 장부. 모든 모델에 같은 장부를 붙인다                                             |
| `raise_error = True`    | 콜백 안에서 난 오류를 삼키지 않고 위로 올려 보낸다. 이 줄을 끄면 오류 로그만 찍히고 팀이 계속 돈다(샌드박스에서 확인) |
| `check_no_nesting`      | 전문가에게 다른 전문가(`ask_`로 시작하는 도구)를 주면 막는다                                                          |
| `build_safe_team`       | 팀장과 전문가를 모두 `build_tool_agent`(호출 한도 + 도구 오류 처리)로 만든다                                          |
| `make_safe_expert_tool` | 전문가를 한도와 오류 처리가 있는 `ask_tool_agent`로 실행한다                                                          |

이 함수들은 실습 5에서 `chatbot.py`로 옮기므로, 실험 파일은 가져다 쓰는 코드만 남습니다.

**경로:** `scripts/subagent_safety.py`

```python
# 팀장+전문가 구조의 안전장치 실험 (터미널 실습, API 호출 없음)
# 실행: python -m scripts.subagent_safety

from chatbot import CallBudget, ask_safe_boss, build_safe_team, check_no_nesting, make_safe_expert_tool, multiply
from scripts.agent_lib_test import ScriptedClaude, call, reply
from scripts.subagent_fake import search_documents
from scripts.subagent_real import ask_boss as ask_plain_boss
from scripts.subagent_real import build_team as build_plain_team

def endless(tool_name, args):
    # 같은 도구를 끝없이 부탁하는 가짜 답 목록 (번호만 바뀜)
    return [reply(calls=[call(tool_name, args(n), n)]) for n in range(1, 80)]

def show_plain(label, run):
    try:
        answer, reports = run()
        print(f" {label}: 정상 종료 / 보고 {len(reports)}개")
    except Exception as e:
        print(f" {label}: 프로그램 오류 {type(e).__name__}")

if __name__ == "__main__":
    print("[1] 전문가 안에서 도구가 예외를 낼 때 (0으로 나누기)")
    def zero_models():
        boss = ScriptedClaude(replies=[reply(calls=[call("ask_calc_expert", {"task": "1을 0으로 나눠 주세요"}, 1)]),
                                       reply("계산할 수 없다고 합니다.")])
        calc = ScriptedClaude(replies=[reply(calls=[call("divide", {"a": 1, "b": 0}, 1)]), reply("0으로는 나눌 수 없어요.")])
        return boss, calc, ScriptedClaude(replies=[])
    boss_m, calc_m, doc_m = zero_models()
    show_plain("보호 없음(4단계 팀)", lambda: ask_plain_boss(build_plain_team(boss_m, calc_m, doc_m, search_documents, []), "q"))
    boss_m, calc_m, doc_m = zero_models()
    answer, reports = ask_safe_boss(build_safe_team(boss_m, calc_m, doc_m, search_documents, []), "q")
    print(f" 보호 있음: 정상 종료 / 보고: {reports[0][1]}")

    print("\n[2] 전문가가 도구를 끝없이 부탁할 때")
    def endless_expert_models():
        boss = ScriptedClaude(replies=[reply(calls=[call("ask_calc_expert", {"task": "계산해 주세요"}, 1)]),
                                       reply("전문가가 끝내지 못했다고 합니다.")])
        calc = ScriptedClaude(replies=endless("multiply", lambda n: {"a": n, "b": 2}))
        return boss, calc, ScriptedClaude(replies=[])
    boss_m, calc_m, doc_m = endless_expert_models()
    show_plain("보호 없음(4단계 팀)", lambda: ask_plain_boss(build_plain_team(boss_m, calc_m, doc_m, search_documents, []), "q"))
    boss_m, calc_m, doc_m = endless_expert_models()
    answer, reports = ask_safe_boss(build_safe_team(boss_m, calc_m, doc_m, search_documents, []), "q")
    print(f" 보호 있음: 정상 종료 / 보고: {reports[0][1]} / 전문가 Claude 호출 {calc_m.count}번")

    print("\n[3] 팀장과 전문가가 모두 끝없이 반복할 때 (Claude 호출 횟수)")
    def endless_team_models(budget=None):
        callbacks = [budget] if budget is not None else []
        boss = ScriptedClaude(replies=endless("ask_calc_expert", lambda n: {"task": f"{n}번째 일"}), callbacks=callbacks)
        calc = ScriptedClaude(replies=endless("multiply", lambda n: {"a": n, "b": 2}), callbacks=callbacks)
        return boss, calc, ScriptedClaude(replies=[], callbacks=callbacks)
    boss_m, calc_m, doc_m = endless_team_models()
    answer, reports = ask_safe_boss(build_safe_team(boss_m, calc_m, doc_m, search_documents, []), "q")
    print(f" 예산 없음: {answer} / Claude 호출 합계 {boss_m.count + calc_m.count + doc_m.count}번 (팀장 {boss_m.count}, 계산 {calc_m.count})")
    budget = CallBudget(max_calls=12)
    boss_m, calc_m, doc_m = endless_team_models(budget)
    answer, reports = ask_safe_boss(build_safe_team(boss_m, calc_m, doc_m, search_documents, []), "q", budget)
    print(f" 예산 12번: {answer} / Claude 호출 합계 {boss_m.count + calc_m.count + doc_m.count}번 (팀장 {boss_m.count}, 계산 {calc_m.count})")

    print("\n[4] 전문가에게 다른 전문가를 도구로 주려 할 때")
    try:
        check_no_nesting([multiply, make_safe_expert_tool("ask_other_expert", "다른 전문가", None, [])])
    except ValueError as e:
        print(" 막힘:", e)
```

**실행**

```bash
python -m scripts.subagent_safety
```

**실제 출력**

```text
[1] 전문가 안에서 도구가 예외를 낼 때 (0으로 나누기)
 보호 없음(4단계 팀): 프로그램 오류 ZeroDivisionError
 보호 있음: 정상 종료 / 보고: 0으로는 나눌 수 없어요.

[2] 전문가가 도구를 끝없이 부탁할 때
 보호 없음(4단계 팀): 프로그램 오류 GraphRecursionError
 보호 있음: 정상 종료 / 보고: 5바퀴를 돌아도 끝나지 않아서 멈췄어요. / 전문가 Claude 호출 5번

[3] 팀장과 전문가가 모두 끝없이 반복할 때 (Claude 호출 횟수)
 예산 없음: 5바퀴를 돌아도 끝나지 않아서 멈췄어요. / Claude 호출 합계 30번 (팀장 5, 계산 25)
Error in CallBudget.on_chat_model_start callback: BudgetExceeded('Claude 호출 예산 12번을 넘었어요.')
 예산 12번: Claude 호출 예산(12번)을 넘겨서 멈췄어요. / Claude 호출 합계 12번 (팀장 2, 계산 10)

[4] 전문가에게 다른 전문가를 도구로 주려 할 때
 막힘: 전문가에게 다른 전문가를 도구로 줄 수 없어요: ask_other_expert
```

(출력의 "4단계 팀"은 이 단계 실습 2의 보호 없는 팀(`build_team`)을 말합니다.)

**읽은 것**

- **[1], [2]** 보호 없는 팀은 전문가 하나의 오류나 끝없는 반복으로 **프로그램 전체가 죽습니다.** 보호 있는 팀은 오류와 한도 초과가 전문가의 **보고**가 되어 팀장에게 전달됩니다.
- **[3]** 한도만 있으면 한 번의 질문에 Claude를 **30번** 부릅니다. 팀장 5바퀴 × 전문가 바퀴가 곱해지기 때문입니다. `CallBudget`을 붙이면 12번에서 멈춥니다. 중간의 `Error in CallBudget...` 줄은 LangChain이 남기는 기록이며 정상입니다.
- **[4]** 전문가 안에 전문가가 들어가면 위 곱셈이 더 커지므로 구조로 막습니다.

### 실습 5. `chatbot.py`로 옮기기

실습 4에서 만든 함수와 프롬프트 3개를 `chatbot.py`로 옮기고, `subagent_real.py`와 `subagent_safety.py`는 `chatbot.py`에서 가져다 쓰도록 고칩니다. 프롬프트가 한 곳에만 있어야 나중에 고칠 때 어긋나지 않습니다.

`chatbot.py` 위쪽 import에 한 줄을 추가합니다(`from langgraph.errors import GraphRecursionError` 아래).

```python
from langchain_core.callbacks import BaseCallbackHandler
```

파일 맨 끝에 추가한 코드입니다.

```python
CALC_PROMPT = "당신은 계산 전문가입니다. 계산, 시각, 글자 수는 도구로 확인하고, 결과를 마지막 말에 한두 문장으로 담으세요."
DOC_PROMPT = (
    "당신은 쇼핑몰 문서 전문가입니다. 규정은 search_documents 도구로 확인하고, "
    "찾은 내용과 출처를 마지막 말에 담으세요. 문서에 없으면 없다고 말하세요."
)
BOSS_PROMPT = (
    "당신은 쇼핑몰 안내 팀장입니다. 직접 계산하거나 문서를 찾지 말고, "
    "계산, 시각, 글자 수는 ask_calc_expert에, 쇼핑몰 규정은 ask_doc_expert에 맡기세요. "
    "전문가의 보고를 바탕으로 사용자에게 답하세요. 전문가가 필요 없는 질문은 바로 답하세요."
)

class BudgetExceeded(Exception):
    pass

class CallBudget(BaseCallbackHandler):
    # 팀 전체가 Claude를 부를 수 있는 횟수의 예산. 모든 모델에 같은 장부를 붙입니다.
    raise_error = True  # 예산을 넘으면 오류를 삼키지 않고 위로 올려 보냅니다

    def __init__(self, max_calls):
        self.max_calls = max_calls
        self.calls = 0

    def on_chat_model_start(self, serialized, messages, **kwargs):
        self.calls = self.calls + 1
        if self.calls > self.max_calls:
            raise BudgetExceeded(f"Claude 호출 예산 {self.max_calls}번을 넘었어요.")

def check_no_nesting(tool_list):
    # 전문가에게 다른 전문가(ask_로 시작하는 도구)를 주면 전문가 안에서 또 전문가가 일하게 되므로 막습니다.
    for t in tool_list:
        if t.name.startswith("ask_"):
            raise ValueError(f"전문가에게 다른 전문가를 도구로 줄 수 없어요: {t.name}")

def make_safe_expert_tool(name, description, expert, log):
    # 전문가를 도구로 포장합니다. 전문가는 한도와 오류 처리가 있는 ask_tool_agent로 실행합니다.
    @tool(name, description=description)
    def ask_expert(task: str) -> str:
        answer, steps, in_tokens, out_tokens = ask_tool_agent(expert, task)
        used = [f"{s['name']}({s['args']})" for s in steps]
        log.append({"expert": name, "task": task, "used": used})
        return answer

    return ask_expert

def build_safe_team(boss_llm, calc_llm, doc_llm, search_tool, log):
    # 팀장과 전문가 모두 build_tool_agent(호출 한도 + 도구 오류 처리)로 만듭니다.
    calc_tools = list(tools)
    doc_tools = [search_tool]
    check_no_nesting(calc_tools)
    check_no_nesting(doc_tools)
    calc_expert = build_tool_agent(calc_llm, tool_list=calc_tools, system_prompt=CALC_PROMPT)
    doc_expert = build_tool_agent(doc_llm, tool_list=doc_tools, system_prompt=DOC_PROMPT)
    boss_tools = [
        make_safe_expert_tool("ask_calc_expert", "계산, 지금 시각, 글자 수 세기를 계산 전문가에게 맡깁니다.", calc_expert, log),
        make_safe_expert_tool("ask_doc_expert", "쇼핑몰 규정(배송, 환불, 교환, 회원 등급)을 문서 전문가에게 물어봅니다.", doc_expert, log),
    ]
    return build_tool_agent(boss_llm, tool_list=boss_tools, system_prompt=BOSS_PROMPT)

def ask_safe_boss(boss, question, budget=None):
    # 돌려주는 값: (팀장의 최종 답, 팀장이 받은 보고 목록 [(전문가 이름, 보고 글)])
    try:
        answer, steps, in_tokens, out_tokens = ask_tool_agent(boss, question)
    except BudgetExceeded:
        return f"Claude 호출 예산({budget.max_calls}번)을 넘겨서 멈췄어요.", []
    return answer, [(s["name"], s["result"]) for s in steps]
```

**확인**

```bash
python -m scripts.subagent_safety
python -m scripts.subagent_fake
grep -n "BOSS_PROMPT = " chatbot.py scripts/*.py
```

`subagent_safety`와 `subagent_fake`의 출력은 위와 같았고, `grep`은 `chatbot.py:1068:BOSS_PROMPT = (` 한 줄만 나왔습니다.

---

### 자주 발생하는 오류

| 증상                                                                        | 원인                                                                                          | 해결                                                     |
| --------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| `ZeroDivisionError`로 프로그램이 멈춤                                       | `build_team`(보호 없는 팀)은 전문가 안의 도구 예외를 잡지 않음 (실습 4 [1]에서 실제로 확인)   | 전문가를 `build_tool_agent`로 만든다 (`build_safe_team`) |
| `GraphRecursionError`로 프로그램이 멈춤                                     | 전문가가 도구를 끝없이 부탁함. 보호 없는 팀에는 호출 한도가 없음 (실습 4 [2]에서 실제로 확인) | 전문가에 호출 한도를 건다 (`build_safe_team`)            |
| `Error in CallBudget.on_chat_model_start callback: ...` 줄이 찍힘           | 예산 초과를 알리는 LangChain의 기록. 팀은 정상적으로 멈춘 것 (실습 4 [3]에서 실제로 확인)     | 정상이므로 조치 없음                                     |
| 예산을 넘었는데 팀이 멈추지 않고 호출이 계속됨 (샌드박스에서 일부러 일으킴) | `CallBudget`의 `raise_error = True`가 없으면 콜백 오류를 삼킴                                 | `raise_error = True`를 둔다                              |
| `ModuleNotFoundError: No module named 'chatbot'` (샌드박스에서 일으킴)      | `chatbot.py`를 가져오는 파일을 `python scripts/파일.py`로 실행함                              | `python -m scripts.파일`처럼 `-m`으로 실행한다           |

---

### 확인 문제

**1.** Sub-Agent 구조에서 팀장은 전문가를 어떻게 부르나요? 팀장은 전문가가 한 일을 어디까지 볼 수 있나요?

<details>
<summary>정답 보기</summary>

전문가 Agent를 `@tool` 함수 안에서 `invoke`하도록 **도구로 포장**해서 팀장에게 줍니다. 팀장은 전문가의 **마지막 말(보고) 하나**만 받고, 전문가가 중간에 쓴 도구나 검색은 보지 못합니다. 그래서 `subagent_real.py`는 전문가가 한 일을 `log`에 따로 기록합니다.

</details>

**2.** 계산 한 번을 시키는 데 가짜 Claude 호출이 4번(팀장 2 + 전문가 2)이었습니다. 왜 한 번이 아니라 4번인가요?

<details>
<summary>정답 보기</summary>

팀장이 "전문가를 부르겠다"고 한 번, 전문가가 "곱셈 도구를 쓰겠다"고 한 번, 전문가가 도구 결과를 보고 보고를 쓰느라 한 번, 팀장이 보고를 보고 최종 답을 쓰느라 한 번 Claude를 부르기 때문입니다. 전문가를 거칠 때마다 호출이 곱해집니다.

</details>

**3.** 이 단계의 측정에서 단일 Agent와 팀장+전문가 중 어느 쪽이 더 빠르고 토큰이 적었나요? 이 결과를 모든 경우에 적용해도 되나요?

<details>
<summary>정답 보기</summary>

단일 Agent가 더 빨랐고(팀이 2.0배), 토큰도 적었습니다(팀이 1.3배, 출력은 2.3배). 정답은 같았습니다. 하지만 **도구 6개짜리 이 예제를 한 번 잰 값**이라 모든 경우에 적용할 수 없습니다. 문서는 영역이 뚜렷이 나뉘거나 도구가 많을 때 Sub-Agent가 값어치가 생긴다고 설명합니다.

</details>

**4.** 팀장 안내문에 "직접 계산하지 말라"고 썼는데도 배송비 질문에서 계산 전문가가 0번 불린 이유는 무엇인가요?

<details>
<summary>정답 보기</summary>

안내문(`system_prompt`)은 Claude에게 하는 **부탁이지 강제가 아니기** 때문입니다. 팀장은 `25,000 + 3,000`을 스스로 계산했습니다. 이번에는 답이 맞았지만, 도구로 확인했다는 보장이 필요하면 코드로 확인하는 장치가 따로 필요합니다.

</details>

**5.** 팀장과 전문가에게 각각 "바퀴 수 5번" 한도만 걸었을 때 한 질문에 Claude를 30번 부른 이유는 무엇인가요? 어떻게 막았나요?

<details>
<summary>정답 보기</summary>

한도가 각자에게만 걸려 있어서 **곱해졌기** 때문입니다. 팀장 5바퀴 동안 전문가가 한 번 불릴 때마다 전문가가 5바퀴씩 돌아 팀장 5 + 계산 전문가 25 = 30번이었습니다. `CallBudget`을 팀의 모든 모델에 같은 장부로 붙이고 `max_calls=12`를 걸어 12번에서 멈췄습니다.

</details>

**6.** `CallBudget`에서 `raise_error = True`는 왜 필요한가요? 전문가 안에 다른 전문가를 못 넣게 하는 `check_no_nesting`은 어떤 위험을 막나요?

<details>
<summary>정답 보기</summary>

LangChain은 콜백 안에서 난 오류를 기본으로 로그만 남기고 삼킵니다. `raise_error = True`가 있어야 예산 초과 오류가 위로 올라가 팀이 멈춥니다(끄면 호출 30번까지 계속됐습니다). `check_no_nesting`은 전문가 안에서 또 전문가가 일하는 **중첩**을 막아, 호출 횟수가 곱셈으로 더 커지는 것을 구조로 막습니다.

</details>

---

### 핵심 정리

- **Sub-Agent**는 전문가 Agent를 `@tool`로 포장해 팀장에게 도구로 주는 구조다. 팀장은 전문가의 마지막 말만 본다.
- 전문가를 거칠 때마다 Claude 호출이 곱해진다. 도구 6개짜리 예제에서는 단일 Agent가 더 빠르고(2.0배) 토큰도 적었다(1.3배, 출력 2.3배). 한 번 잰 값이다.
- 팀장은 질문을 부풀려 전달하기도 하고, 안내문과 달리 직접 계산하기도 한다. 안내문은 부탁이지 강제가 아니다.
- 팀 구조에서는 전문가의 오류와 끝없는 반복이 프로그램 전체를 멈출 수 있다. 전문가도 `build_tool_agent`로 만들어 오류와 한도를 보고로 바꾼다.
- 팀 전체의 Claude 호출은 `CallBudget`(`raise_error = True`)으로 막고, 전문가 안에 전문가를 넣는 중첩은 `check_no_nesting`으로 막는다.
- `chatbot.py`에 `CALC_PROMPT`, `DOC_PROMPT`, `BOSS_PROMPT`, `CallBudget`, `check_no_nesting`, `make_safe_expert_tool`, `build_safe_team`, `ask_safe_boss`를 추가했다. **한도와 예산에 걸리는 경우는 진짜 Claude로 아직 시험하지 못했다.**

### 참고 자료

- [LangChain Sub-Agent 문서 (팀장이 전문가를 도구로 부르는 구조, 맥락 분리)](https://docs.langchain.com/oss/python/langchain/multi-agent/subagents)
- [LangChain Agents 문서 (정의, `create_agent`, 재귀 한도)](https://docs.langchain.com/oss/python/langchain/agents)
- [LangChain 내장 미들웨어 문서 (`ModelCallLimitMiddleware`, `ToolCallLimitMiddleware`)](https://docs.langchain.com/oss/python/langchain/middleware/built-in)
