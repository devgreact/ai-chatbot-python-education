---

## 41. 갈림길과 반복: 조건부 화살표

> 브랜치: `41` · 이 단계에서 만든 파일: `scripts/graph_branch.py`, `scripts/graph_loop.py`, `scripts/graph_rag_branch.py`, `scripts/graph_rag_branch_test.py`, `chatbot.py`(함수 1개 추가)

### 이 단계의 목표

- 노드 뒤에 **갈림길**(조건부 화살표)을 세워, 상태에 따라 다른 노드로 보낸다.
- **되돌아가는 화살표**로 반복을 만들고, **멈춤 장치**를 반드시 넣는다.
- 40단계 RAG 그래프의 "이미 결과가 정해졌으면 건너뜀" 코드를 갈림길로 바꿔 없앤다.
- 기존 함수, 직선 그래프, 갈림길 그래프가 같은 결과를 내는지 비교한다.

### 핵심 개념

| 낱말 | 한마디로 | 이 단계의 예 |
|---|---|---|
| 일반 화살표 | 항상 같은 곳으로 가는 길 | `add_edge("say_big", END)` |
| 조건부 화살표 | 상태를 보고 **갈 곳을 고르는** 길 | `add_conditional_edges("check", route)` |
| 라우팅 함수 | 갈림길 안내원. 상태를 **읽기만** 하고 다음 노드의 이름표(또는 `END`)를 돌려준다. `add_node`로 등록하지 않는다 | `route`, `after_search` |
| `Literal[...]` | 라우팅 함수가 돌려줄 수 있는 값의 목록. 순서도에 갈림길 도착지를 그리려면 필요하다 | `-> Literal["say_big", "say_small", END]` |
| 반복 | 갈림길의 한 길이 앞쪽 노드(또는 자기 자신)로 되돌아가는 것 | `route`가 `"double"`을 돌려줌 |
| 멈춤 장치 | 반복이 끝나게 하는 조건. 직접 넣는 것이 원칙 | `steps >= 5`일 때 `END` |
| `recursion_limit` | 돌 수 있는 횟수의 한도. 넘으면 `GraphRecursionError` | `config={"recursion_limit": 8}` |
| 점선 `-.->` | 순서도에서 조건부 화살표 | `check -.-> say_big` |

문서에 따르면 라우팅 함수는 [현재 상태를 입력으로 받고 다음에 갈 노드의 이름을 돌려주며](https://docs.langchain.com/oss/python/langgraph/graph-api), `END`를 돌려주면 그래프가 멈춥니다. 같은 문서는 한 노드에는 조건부 화살표와 일반 화살표 중 하나만 쓰라고 안내합니다.

#### 질문과 답변

**Q. 남은 과정 알려줘.**

이 질문을 받은 시점은 41단계의 2/7이었고, 그때까지 정한 51개 브랜치 계획 그대로입니다.

*41단계*

| 단계 | 내용 |
|---|---|
| 1 | 브랜치 만들기 |
| 2 | 갈림길(조건부 화살표) 개념 |
| 3 | 첫 갈림길 그래프 실습 (Claude 없이) |
| 4 | 반복(되돌아가는 화살표)과 멈춤 조건 |
| 5 | 40단계 RAG 그래프의 "건너뜀"을 갈림길로 바꾸기 |
| 6 | `chatbot.py`에 반영, 기존 함수와 비교 |
| 7 | README 41, 보안 점검, 커밋, 푸시 |

*42~51단계*

| 브랜치 | 주제 |
|---|---|
| 42 | AI Agent (LLM이 다음 단계를 고르는 흐름) |
| 43 | Sub-Agent |
| 44 | LangSmith (실행 기록 추적) |
| 45 | 평가와 Guardrails |
| 46 | MCP |
| 47 | 최종 프로젝트 기획 |
| 48 | 구현 I |
| 49 | 구현 II |
| 50 | 복습과 시연 준비 |
| 51 | 배포와 시연 |

51단계 전에 결정할 것: 수강생에게 Anthropic, Gemini, Supabase 키를 어떻게 나눠 줄지, 실제 서비스 전에 Supabase의 "Confirm email"을 다시 켜기. (선택) README 01~03 보완, Supabase 테스트 데이터 정리.

---

### 실습 1. 첫 갈림길: 숫자에 따라 다른 노드로

Claude 없이 갈림길의 뼈대(라우팅 함수, `add_conditional_edges`, `Literal`)만 익힙니다.

- `route`는 `add_node`로 등록하지 않습니다. 메모판을 **읽기만** 하고 바꾸지 않으며, 다음 길만 알려 주는 안내원입니다. 메모판을 바꾸는 일은 노드가 합니다.
- `-> Literal["say_big", "say_small", END]`는 "이 함수는 괄호 안의 값 중 하나만 돌려준다"는 표시이고, LangGraph가 **갈 수 있는 길을 미리 알게** 해 줍니다.

**파일 만들기: `scripts/graph_branch.py`**

```python
# LangGraph 첫 갈림길: 숫자에 따라 다른 노드로 (Claude 없이, 터미널 실습)

from typing import Literal, TypedDict
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    number: int
    message: str

def check(state):
    print(" [노드 check] 받은 상태:", state)
    return {}

def say_big(state):
    print(" [노드 say_big]")
    return {"message": "큰 수예요"}

def say_small(state):
    print(" [노드 say_small]")
    return {"message": "작은 수예요"}

def route(state) -> Literal["say_big", "say_small", END]:
    # 갈림길 안내원: 다음에 갈 노드의 이름표를 돌려줍니다.
    if state["number"] < 0:
        return END
    if state["number"] >= 10:
        return "say_big"
    return "say_small"

builder = StateGraph(State)
builder.add_node("check", check)
builder.add_node("say_big", say_big)
builder.add_node("say_small", say_small)
builder.add_edge(START, "check")
builder.add_conditional_edges("check", route)
builder.add_edge("say_big", END)
builder.add_edge("say_small", END)
graph = builder.compile()

for number in [25, 3, -5]:
    print(f"\n[number={number}]")
    print("최종 상태:", graph.invoke({"number": number, "message": "(없음)"}))

print("\n그림(Mermaid 글)")
print(graph.get_graph().draw_mermaid())
```

**실행**

```bash
python scripts/graph_branch.py
```

**실행 결과**

```text
[number=25]
 [노드 check] 받은 상태: {'number': 25, 'message': '(없음)'}
 [노드 say_big]
최종 상태: {'number': 25, 'message': '큰 수예요'}

[number=3]
 [노드 check] 받은 상태: {'number': 3, 'message': '(없음)'}
 [노드 say_small]
최종 상태: {'number': 3, 'message': '작은 수예요'}

[number=-5]
 [노드 check] 받은 상태: {'number': -5, 'message': '(없음)'}
최종 상태: {'number': -5, 'message': '(없음)'}

그림(Mermaid 글)
---
config:
  flowchart:
    curve: linear
---
graph TD;
        __start__([<p>__start__</p>]):::first
        check(check)
        say_big(say_big)
        say_small(say_small)
        __end__([<p>__end__</p>]):::last
        __start__ --> check;
        check -.-> __end__;
        check -.-> say_big;
        check -.-> say_small;
        say_big --> __end__;
        say_small --> __end__;
        classDef default fill:#f2f0ff,line-height:1.2
        classDef first fill-opacity:0
        classDef last fill:#bfb6fc
```

| 입력        | 지나간 노드             | 최종 `message`         |
| ----------- | ----------------------- | ---------------------- |
| `number=25` | `check` → `say_big`     | `큰 수예요`            |
| `number=3`  | `check` → `say_small`   | `작은 수예요`          |
| `number=-5` | `check`에서 **바로 끝** | `(없음)` (바뀌지 않음) |

- 같은 그래프에 값만 다르게 넣었는데 **지나가는 길이 달라졌습니다.** 이것이 갈림길입니다.
- `-5`일 때는 `say_big`, `say_small`이 **아예 실행되지 않습니다.**
- 순서도의 `-.->`(점선)가 갈림길 화살표이고, `-->`(실선)는 항상 가는 화살표입니다.
- 라우팅 함수에 `Literal` 표시를 붙이지 않으면 실행은 되지만, 순서도에 갈림길 도착지로 가는 화살표가 그려지지 않았습니다.(샌드박스에서 확인)
- 이름표를 **오타**로 돌려주면 오류 없이 `wrote to unknown channel ... ignoring it`이라는 경고 한 줄만 나오고 그래프가 조용히 끝났습니다.(샌드박스에서 확인) 틀린 이름이 오류로 알려지지 않으므로 이름표를 정확히 맞춰야 합니다.

---

### 실습 2. 반복과 멈춤 장치

갈림길의 한 길이 **앞쪽 노드로 되돌아가면** 반복이 됩니다. 새 문법은 없고, 라우팅 함수가 자기 자신(`"double"`)을 돌려주면 됩니다.

```text
START → double ─┬→ double (되돌아감)
                └→ END    (멈춤)
```

멈추는 길이 없으면 그래프는 계속 돕니다. `recursion_limit`(돌 수 있는 횟수의 한도)에 닿으면 `GraphRecursionError`로 강제로 멈추지만, 샌드박스의 기본 한도는 **10007**이었습니다. 이 값은 샌드박스 버전에서 본 값이고 설치한 버전에 따라 다를 수 있습니다. 어쨌든 기본 한도는 매우 커서 반복마다 Claude를 부르는 그래프에서는 한도에 기대면 비용이 크게 나갑니다. 그래서 **직접 멈춤 조건을 넣는 것**이 원칙입니다.

| 코드                                           | 뜻                                                                                            |
| ---------------------------------------------- | --------------------------------------------------------------------------------------------- |
| `{**start, "goal": 100000}`                    | `start`의 칸을 모두 복사하고 `goal`만 새 값으로 바꾼다. 원래 `start`는 그대로                 |
| `invoke(start, config={"recursion_limit": 8})` | 실행할 때 돌 수 있는 횟수의 한도를 8로 정한다                                                 |
| `except GraphRecursionError`                   | 한도를 넘어 멈췄을 때 나는 오류를 잡는다 (`from langgraph.errors import GraphRecursionError`) |

**파일 만들기: `scripts/graph_loop.py`**

```python
# LangGraph 반복: 조건을 만족할 때까지 되돌아가기 + 멈춤 장치 (Claude 없이, 터미널 실습)

import operator
from typing import Annotated, Literal, TypedDict

from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    number: int
    goal: int
    steps: int
    log: Annotated[list, operator.add]


def double(state):
    new_number = state["number"] * 2
    print(f" [노드 double] {state['number']} -> {new_number}")
    return {
        "number": new_number,
        "steps": state["steps"] + 1,
        "log": [new_number],
    }


def route_safe(state) -> Literal["double", END]:
    # 목표에 닿았거나, 5번 돌았으면 멈춥니다. (안전장치)
    if state["number"] >= state["goal"]:
        return END
    if state["steps"] >= 5:
        return END
    return "double"


def route_forever(state) -> Literal["double", END]:
    # 일부러 만든 잘못된 안내원: 멈추는 길이 없습니다.
    return "double"


def build(router):
    builder = StateGraph(State)
    builder.add_node("double", double)
    builder.add_edge(START, "double")
    builder.add_conditional_edges("double", router)
    return builder.compile()


start = {"number": 3, "goal": 40, "steps": 0, "log": [3]}

print("[1] 목표(40)에 닿을 때까지 두 배로")
result = build(route_safe).invoke(start)
print("최종 상태:", result)

print("\n[2] 목표가 너무 커서 5번 만에 멈추는 경우 (안전장치)")
result = build(route_safe).invoke({**start, "goal": 100000})
print("최종 상태:", result)

print("\n[3] 멈추는 길이 없는 잘못된 그래프 (돌 수 있는 횟수를 8로 제한)")
try:
    build(route_forever).invoke(start, config={"recursion_limit": 8})
except GraphRecursionError as e:
    print("멈췄어요:", type(e).__name__)
    print("메시지:", str(e).splitlines()[0])

print("\n그림(Mermaid 글)")
print(build(route_safe).get_graph().draw_mermaid())
```

**실행**

```bash
python scripts/graph_loop.py
```

**실행 결과**

```text
[1] 목표(40)에 닿을 때까지 두 배로
 [노드 double] 3 -> 6
 [노드 double] 6 -> 12
 [노드 double] 12 -> 24
 [노드 double] 24 -> 48
최종 상태: {'number': 48, 'goal': 40, 'steps': 4, 'log': [3, 6, 12, 24, 48]}

[2] 목표가 너무 커서 5번 만에 멈추는 경우 (안전장치)
 [노드 double] 3 -> 6
 [노드 double] 6 -> 12
 [노드 double] 12 -> 24
 [노드 double] 24 -> 48
 [노드 double] 48 -> 96
최종 상태: {'number': 96, 'goal': 100000, 'steps': 5, 'log': [3, 6, 12, 24, 48, 96]}

[3] 멈추는 길이 없는 잘못된 그래프 (돌 수 있는 횟수를 8로 제한)
 [노드 double] 3 -> 6
 [노드 double] 6 -> 12
 [노드 double] 12 -> 24
 [노드 double] 24 -> 48
 [노드 double] 48 -> 96
 [노드 double] 96 -> 192
 [노드 double] 192 -> 384
 [노드 double] 384 -> 768
멈췄어요: GraphRecursionError
메시지: Recursion limit of 8 reached without hitting a stop condition. You can increase the limit by setting the `recursion_limit` config key.

그림(Mermaid 글)
---
config:
  flowchart:
    curve: linear
---
graph TD;
        __start__([<p>__start__</p>]):::first
        double(double)
        __end__([<p>__end__</p>]):::last
        __start__ --> double;
        double -.-> __end__;
        double -.-> double;
        classDef default fill:#f2f0ff,line-height:1.2
        classDef first fill-opacity:0
        classDef last fill:#bfb6fc
```

| 경우               | 멈춘 이유                                     | `steps`       |
| ------------------ | --------------------------------------------- | ------------- |
| [1] 목표 40        | 목표에 닿아서 (48 ≥ 40)                       | 4             |
| [2] 목표 100000    | 안전장치(5번)가 먼저 작동. 목표에는 닿지 못함 | 5             |
| [3] 멈춤 조건 없음 | 한도 8에 닿아 `GraphRecursionError`           | (오류로 끝남) |

- 멈춤 조건이 여러 개면 **먼저 맞는 쪽**에서 멈춥니다.
- `double` 노드는 메모판의 현재 `steps`를 읽어 `+ 1`을 계산해 돌려줍니다. `number`, `steps`는 덮어쓰고 `log`는 쌓기 규칙이라 한 줄씩 쌓입니다.
- 순서도의 `double -.-> double`이 자기 자신으로 되돌아가는 반복 화살표입니다.
- 처음 설계에서는 목표를 100으로 잡았는데, 3부터 두 배로 5번 하면 96이라 목표에 닿기 전에 안전장치가 먼저 멈춰서 [1]과 [2]가 똑같이 나왔습니다. 그래서 목표를 40으로 고쳤습니다.

---

### 실습 3. RAG 그래프의 "건너뜀"을 갈림길로 바꾸기

**40단계 (직선 + 건너뜀)**

```text
search → check_score → answer → add_sources
   각 노드가 "이미 result가 정해졌으면 건너뜀"을 스스로 확인
```

**41단계 (갈림길)**

```mermaid
graph TD
    S([START]) --> search
    search -.-> check_score
    check_score -.-> answer
    answer -.-> add_sources
    search -.-> E([END])
    check_score -.-> E
    answer -.-> E
    add_sources --> E
```

- 노드 안의 `if state["result"] is not None: ... return {}` 확인 코드가 모두 사라집니다. 노드는 자기 일만 합니다.
- "결과가 정해졌는가?"를 보고 길을 정하는 일은 라우팅 함수 세 개(`after_search`, `after_check_score`, `after_answer`)가 맡습니다.
- 결과가 정해진 질문은 뒤 노드에 **아예 들어가지 않으므로** 40단계의 `건너뜀` 줄이 출력에서 사라집니다.
- `add_sources`는 갈림길이 없어서 일반 화살표(`add_edge("add_sources", END)`)만 씁니다.

**파일 만들기: `scripts/graph_rag_branch.py`**

```python
# RAG 그래프의 "건너뜀"을 갈림길(조건부 화살표)로 바꾸기 (노드 4개, 갈림길 3곳)
# 실행: python -m scripts.graph_rag_branch

import getpass
import tomllib
from typing import Any, Literal, TypedDict

import anthropic
from google.genai import errors
from langchain_anthropic import ChatAnthropic
from langgraph.graph import END, START, StateGraph
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (
    MIN_TOP_SIMILARITY,
    MSG_ERROR,
    MSG_LOW_SCORE,
    MSG_NO_DATA,
    RAG_TOP_K,
    ask_with_documents,
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
    embed_texts,
    format_sources,
    make_doc_llm,
    make_rag_result,
    pick_source_rows,
    search_chunks,
)

QUESTIONS = [
    "교환은 어떤 경우에 되나요?",
    "제주도는 배송비가 얼마인가요?",
    "주차장은 있나요?",
    "오늘 서울 날씨는 어때요?",
]


class State(TypedDict):
    question: str      # 사용자 질문
    rows: list         # 검색된 조각들
    doc_answer: Any    # Claude가 만든 구조화 답변 (없으면 None)
    in_tokens: int     # 입력 토큰
    out_tokens: int    # 출력 토큰
    result: Any        # 최종 결과 딕셔너리 (아직 없으면 None)


def build_rag_graph_routed(gemini, supabase, doc_llm, top_k=RAG_TOP_K):
    # 노드는 자기 일만 하고, 결과가 정해졌는지는 갈림길(라우팅 함수)이 보고 길을 정합니다.

    def search(state):
        query_vector = embed_texts(gemini, [state["question"]], "RETRIEVAL_QUERY")[0]
        rows = search_chunks(supabase, query_vector, top_k)
        print(f" [노드 search] 찾은 조각: {len(rows)}개")
        if not rows:
            return {"rows": rows, "result": make_rag_result(MSG_NO_DATA, [], "no_data")}
        return {"rows": rows}

    def check_score(state):
        top = state["rows"][0]["similarity"]
        print(f" [노드 check_score] 1등 점수: {top:.3f}")
        if top < MIN_TOP_SIMILARITY:
            return {"result": make_rag_result(MSG_LOW_SCORE, [], "low_score")}
        return {}

    def answer(state):
        doc_answer, in_tokens, out_tokens, message = ask_with_documents(
            doc_llm, state["question"], state["rows"]
        )
        print(" [노드 answer] Claude 호출 완료")
        if doc_answer is None:
            return {"result": make_rag_result(MSG_ERROR, [], "error", in_tokens, out_tokens)}
        if not doc_answer.found:
            return {
                "result": make_rag_result(doc_answer.answer, [], "not_found", in_tokens, out_tokens)
            }
        return {"doc_answer": doc_answer, "in_tokens": in_tokens, "out_tokens": out_tokens}

    def add_sources(state):
        picked = pick_source_rows(state["doc_answer"], state["rows"])
        print(f" [노드 add_sources] 출처 {len(picked)}개 붙임")
        result = make_rag_result(
            state["doc_answer"].answer, picked, "ok", state["in_tokens"], state["out_tokens"]
        )
        return {"result": result}

    # 갈림길 안내원 세 명: 결과가 이미 정해졌으면 END, 아니면 다음 노드로
    def after_search(state) -> Literal["check_score", END]:
        if state["result"] is not None:
            return END
        return "check_score"

    def after_check_score(state) -> Literal["answer", END]:
        if state["result"] is not None:
            return END
        return "answer"

    def after_answer(state) -> Literal["add_sources", END]:
        if state["result"] is not None:
            return END
        return "add_sources"

    builder = StateGraph(State)
    builder.add_node("search", search)
    builder.add_node("check_score", check_score)
    builder.add_node("answer", answer)
    builder.add_node("add_sources", add_sources)
    builder.add_edge(START, "search")
    builder.add_conditional_edges("search", after_search)
    builder.add_conditional_edges("check_score", after_check_score)
    builder.add_conditional_edges("answer", after_answer)
    builder.add_edge("add_sources", END)
    return builder.compile()


def ask_graph(graph, question):
    start = {
        "question": question,
        "rows": [],
        "doc_answer": None,
        "in_tokens": 0,
        "out_tokens": 0,
        "result": None,
    }
    return graph.invoke(start)["result"]


def show(result):
    print(f"[상태] {result['status']}")
    print(f"[답변] {result['answer']}")
    sources_text = format_sources(result["sources"])
    if sources_text != "":
        print(sources_text)
    print(f"(토큰: 입력 {result['input_tokens']}, 출력 {result['output_tokens']})")


with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)
doc_llm = make_doc_llm(llm)
graph = build_rag_graph_routed(gemini, supabase, doc_llm)

try:
    print("[로그인 전]")
    result = ask_graph(graph, "환불은 며칠 안에 되나요?")
    print(" ->", result["status"], "-", result["answer"])

    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    for question in QUESTIONS:
        print(f"\n질문: {question}")
        show(ask_graph(graph, question))
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)

print("\n그림(Mermaid 글)")
print(graph.get_graph().draw_mermaid())
```

**실행**

```bash
python -m scripts.graph_rag_branch
```

**실행 결과** (이메일은 테스트 계정, 비밀번호는 입력해도 화면에 보이지 않는 것이 정상)

```text
[로그인 전]
 [노드 search] 찾은 조각: 0개
 -> no_data - 검색할 수 있는 문서가 없어요. 문서를 먼저 저장해 주세요.
이메일: (테스트 계정 이메일)
비밀번호:

질문: 교환은 어떤 경우에 되나요?
 [노드 search] 찾은 조각: 3개
 [노드 check_score] 1등 점수: 0.753
 [노드 answer] Claude 호출 완료
 [노드 add_sources] 출처 1개 붙임
[상태] ok
[답변] 상품이 불량이거나 잘못 배송된 경우에는 받은 날부터 30일 안에 교환할 수 있습니다. 이 경우 배송비는 초록상점이 부담합니다. 단순 변심으로 인한 교환은 왕복 배송비 6,000원을 고객이 부담합니다.
출처: docs/shop_guide.txt #3
(토큰: 입력 1474, 출력 186)

질문: 제주도는 배송비가 얼마인가요?
 [노드 search] 찾은 조각: 3개
 [노드 check_score] 1등 점수: 0.749
 [노드 answer] Claude 호출 완료
 [노드 add_sources] 출처 1개 붙임
[상태] ok
[답변] 제주도는 기본 배송비 3,000원에 추가 배송비 2,000원이 더 붙어서 총 5,000원입니다. 다만 30,000원 이상 구매하면 기본 배송비가 무료이므로, 이 경우 제주도 추가 배송비 2,000원은 자료에 따로 적혀 있지 않아 정확히 알 수 없어요. (자료에 따르면 제주와 도서 산간 지역은 배송비가 2,000원 더 붙습니다.)
출처: docs/shop_guide.txt #2
(토큰: 입력 1418, 출력 249)

질문: 주차장은 있나요?
 [노드 search] 찾은 조각: 3개
 [노드 check_score] 1등 점수: 0.619
 [노드 answer] Claude 호출 완료
[상태] not_found
[답변] 자료에 없어서 알 수 없어요.
(토큰: 입력 1398, 출력 91)

질문: 오늘 서울 날씨는 어때요?
 [노드 search] 찾은 조각: 3개
 [노드 check_score] 1등 점수: 0.569
[상태] low_score
[답변] 문서에서 관련 내용을 찾지 못했어요.
(토큰: 입력 0, 출력 0)

그림(Mermaid 글)
---
config:
  flowchart:
    curve: linear
---
graph TD;
        __start__([<p>__start__</p>]):::first
        search(search)
        check_score(check_score)
        answer(answer)
        add_sources(add_sources)
        __end__([<p>__end__</p>]):::last
        __start__ --> search;
        answer -.-> __end__;
        answer -.-> add_sources;
        check_score -.-> __end__;
        check_score -.-> answer;
        search -.-> __end__;
        search -.-> check_score;
        add_sources --> __end__;
        classDef default fill:#f2f0ff,line-height:1.2
        classDef first fill-opacity:0
        classDef last fill:#bfb6fc
```

| 질문        | 상태                  | 나온 노드 줄                                           |
| ----------- | --------------------- | ------------------------------------------------------ |
| (로그인 전) | `no_data`             | `search`만                                             |
| 교환        | `ok` + 출처           | 네 노드 모두                                           |
| 주차장      | `not_found`           | `search`, `check_score`, `answer` (`add_sources` 없음) |
| 날씨        | `low_score`, 토큰 0/0 | `search`, `check_score` (`answer`, `add_sources` 없음) |

- `건너뜀` 줄이 한 줄도 없습니다. 결과가 정해진 뒤의 노드에는 아예 들어가지 않았다는 뜻입니다.
- 순서도에는 점선 6줄과 실선 2줄이 나왔습니다. 줄의 순서는 실행할 때마다 달라질 수 있습니다.
- 점수(0.753 / 0.749 / 0.619 / 0.569)와 교환, 주차장, 날씨 결과는 40단계와 같습니다.

---

### 실습 4. `chatbot.py`에 추가하고 세 방식 비교

- 40단계의 직선 `build_rag_graph`는 **그대로 두고**, 갈림길 버전을 `build_rag_graph_routed`라는 새 이름으로 **추가**합니다. 세 방식을 한 시험에서 비교하기 위해서입니다.
- 40단계에서 만든 `RagState`와 `answer_with_graph`를 그대로 다시 씁니다. `chatbot.py`는 이미 `Literal`, `END`, `START`, `StateGraph`를 가져오고 있어서 import는 고치지 않았습니다.
- 파일의 마지막 줄 끝에 줄바꿈이 없었으므로, `Ctrl + End` → **Enter 두 번** → 붙여넣기 순서로 합니다.
- 노드 안의 `print`는 뺐습니다. 라이브러리 함수가 화면에 마음대로 글을 찍으면 안 되기 때문입니다.

**1) `chatbot.py` 맨 끝에 붙이기**

```python


def build_rag_graph_routed(gemini, supabase, doc_llm, top_k=RAG_TOP_K):
    # build_rag_graph와 같은 흐름이지만, "건너뜀" 대신 갈림길(조건부 화살표)로 만든 그래프입니다.
    # 노드는 자기 일만 하고, 결과(result)가 정해졌으면 갈림길이 곧바로 END로 보냅니다.

    def search(state):
        query_vector = embed_texts(gemini, [state["question"]], "RETRIEVAL_QUERY")[0]
        rows = search_chunks(supabase, query_vector, top_k)
        if not rows:
            return {"rows": rows, "result": make_rag_result(MSG_NO_DATA, [], "no_data")}
        return {"rows": rows}

    def check_score(state):
        if state["rows"][0]["similarity"] < MIN_TOP_SIMILARITY:
            return {"result": make_rag_result(MSG_LOW_SCORE, [], "low_score")}
        return {}

    def answer(state):
        doc_answer, in_tokens, out_tokens, message = ask_with_documents(
            doc_llm, state["question"], state["rows"]
        )
        if doc_answer is None:
            return {"result": make_rag_result(MSG_ERROR, [], "error", in_tokens, out_tokens)}
        if not doc_answer.found:
            return {
                "result": make_rag_result(doc_answer.answer, [], "not_found", in_tokens, out_tokens)
            }
        return {"doc_answer": doc_answer, "in_tokens": in_tokens, "out_tokens": out_tokens}

    def add_sources(state):
        picked = pick_source_rows(state["doc_answer"], state["rows"])
        result = make_rag_result(
            state["doc_answer"].answer, picked, "ok", state["in_tokens"], state["out_tokens"]
        )
        return {"result": result}

    def after_search(state) -> Literal["check_score", END]:
        if state["result"] is not None:
            return END
        return "check_score"

    def after_check_score(state) -> Literal["answer", END]:
        if state["result"] is not None:
            return END
        return "answer"

    def after_answer(state) -> Literal["add_sources", END]:
        if state["result"] is not None:
            return END
        return "add_sources"

    builder = StateGraph(RagState)
    builder.add_node("search", search)
    builder.add_node("check_score", check_score)
    builder.add_node("answer", answer)
    builder.add_node("add_sources", add_sources)
    builder.add_edge(START, "search")
    builder.add_conditional_edges("search", after_search)
    builder.add_conditional_edges("check_score", after_check_score)
    builder.add_conditional_edges("answer", after_answer)
    builder.add_edge("add_sources", END)
    return builder.compile()
```

**2) 이름 충돌과 파일 끝 확인 (붙이기 전)**

```bash
grep -nE "build_rag_graph_routed|^from typing|^from langgraph" chatbot.py
tail -c 120 chatbot.py | cat -A | tail -2
```

```text
15:from typing import Any, Literal, TypedDict
16:from langgraph.graph import END, START, StateGraph
    }^M$
    return graph.invoke(start)["result"]((.venv) )
```

`build_rag_graph_routed`가 아직 없었고, 마지막 줄 뒤에 줄바꿈 표시(`^M$`)가 없었습니다.

**3) 세 방식 비교: `scripts/graph_rag_branch_test.py`**

엄격 비교는 날씨와 교환 질문만 합니다. 주차장과 제주도는 Claude의 답이 바뀔 수 있어 결과만 보여 줍니다. 40단계 시험의 `출처 출처:` 중복 표시는 이 파일에서 고쳤습니다.

```python
# 기존 함수, 직선 그래프, 갈림길 그래프를 같은 질문으로 비교하기 (터미널 실습)
# 실행: python -m scripts.graph_rag_branch_test

import getpass
import tomllib

import anthropic
from google.genai import errors
from langchain_anthropic import ChatAnthropic
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (
    answer_with_graph,
    answer_with_sources,
    auth_sign_in,
    auth_sign_out,
    build_rag_graph,
    build_rag_graph_routed,
    create_gemini_client,
    format_sources,
    make_doc_llm,
)

# (질문, 엄격 비교 여부). 엄격 비교는 세 방식의 상태가 모두 같아야 통과입니다.
# 엄격하지 않은 질문은 Claude의 답이 바뀔 수 있어서 결과만 보여 줍니다.
CASES = [
    ("오늘 서울 날씨는 어때요?", True),
    ("교환은 어떤 경우에 되나요?", True),
    ("주차장은 있나요?", False),
    ("제주도는 배송비가 얼마인가요?", False),
]

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)
doc_llm = make_doc_llm(llm)
straight = build_rag_graph(gemini, supabase, doc_llm)
routed = build_rag_graph_routed(gemini, supabase, doc_llm)


def line(name, result):
    sources_text = format_sources(result["sources"]) or "출처 없음"
    print(f" {name}: {result['status']} / {sources_text} / 토큰 {result['input_tokens']}, {result['output_tokens']}")


try:
    print("[1] 로그인 전: 셋 다 no_data여야 합니다")
    question = "환불은 며칠 안에 되나요?"
    statuses = [
        answer_with_sources(gemini, supabase, doc_llm, question)["status"],
        answer_with_graph(straight, question)["status"],
        answer_with_graph(routed, question)["status"],
    ]
    print(" 기존 / 직선 / 갈림길:", statuses)
    passed = 1 if statuses == ["no_data", "no_data", "no_data"] else 0
    total = 1

    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    print("\n[2] 로그인 후: 질문마다 세 방식을 비교")
    for question, strict in CASES:
        old = answer_with_sources(gemini, supabase, doc_llm, question)
        mid = answer_with_graph(straight, question)
        new = answer_with_graph(routed, question)
        print(f"\n질문: {question}")
        line("기존  ", old)
        line("직선  ", mid)
        line("갈림길", new)
        if strict:
            total += 1
            if old["status"] == mid["status"] == new["status"]:
                passed += 1
                print(" 판정: 통과 (상태 모두 같음)")
            else:
                print(" 판정: 실패 (상태가 서로 다름)")
        else:
            print(" 판정: 참고용 (Claude 답이 바뀔 수 있어 합격 여부를 매기지 않아요)")

    print(f"\n엄격 비교 통과: {passed}/{total}")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)
```

**4) 확인 명령과 결과**

```bash
python -c "from chatbot import build_rag_graph_routed; print('가져오기 성공')"
python -m scripts.source_fake_test
python -m scripts.tool_safety_test
python -m scripts.graph_rag_branch_test
```

```text
가져오기 성공
정상: 1번만 사용: [출처: docs/shop_guide.txt #3]
순서 유지: 3번, 1번: [출처: docs/membership.txt #2, docs/shop_guide.txt #3]
중복 제거: 2번 두 번: [출처: docs/shop_guide.txt #1]
범위 밖 번호 버림: 0, 4, 2: [출처: docs/shop_guide.txt #1]
found가 False면 없음: []
번호가 비어 있으면 없음: []
[1] 도구 한 장씩 실행해 보기
 multiply({'a': 17, 'b': 23}) -> 391 / 성공: True
 delete_all({}) -> 알 수 없는 도구예요: delete_all / 성공: False
 multiply({'a': '열', 'b': 23}) -> 도구를 실행하지 못했어요 (ValidationError) / 성공: False

[2] 없는 도구를 부탁하는 가짜 Claude
답: 마지막 결과: 알 수 없는 도구예요: delete_all (error)
기록: [{'round': 1, 'name': 'delete_all', 'args': {}, 'result': '알 수 없는 도구예요: delete_all', 'ok': False}]

[3] 쪽지를 7장 쓰는 가짜 Claude (한 번에 5개까지만)
실행 성공 개수: 5
건너뜀: ['한 번에 5개까지만 실행해서 이 요청은 건너뛰었어요.', '한 번에 5개까지만 실행해서 이 요청은 건너뛰었어요.']
[1] 로그인 전: 셋 다 no_data여야 합니다
 기존 / 직선 / 갈림길: ['no_data', 'no_data', 'no_data']
이메일: (테스트 계정 이메일)
비밀번호:

[2] 로그인 후: 질문마다 세 방식을 비교

질문: 오늘 서울 날씨는 어때요?
 기존  : low_score / 출처 없음 / 토큰 0, 0
 직선  : low_score / 출처 없음 / 토큰 0, 0
 갈림길: low_score / 출처 없음 / 토큰 0, 0
 판정: 통과 (상태 모두 같음)

질문: 교환은 어떤 경우에 되나요?
 기존  : ok / 출처: docs/shop_guide.txt #3 / 토큰 1474, 186
 직선  : ok / 출처: docs/shop_guide.txt #3 / 토큰 1474, 185
 갈림길: ok / 출처: docs/shop_guide.txt #3 / 토큰 1474, 186
 판정: 통과 (상태 모두 같음)

질문: 주차장은 있나요?
 기존  : not_found / 출처 없음 / 토큰 1398, 91
 직선  : not_found / 출처 없음 / 토큰 1398, 91
 갈림길: not_found / 출처 없음 / 토큰 1398, 91
 판정: 참고용 (Claude 답이 바뀔 수 있어 합격 여부를 매기지 않아요)

질문: 제주도는 배송비가 얼마인가요?
 기존  : ok / 출처: docs/shop_guide.txt #2 / 토큰 1418, 174
 직선  : ok / 출처: docs/shop_guide.txt #2 / 토큰 1418, 198
 갈림길: ok / 출처: docs/shop_guide.txt #2 / 토큰 1418, 198
 판정: 참고용 (Claude 답이 바뀔 수 있어 합격 여부를 매기지 않아요)

엄격 비교 통과: 3/3
```

- 갈림길 버전이 기존 함수, 직선 그래프와 같은 상태를 냅니다. 날씨 질문에서는 갈림길 버전이 `answer` 노드에 들어가지 않아 토큰 0/0까지 같습니다.
- 모든 질문에서 **입력 토큰이 세 방식 모두 같습니다.** 세 방식이 Claude에게 같은 내용을 보냈다는 뜻입니다. 출력 토큰은 한두 개씩 다른데(186 / 185 / 186), 같은 입력에도 Claude가 문장을 호출마다 조금 다르게 쓰기 때문입니다.
- 같은 시험을 처음 실행했을 때는 제주도 질문에서 직선 그래프만 출처에 `membership.txt #2`를 하나 더 붙였습니다. 세 방식의 코드는 같은 함수로 번호를 출처로 바꾸므로, 그래프 방식의 차이가 아니라 **호출마다 Claude가 고르는 근거(`used`)가 달랐던 것**입니다. 두 번째 실행에서는 세 방식 모두 `shop_guide.txt #2`로 같았습니다.

---

### 40단계 보충: 제주도 질문의 동작 변화

40단계 README는 이 질문이 `ok`와 `not_found` 사이에서 "Claude가 매번 다르게 답할 수 있다"고 적었습니다. 41단계에서 `doc_jeju_repeat`를 다시 돌려 보니 더 정확한 설명은 **38단계 이후 일관되게 `ok`로 바뀌었다**는 것입니다.

| 시점                                        | 결과                         |
| ------------------------------------------- | ---------------------------- |
| 38단계 반복 시험                            | `not_found` 3/3              |
| 40단계 `graph_rag`                          | `ok`                         |
| 40단계 `graph_rag_test` (기존 함수, 그래프) | 둘 다 `ok`                   |
| 41단계 `graph_rag_branch`                   | `ok`                         |
| 41단계 `doc_jeju_repeat`                    | `ok` 3/3                     |
| 41단계 `graph_rag_branch_test` 두 번 실행   | 매번 세 방식 모두 `ok` (6번) |

38단계 이후 **13번 모두 `ok`**였습니다. 바뀐 원인(모델 쪽 변화인지 다른 요인인지)은 이 기록으로는 알 수 없습니다. 이 단계 동안 `DOC_INSTRUCTION`(프롬프트)은 고치지 않았습니다.

`doc_jeju_repeat`의 3번 답변은 모두 같은 구조였습니다.

1. "기본 배송비 3,000원에 2,000원이 더 붙어 5,000원"이라고 두 숫자를 더해서 말한다
2. "30,000원 이상이면 기본 배송비가 무료"라는 규정을 말한다
3. 무료일 때 제주 추가 배송비가 어떻게 되는지는 **자료에 없어서 알 수 없다**고 모르는 부분을 밝힌다

3번은 38단계에서 프롬프트 규칙 3에 넣은 예시의 취지와 맞습니다. 반면 1번의 5,000원은 자료에 한 줄로 적힌 값이 아니라 **더해서 만든 값**이라 규칙 3의 "계산이나 추측으로 자료에 없는 규정을 만들지 않습니다"에 걸릴 수 있습니다. 이것이 틀린 답인지는 **어떤 답을 정답으로 칠지**에 달려 있어서, 상태(`ok`/`not_found`)만으로는 좋고 나쁨을 가릴 수 없습니다. 45단계(평가)에서 "이 질문의 정답은 이런 내용이어야 한다"는 **기준 답**을 정해 평가합니다. 지금은 프롬프트를 바꾸지 않고 기록만 해 둡니다.

---

### 자주 발생하는 오류

| 증상                                                                                    | 원인                                                                                                                | 해결                                                                                                    |
| --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| 오류 없이 `wrote to unknown channel ... ignoring it` 경고만 나오고 그래프가 조용히 끝남 | 라우팅 함수가 `add_node`에 등록하지 않은 **오타 이름표**를 돌려줌                                                   | 라우팅 함수가 돌려주는 이름표를 `add_node`의 이름과 똑같이 맞춘다                                       |
| 순서도에 갈림길 도착지로 가는 화살표가 안 그려짐                                        | 라우팅 함수에 `-> Literal[...]` 표시가 없음                                                                         | `-> Literal["say_big", "say_small", END]`처럼 돌려줄 수 있는 값을 적는다                                |
| `GraphRecursionError: Recursion limit of N reached without hitting a stop condition`    | 반복에 멈추는 길이 없거나 멈춤 조건이 끝내 맞지 않음                                                                | 라우팅 함수에 `END`를 돌려주는 조건(목표 도달, 최대 횟수)을 넣는다                                      |
| 반복이 한참 돌고 나서야 멈춤                                                            | 기본 `recursion_limit`이 매우 큼(샌드박스에서 10007)                                                                | 한도에 기대지 말고 직접 멈춤 조건을 넣는다. 실험할 때는 `config={"recursion_limit": 8}`처럼 작게 정한다 |
| `InvalidUpdateError: Expected dict, got say`                                            | 라우팅 함수를 `add_node`로 **노드로 등록함**. 노드는 딕셔너리를 돌려줘야 하는데 라우팅 함수는 이름표(글자)를 돌려줌 | 라우팅 함수는 `add_conditional_edges("노드이름", 라우팅함수)`로 연결한다                                |
| 붙여 넣은 코드가 `chatbot.py`의 마지막 줄과 한 줄로 붙음                                | 마지막 줄 끝에 줄바꿈이 없었음                                                                                      | `Ctrl + End` 후 Enter를 두 번 누르고 붙여 넣는다                                                        |

(위의 다섯 가지 현상은 샌드박스에서 일부러 일으켜 확인했습니다. 줄바꿈 함정은 이 단계에서 실제로 확인한 점검 사항입니다.)

---

### 확인 문제

**1.** 일반 화살표(`add_edge`)와 조건부 화살표(`add_conditional_edges`)는 어떻게 다른가요?

<details>
<summary>정답 보기</summary>

일반 화살표는 **항상 같은 노드**로 갑니다. 조건부 화살표는 노드가 끝난 뒤 **라우팅 함수가 상태를 보고 고른 노드**로 갑니다. 문서는 한 노드에는 둘 중 하나만 쓰라고 안내합니다.

</details>

**2.** 라우팅 함수는 무엇을 받고 무엇을 돌려주나요? 일반 노드와는 어떻게 다른가요?

<details>
<summary>정답 보기</summary>

현재 상태(메모판)를 받고, 다음에 갈 **노드의 이름표**(또는 `END`)를 돌려줍니다. 일반 노드와 달리 `add_node`로 등록하지 않고, 메모판을 **읽기만** 하고 바꾸지 않습니다. 메모판을 바꾸는 일은 노드가 합니다.

</details>

**3.** 라우팅 함수에 `-> Literal["say_big", "say_small", END]`를 붙이는 이유는 무엇인가요?

<details>
<summary>정답 보기</summary>

함수가 돌려줄 수 있는 값의 목록을 알려서 LangGraph가 **갈 수 있는 길을 미리 알게** 하기 위해서입니다. 이 표시가 없으면 실행은 되지만 순서도에 갈림길 도착지로 가는 화살표가 그려지지 않았습니다.

</details>

**4.** 라우팅 함수가 `add_node`에 없는 이름표(오타)를 돌려주면 어떻게 되나요?

<details>
<summary>정답 보기</summary>

오류가 나지 않고 `wrote to unknown channel ... ignoring it`이라는 경고만 나오며 그래프가 조용히 끝났습니다(샌드박스 확인). 그래서 이름표를 정확히 맞춰야 합니다.

</details>

**5.** 반복 그래프가 끝나지 않는 일을 막으려면 어떻게 해야 하나요?

<details>
<summary>정답 보기</summary>

라우팅 함수에 `END`를 돌려주는 **멈춤 조건을 직접 넣습니다**(목표에 닿았을 때, 최대 횟수에 닿았을 때). `recursion_limit`은 최후의 안전망이지만 기본 한도가 매우 커서(샌드박스에서 10007) 반복마다 Claude를 부르면 비용이 크게 나가므로 기대면 안 됩니다. 실험할 때는 `config={"recursion_limit": 8}`처럼 작게 정할 수 있습니다.

</details>

**6.** 40단계의 "건너뜀" 방식보다 갈림길 방식이 나은 점은 무엇인가요?

<details>
<summary>정답 보기</summary>

노드 안의 `if state["result"] is not None: return {}` 확인 코드가 사라지고 **노드는 자기 일만** 합니다. 결과가 정해진 뒤의 노드에는 **아예 들어가지 않으므로** 불필요한 실행이 없고, 길이 순서도에 점선으로 그려져서 흐름이 눈에 보입니다.

</details>

---

### 핵심 정리

- 조건부 화살표는 `add_conditional_edges(노드, 라우팅함수)`로 만들고, 라우팅 함수는 상태를 **읽어서** 다음 노드의 이름표나 `END`를 돌려준다.
- 라우팅 함수에는 `-> Literal[...]`을 붙여 두면 순서도에 갈림길이 그려진다. 이름표 오타는 오류 없이 조용히 끝나므로 정확히 맞춘다.
- 갈림길의 한 길을 앞쪽 노드로 되돌리면 **반복**이 된다. 멈춤 조건은 **직접** 넣는 것이 원칙이고, `recursion_limit`은 최후의 안전망이다.
- 40단계의 "건너뜀" 코드를 갈림길로 바꾸면 노드가 단순해지고 불필요한 노드 실행이 없다. 결과는 기존 함수, 직선 그래프와 같다.
- 38단계 이후 제주도 질문은 일관되게 `ok`로 바뀌었다. 상태만으로는 답의 좋고 나쁨을 가릴 수 없어 45단계에서 기준 답으로 평가한다.

### 참고 자료

- [LangGraph Graph API 개요 (조건부 엣지, 라우팅 함수, recursion limit)](https://docs.langchain.com/oss/python/langgraph/graph-api)
