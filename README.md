## 42. AI Agent: 도구를 스스로 고르는 반복

> 브랜치: `42` · 이 단계에서 만든 파일: `scripts/agent_graph.py`, `scripts/agent_create.py`, `scripts/agent_docs.py`, `scripts/agent_safety.py`, `scripts/agent_lib_test.py`, `chatbot.py`(import 4줄 수정·추가, 함수 3개와 상수 추가), `requirements.txt`(`langchain` 추가)

### 이 단계의 목표

- **Workflow**(길을 우리 코드가 정함)와 **Agent**(길을 LLM이 매번 고름)의 차이를 안다.
- 33~34단계에서 손으로 짠 "도구 반복"(`ask_with_tools`)을 LangGraph 그래프로 다시 짓고, 같은 동작인지 확인한다.
- `create_agent`가 같은 일을 한 줄로 해 주는 것을 확인하고, **기본으로 빠져 있는 안전장치**가 무엇인지 안다.
- 문서 검색을 도구 하나로 만들어, Agent가 **검색할지 말지를 스스로 판단**하는 모습을 본다.
- 안전장치(호출 한도, 도구 오류 처리)를 `chatbot.py`에 넣고 기존 방식과 비교한다.

### 핵심 개념

| 낱말                 | 한마디로                                                                            | 이 단계의 예                                              |
| -------------------- | ----------------------------------------------------------------------------------- | --------------------------------------------------------- |
| Workflow             | 노드의 순서를 **우리 코드가 미리 정해 둔** 흐름                                     | 40~41단계 RAG 그래프 (항상 검색부터)                      |
| Agent                | LLM이 도구를 부르고, 결과를 보고, **다음에 무엇을 할지 다시 고르는** 반복           | 이 단계의 모든 실습                                       |
| 도구 반복            | "Claude가 도구 요청 → 우리가 실행 → 결과를 돌려줌"을 도구 요청이 없을 때까지 되풀이 | `call_llm` ↔ `run_tools`                                  |
| `create_agent`       | 도구 반복 그래프를 **한 줄로** 만들어 주는 `langchain`의 함수                       | `create_agent(model=llm, tools=tools, system_prompt=...)` |
| `system_prompt`      | Agent에게 주는 역할 안내문. 호출할 때마다 함께 전송된다                             | `"당신은 친절한 한국어 도우미입니다..."`                  |
| 도구 설명글          | 도구 함수 안의 `"""..."""`. Claude는 이 글을 읽고 도구를 쓸지 고른다                | `search_documents`의 설명글                               |
| 미들웨어(middleware) | Agent의 모델 호출이나 도구 실행에 **끼어드는 장치**                                 | `ModelCallLimitMiddleware`, `@wrap_tool_call`             |
| `recursion_limit`    | 그래프가 돌 수 있는 **단계 수**의 한도 (바퀴 수가 아님)                             | `config={"recursion_limit": 50}`                          |

문서는 에이전트를 [도구를 반복해서 부르며 일이 끝날 때까지 가는 모델](https://docs.langchain.com/oss/python/langchain/agents)로 설명하고, Workflow와 Agent의 차이는 [LangGraph 문서](https://docs.langchain.com/oss/python/langgraph/workflows-agents)가 다룹니다.

#### 질문과 답변

**Q. 흔히 유튜브 등에서 보면 Agent를 쉽게 구현한다고 하던데, 그런 것들은 LangChain, LangGraph를 활용하여 만든다는 것은 아니지?**

꼭 그렇지는 않습니다. Agent를 만드는 방법은 여러 갈래이고, 공통점은 **"LLM이 도구를 고르고, 결과를 보고, 다시 고르는 반복"**이라는 것입니다. 웹 검색으로 본 큰 흐름은 아래와 같습니다(각 도구를 직접 설치해 확인하지는 않았습니다).

| 갈래                       | 예                                                  |
| -------------------------- | --------------------------------------------------- |
| 모델 회사가 만든 SDK       | OpenAI Agents SDK, Claude Agent SDK, Google ADK     |
| 독립 프레임워크            | LangGraph, CrewAI, Smolagents, Pydantic AI, AutoGen |
| 코드를 거의 쓰지 않는 도구 | n8n, Make, Dify                                     |
| 반복문을 직접 쓰기         | 이 과정의 33~34단계 `ask_with_tools`                |

이 과정에서는 **직접 쓴 반복문**(33~34단계) → **LangGraph로 지은 그래프**(이 단계 2번 실습) → **`create_agent` 한 줄**(3번 실습)을 모두 해 보았습니다. 그래서 영상에서 "쉽다"고 보여 주는 한 줄이 어느 갈래의 어떤 부분을 대신해 주는지 알 수 있습니다. 대신 한 줄에는 **한도, 오류 처리, 비용 관리가 기본으로 들어 있지 않아서**(5번 실습) 실제 서비스에서는 직접 챙겨야 합니다.

**Q. 서브에이전트도 쉽다고 하고 그러던데**

Sub-Agent는 **한 Agent가 다른 Agent를 도구처럼 부르는 구조**입니다. 만드는 코드는 "도구 하나를 더 붙이는" 정도로 보여서 쉬워 보이지만, 도구 안에서 LLM을 한 번 더 부르는 만큼 **호출 횟수와 비용이 늘고 어디서 무슨 일이 일어났는지 따라가기가 어려워집니다.** 이 단계에서 작은 예를 이미 보았습니다. 문서 검색 도구는 안쪽에서 Claude를 한 번 더 부르는데, 그 토큰은 Agent의 토큰에 잡히지 않습니다(4번 실습의 "문서 검색 안쪽 Claude" 줄). 첫 질문의 입력 토큰은 Agent 2255 + 안쪽 1476 = 3731로, 도구 하나를 쓴 계산 질문(2132)보다 비쌌습니다. Sub-Agent는 43단계에서 직접 만들고, 추적은 44단계(LangSmith), 평가는 45단계에서 다룹니다.

---

### 실습 1. `langchain` 확인과 설치

`create_agent`는 `langchain` 패키지 안에 있습니다. `requirements.txt`에는 `langchain-anthropic`, `langgraph` 등이 있었지만 `langchain` 자체는 없었기 때문에, **설치하기 전에 먼저 PC에 있는지 확인**했습니다.

```bash
pip show langchain
pip list 2>/dev/null | grep -iE "^(langchain|langchain-core|langchain-anthropic|langgraph|anthropic) "
python -c "from langchain.agents import create_agent; print('가져오기 성공')"
```

실제 출력입니다(마지막 줄은 출력이 잘려서 앞 글자만 확인했습니다).

```text
WARNING: Package(s) not found: langchain
anthropic                 2.15.0
langchain-anthropic       1.7.13
langchain-core            1.8.5
langgraph                 1.2.25
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFo
```

`langchain`이 없었습니다. 새 패키지를 넣기 전에 샌드박스에서 **설치 없이 계산만** 해 보았습니다.

| 항목                                                              | 샌드박스 계산 결과(예상)                              |
| ----------------------------------------------------------------- | ----------------------------------------------------- |
| 새로 들어오는 핵심 패키지                                         | `langchain 1.5.2`                                     |
| `langchain-core`, `langgraph`, `langchain-anthropic`, `anthropic` | 같은 버전으로 고정해도 **그대로**                     |
| 함께 들어오는 것                                                  | `langgraph-prebuilt`, `langsmith` 등 작은 의존 패키지 |

설치합니다.

```bash
pip install langchain
```

설치 출력은 기록하지 않았습니다. 설치 후 확인입니다.

```bash
pip list 2>/dev/null | grep -iE "^(langchain|langchain-core|langchain-anthropic|langgraph|anthropic|pydantic|httpx) "
python -c "from langchain.agents import create_agent; print('가져오기 성공')"
```

```text
anthropic                 2.15.0
httpx                     0.28.1
langchain                 1.5.2
langchain-anthropic       1.7.13
langchain-core            1.8.5
langgraph                 1.2.25
pydantic                  2.14.4
가져오기 성공
```

핵심 네 패키지(`anthropic`, `langchain-anthropic`, `langchain-core`, `langgraph`)는 설치 전과 **같은 버전**입니다. `pydantic`, `httpx`는 설치 전 값을 기록하지 않아서 바뀌었는지는 알 수 없습니다. 그래서 설치 뒤에 기존 시험(`source_fake_test`, `tool_safety_test`, `agent_graph`)을 다시 돌려 기능이 그대로인지 확인했고, 모두 정상이었습니다.

`requirements.txt`의 마지막 줄 끝에는 줄바꿈이 없었습니다. 그래서 줄바꿈을 먼저 넣고 이어서 쓰는 방법을 썼습니다.

```bash
printf '\nlangchain\n' >> requirements.txt
cat requirements.txt
```

```text
streamlit
anthropic
langchain-anthropic
supabase
langchain-text-splitters
google-genai
langgraph
langchain
```

---

### 실습 2. 도구 반복을 LangGraph 그래프로 짓기

33~34단계의 `ask_with_tools`(반복문)가 하던 일을 그래프로 다시 짓습니다. 노드 두 개와 갈림길 두 개입니다.

```text
START → call_llm ─┬→ run_tools ─┬→ call_llm (되돌아감)
                  └→ END        └→ END (바퀴 한도)
```

| 이름                 | 하는 일                                                                                                                                                 |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `AgentState`         | 메모판. 대화 `messages`, 도구 기록 `steps`, 토큰 `in_tokens`/`out_tokens`는 **쌓거나 더하고**(`operator.add`), `rounds`, `total_calls`, `seen`은 덮어씀 |
| `call_llm` 노드      | 도구를 가진 Claude를 부르고 답을 `messages`에 쌓음                                                                                                      |
| `run_tools` 노드     | Claude가 부탁한 도구를 실행하고, 한도(한 번에 5개, 전체 10개)와 같은 요청 건너뛰기를 적용                                                               |
| `after_llm` 갈림길   | 도구 요청이 없으면 `END`, 있으면 `run_tools`                                                                                                            |
| `after_tools` 갈림길 | 바퀴 한도(5)에 닿으면 `END`, 아니면 `call_llm`으로 되돌아감                                                                                             |
| `ForeverLLM`         | 도구를 끝없이 부탁하는 **가짜 Claude**. 5바퀴에서 멈추는지 확인하는 용도                                                                                |

**파일 만들기: `scripts/agent_graph.py`**

```python
# 도구 호출 반복(Agent)을 LangGraph로 짓기 (터미널 실습)
# 실행: python -m scripts.agent_graph

import operator
import tomllib
from typing import Annotated, Literal, TypedDict

import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.graph import END, START, StateGraph

from chatbot import get_message_text, make_tool_llm, run_tool_call


class AgentState(TypedDict):
    messages: Annotated[list, operator.add]   # 대화 메시지 (쌓기)
    steps: Annotated[list, operator.add]      # 도구 실행 기록 (쌓기)
    in_tokens: Annotated[int, operator.add]   # 입력 토큰 (더하기)
    out_tokens: Annotated[int, operator.add]  # 출력 토큰 (더하기)
    rounds: int                               # LLM을 부른 횟수 (덮어쓰기)
    total_calls: int                          # 실행한 도구 개수 (덮어쓰기)
    seen: dict                                # 이미 실행한 도구 요청과 결과 (덮어쓰기)


def build_agent_graph(tool_llm, max_rounds=5, max_calls=5, max_total_calls=10):
    # 노드를 이 함수 안에 만들어서 바깥 인자(tool_llm, 제한 숫자들)를 그대로 씁니다.

    def call_llm(state):
        reply = tool_llm.invoke(state["messages"])
        print(f" [노드 call_llm] {state['rounds'] + 1}번째 호출, 도구 요청 {len(reply.tool_calls)}개")
        return {
            "messages": [reply],
            "in_tokens": reply.usage_metadata["input_tokens"],
            "out_tokens": reply.usage_metadata["output_tokens"],
            "rounds": state["rounds"] + 1,
        }

    def run_tools(state):
        reply = state["messages"][-1]
        total_calls = state["total_calls"]
        seen = dict(state["seen"])
        new_messages = []
        new_steps = []

        for number, call in enumerate(reply.tool_calls):
            key = call["name"] + str(call["args"])

            if number >= max_calls:
                result, ok = f"한 번에 {max_calls}개까지만 실행해서 이 요청은 건너뛰었어요.", False
            elif total_calls >= max_total_calls:
                result, ok = f"도구는 질문 하나에 {max_total_calls}번까지만 실행해서 건너뛰었어요.", False
            elif key in seen:
                result, ok = f"같은 요청을 이미 실행했어요. 앞의 결과는 {seen[key]}입니다.", False
            else:
                result, ok = run_tool_call(call)
                total_calls = total_calls + 1
                if ok:
                    seen[key] = result

            new_steps.append(
                {"round": state["rounds"], "name": call["name"], "args": call["args"], "result": result, "ok": ok}
            )
            status = "success" if ok else "error"
            new_messages.append(ToolMessage(content=result, tool_call_id=call["id"], status=status))

        print(f" [노드 run_tools] 도구 요청 {len(reply.tool_calls)}개 처리")
        return {
            "messages": new_messages,
            "steps": new_steps,
            "total_calls": total_calls,
            "seen": seen,
        }

    def after_llm(state) -> Literal["run_tools", END]:
        # 갈림길 1: 도구 요청이 없으면 답이 나온 것이니 끝냅니다.
        if len(state["messages"][-1].tool_calls) == 0:
            return END
        return "run_tools"

    def after_tools(state) -> Literal["call_llm", END]:
        # 갈림길 2 (멈춤 장치): 정해진 바퀴 수를 돌았으면 끝냅니다.
        if state["rounds"] >= max_rounds:
            return END
        return "call_llm"

    builder = StateGraph(AgentState)
    builder.add_node("call_llm", call_llm)
    builder.add_node("run_tools", run_tools)
    builder.add_edge(START, "call_llm")
    builder.add_conditional_edges("call_llm", after_llm)
    builder.add_conditional_edges("run_tools", after_tools)
    return builder.compile()


def ask_agent(graph, question):
    # 돌려주는 값: (최종 답, 도구 실행 기록 목록, 입력 토큰, 출력 토큰)  (ask_with_tools와 같은 모양)
    start = {
        "messages": [HumanMessage(question)],
        "steps": [],
        "in_tokens": 0,
        "out_tokens": 0,
        "rounds": 0,
        "total_calls": 0,
        "seen": {},
    }
    # recursion_limit은 최후의 안전망입니다. 진짜 멈춤은 위의 갈림길이 맡습니다.
    final = graph.invoke(start, config={"recursion_limit": 25})
    last = final["messages"][-1]

    if isinstance(last, AIMessage) and len(last.tool_calls) == 0:
        answer = get_message_text(last)
        if answer == "":
            answer = "답을 만들지 못했어요."
    else:
        answer = f"{final['rounds']}바퀴를 돌아도 끝나지 않아서 멈췄어요."

    return answer, final["steps"], final["in_tokens"], final["out_tokens"]


class ForeverLLM:
    # 일부러 도구를 계속 부탁하는 가짜 Claude (끝나지 않는 Agent 시험용)
    def __init__(self):
        self.count = 0

    def invoke(self, messages):
        self.count = self.count + 1
        call = {
            "name": "multiply",
            "args": {"a": self.count, "b": 2},
            "id": f"call_{self.count}",
            "type": "tool_call",
        }
        return AIMessage(
            content="",
            tool_calls=[call],
            usage_metadata={"input_tokens": 10, "output_tokens": 5, "total_tokens": 15},
        )


QUESTIONS = [
    "17 곱하기 23은 얼마야?",
    "'안녕 파이썬'은 몇 글자야?",
    "지금 몇 시야? 그리고 12 곱하기 12도 알려줘.",
    "오늘 기분이 어때?",
]

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
graph = build_agent_graph(make_tool_llm(llm))

print("[1] 진짜 Claude에게 질문하기")
for question in QUESTIONS:
    print(f"\n질문: {question}")
    try:
        answer, steps, in_tokens, out_tokens = ask_agent(graph, question)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    for step in steps:
        print(f" 도구 실행: {step['name']}({step['args']}) -> {step['result']}")
    print("답:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")

print("\n[2] 끝나지 않는 가짜 Claude (5바퀴에서 멈추는지)")
forever_graph = build_agent_graph(ForeverLLM())
answer, steps, in_tokens, out_tokens = ask_agent(forever_graph, "아무거나")
print("답:", answer)
print("도구 실행 횟수:", len(steps))

print("\n그림(Mermaid 글)")
print(graph.get_graph().draw_mermaid())
```

**실행**

```bash
python -m scripts.agent_graph
```

실제 출력입니다.

```text
[1] 진짜 Claude에게 질문하기

질문: 17 곱하기 23은 얼마야?
 [노드 call_llm] 1번째 호출, 도구 요청 1개
 [노드 run_tools] 도구 요청 1개 처리
 [노드 call_llm] 2번째 호출, 도구 요청 0개
 도구 실행: multiply({'a': 17, 'b': 23}) -> 391
답: 17 곱하기 23은 391입니다.
입력 1540 Token, 출력 85 Token

질문: '안녕 파이썬'은 몇 글자야?
 [노드 call_llm] 1번째 호출, 도구 요청 1개
 [노드 run_tools] 도구 요청 1개 처리
 [노드 call_llm] 2번째 호출, 도구 요청 0개
 도구 실행: count_chars({'text': '안녕 파이썬'}) -> 6
답: '안녕 파이썬'은 공백을 포함해서 6글자입니다. 공백을 제외하면 5글자입니다.
입력 1535 Token, 출력 102 Token

질문: 지금 몇 시야? 그리고 12 곱하기 12도 알려줘.
 [노드 call_llm] 1번째 호출, 도구 요청 2개
 [노드 run_tools] 도구 요청 2개 처리
 [노드 call_llm] 2번째 호출, 도구 요청 0개
 도구 실행: get_time({}) -> 2026-12-03 13:19
 도구 실행: multiply({'a': 12, 'b': 12}) -> 144
답: 지금 한국 시각은 2026년 12월 3일 오후 1시 19분입니다.

12 곱하기 12는 144입니다.
입력 1652 Token, 출력 141 Token

질문: 오늘 기분이 어때?
 [노드 call_llm] 1번째 호출, 도구 요청 0개
답: 저는 AI라서 사람처럼 기분을 느끼지는 않지만, 지금 이렇게 대화할 수 있어서 좋습니다. 오늘 하루는 어떠셨어요? 좋은 일이 있었거나 마음에 걸리는 일이 있다면 편하게 이야기해 주세요.
입력 729 Token, 출력 182 Token

[2] 끝나지 않는 가짜 Claude (5바퀴에서 멈추는지)
 [노드 call_llm] 1번째 호출, 도구 요청 1개
 [노드 run_tools] 도구 요청 1개 처리
 [노드 call_llm] 2번째 호출, 도구 요청 1개
 [노드 run_tools] 도구 요청 1개 처리
 [노드 call_llm] 3번째 호출, 도구 요청 1개
 [노드 run_tools] 도구 요청 1개 처리
 [노드 call_llm] 4번째 호출, 도구 요청 1개
 [노드 run_tools] 도구 요청 1개 처리
 [노드 call_llm] 5번째 호출, 도구 요청 1개
 [노드 run_tools] 도구 요청 1개 처리
답: 5바퀴를 돌아도 끝나지 않아서 멈췄어요.
도구 실행 횟수: 5

그림(Mermaid 글)
---
config:
  flowchart:
    curve: linear
---
graph TD;
        __start__([<p>__start__</p>]):::first
        call_llm(call_llm)
        run_tools(run_tools)
        __end__([<p>__end__</p>]):::last
        __start__ --> call_llm;
        call_llm -.-> __end__;
        call_llm -.-> run_tools;
        run_tools -.-> __end__;
        run_tools -.-> call_llm;
        classDef default fill:#f2f0ff,line-height:1.2
        classDef first fill-opacity:0
        classDef last fill:#bfb6fc
```

- **어떤 도구를 쓸지, 쓸지 말지를 Claude가 정했습니다.** 세 번째 질문에서는 한 번의 응답에 도구 2개(`get_time`, `multiply`)를 동시에 요청했고, 네 번째 질문에서는 도구를 쓰지 않았습니다. 우리 코드에는 "이 질문에는 이 도구"라는 규칙이 없습니다. 이것이 Workflow와 Agent의 차이입니다.
- **도구를 쓴 질문은 입력 토큰이 약 2배**(1540 대 729)입니다. 도구를 한 번 쓰면 Claude를 두 번 부르고, 호출할 때마다 도구 설명과 지금까지의 대화를 다시 보내기 때문입니다.
- 가짜 Claude가 끝없이 도구를 부탁해도 **5바퀴에서 멈췄습니다.** 멈춤 조건(`after_tools`)을 우리가 직접 넣었기 때문이고, `ask_agent`는 `recursion_limit=25`를 마지막 안전망으로 한 번 더 걸어 둡니다.
- 순서도의 점선 `-.->`은 갈림길입니다. `call_llm`에서는 `END` 또는 `run_tools`로, `run_tools`에서는 `END` 또는 `call_llm`(되돌아감)으로 갑니다.
- 같은 가짜 Claude로 `ask_with_tools`와 이 그래프를 8가지 상황에서 비교했을 때 답, 도구 기록, 토큰이 모두 같았습니다.(샌드박스에서 확인)

---

### 실습 3. `create_agent`: 같은 일을 한 줄로

2번 실습에서 `AgentState`, 노드 두 개, 갈림길 두 개로 지은 것을 `create_agent`가 한 번에 만들어 줍니다. 2번 실습의 코드와 비교해 보세요.

- `create_agent(model=llm, tools=tools, system_prompt=...)`: 우리 `chatbot.py`의 `llm`과 `tools` 목록을 **그대로** 넘깁니다.
- 실행은 `agent.invoke({"messages": [...]})`이고, 결과는 Agent의 상태입니다. 최종 답은 `result["messages"]`의 마지막 메시지에 있습니다.
- `create_agent`의 결과에는 `in_tokens` 같은 칸이 없어서, 메시지를 훑으며 토큰을 직접 더합니다.
- 문서에 따르면 `create_agent`는 [재귀 한도를 9,999단계로 두고, 서비스에서는 `invoke`의 설정에 더 낮은 `recursion_limit`을 주거나 `ModelCallLimitMiddleware`로 모델 호출을 제한하라고 안내합니다](https://docs.langchain.com/oss/python/langchain/agents). 별도의 "최대 반복 횟수" 설정은 문서에 없었습니다.

**파일 만들기: `scripts/agent_create.py`**

```python
# create_agent로 Agent 만들기 (터미널 실습)
# 실행: python -m scripts.agent_create

import tomllib

from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, ToolMessage
from langgraph.errors import GraphRecursionError

from chatbot import get_message_text, tools

SYSTEM_PROMPT = "당신은 친절한 한국어 도우미입니다. 계산이나 시각, 글자 수는 도구로 확인해서 답하세요."

def build_create_agent(llm, system_prompt=SYSTEM_PROMPT):
    return create_agent(model=llm, tools=tools, system_prompt=system_prompt)

def ask_create_agent(agent, question, recursion_limit=25):
    # 돌려주는 값: (최종 답, 도구 실행 기록 목록, 입력 토큰, 출력 토큰)
    try:
        final = agent.invoke({"messages": [{"role": "user", "content": question}]},
                             config={"recursion_limit": recursion_limit})
    except GraphRecursionError:
        return f"{recursion_limit}단계를 돌아도 끝나지 않아서 멈췄어요.", [], 0, 0
    steps = []
    in_tokens = 0
    out_tokens = 0
    pending = {}  # 도구 요청 번호 -> (이름, 입력값)
    for message in final["messages"]:
        if isinstance(message, AIMessage):
            in_tokens = in_tokens + message.usage_metadata["input_tokens"]
            out_tokens = out_tokens + message.usage_metadata["output_tokens"]
            for call in message.tool_calls:
                pending[call["id"]] = (call["name"], call["args"])
        elif isinstance(message, ToolMessage):
            name, args = pending[message.tool_call_id]
            steps.append({"name": name, "args": args, "result": get_message_text(message),
                          "ok": message.status != "error"})
    last = final["messages"][-1]
    answer = get_message_text(last) if isinstance(last, AIMessage) else ""
    if answer == "":
        answer = "답을 만들지 못했어요."
    return answer, steps, in_tokens, out_tokens

QUESTIONS = ["17 곱하기 23은 얼마야?", "'안녕 파이썬'은 몇 글자야?",
             "지금 몇 시야? 그리고 12 곱하기 12도 알려줘.", "오늘 기분이 어때?"]

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)
    agent = build_create_agent(llm)
    for question in QUESTIONS:
        print(f"\n질문: {question}")
        answer, steps, in_tokens, out_tokens = ask_create_agent(agent, question)
        for step in steps:
            print(f" - 도구 {step['name']}({step['args']}) → {step['result']} ({'성공' if step['ok'] else '실패'})")
        print(f"답: {answer}")
        print(f"토큰: 입력 {in_tokens} / 출력 {out_tokens}")
```

**실행**

```bash
python -m scripts.agent_create
```

실제 출력입니다.

```text

질문: 17 곱하기 23은 얼마야?
 - 도구 multiply({'a': 17, 'b': 23}) → 391 (성공)
답: 17 곱하기 23은 391입니다.
토큰: 입력 1640 / 출력 85

질문: '안녕 파이썬'은 몇 글자야?
 - 도구 count_chars({'text': '안녕 파이썬'}) → 6 (성공)
답: '안녕 파이썬'은 공백을 포함해 6글자입니다.
토큰: 입력 1635 / 출력 84

질문: 지금 몇 시야? 그리고 12 곱하기 12도 알려줘.
 - 도구 get_time({}) → 2026-12-03 13:06 (성공)
 - 도구 multiply({'a': 12, 'b': 12}) → 144 (성공)
답: 지금 한국 시각은 2026년 12월 3일 13시 6분입니다.

12 곱하기 12는 144입니다.
토큰: 입력 1752 / 출력 138

질문: 오늘 기분이 어때?
답: 저는 감정을 느끼는 존재는 아니라서, 기분이 좋다거나 나쁘다고 말씀드리기는 어렵습니다. 그래도 오늘 하루가 즐거우셨으면 좋겠어요.

혹시 오늘 무슨 일이 있으셨나요? 기분이 좋은 일이든 힘든 일이든 편하게 이야기해 주시면 함께 들어 드릴게요. 계산이나 글자 수 세기처럼 도와드릴 일이 있으면 그것도 말씀해 주세요.
토큰: 입력 779 / 출력 197
```

- 네 질문 모두 2번 실습과 **같은 선택**을 했습니다(도구 1개, 1개, 2개, 없음).
- 입력 토큰을 2번 실습과 비교하면 `system_prompt` 한 줄이 호출마다 더해지는 모습이 보입니다.

| 질문              | 2번 실습 | 3번 실습 | 차이 | Claude 호출 횟수 |
| ----------------- | -------- | -------- | ---- | ---------------- |
| 17 곱하기 23      | 1540     | 1640     | +100 | 2                |
| '안녕 파이썬'     | 1535     | 1635     | +100 | 2                |
| 몇 시야? + 12×12  | 1652     | 1752     | +100 | 2                |
| 오늘 기분이 어때? | 729      | 779      | +50  | 1                |

호출 1번당 **정확히 50토큰**씩 늘었습니다. `system_prompt`가 호출마다 함께 전송되기 때문으로 보이며, 이 값을 따로 재어 확인하지는 않았습니다.

- **2번 실습에는 있던 장치가 `create_agent`에는 기본으로 없습니다.** 도구 오류 처리, 한 번에 N개 제한, 같은 요청 건너뛰기, 전체 도구 개수 제한입니다. 5번 실습에서 다룹니다.

---

### 실습 4. 문서 검색을 도구로 만들기

40~41단계의 RAG 그래프는 질문이 오면 **항상** 검색부터 했습니다(Workflow). 이번에는 문서 검색을 `multiply`나 `get_time`과 같은 **도구 하나**로 만들어 Agent에게 줍니다. 검색할지 말지는 Claude가 정합니다.

- 기존 `answer_with_sources`는 **그대로 두고** 도구 안에서 불러 쓰기만 하므로 `chatbot.py`는 고치지 않았습니다.
- `make_doc_search_tool(gemini, supabase, doc_llm, log)`는 도구를 **만들어 돌려주는 함수**입니다. 안에서 `@tool`로 `search_documents`를 정의해서, 바깥의 `gemini`, `supabase`를 도구가 그대로 쓸 수 있습니다.
- 도구의 **설명글**이 "쇼핑몰 규정을 묻는 질문에만 쓰라"고 알려 줍니다. Claude는 이 글을 읽고 도구를 쓸지 고릅니다.
- 도구 안에서 `answer_with_sources`가 Claude를 한 번 더 부르는데, 이 토큰은 Agent 토큰에 잡히지 않아서 `log`에 따로 기록합니다.
- 검색 중 예외가 나도 프로그램이 멈추지 않도록 `try`로 감싸 안내문을 돌려줍니다. (가짜 Gemini/Supabase로 예외를 일으켰을 때 "문서를 검색하지 못했어요 (RuntimeError)"가 돌아오는 것을 샌드박스에서 확인했습니다.)

**파일 만들기: `scripts/agent_docs.py`**

```python
# 문서 검색을 도구로 만들어 Agent에게 주기 (터미널 실습)
# 실행: python -m scripts.agent_docs

import getpass
import tomllib

import anthropic
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (
    answer_with_sources,
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
    format_sources,
    make_doc_llm,
    tools,
)
from scripts.agent_create import ask_create_agent

SYSTEM_PROMPT = (
    "당신은 쇼핑몰 안내 도우미입니다. "
    "배송, 환불, 교환, 회원 등급 같은 쇼핑몰 규정은 search_documents 도구로 확인하고, 그 결과를 근거로 답하세요. "
    "계산, 시각, 글자 수는 다른 도구로 확인하세요. 도구가 필요 없는 질문은 바로 답하세요."
)

def make_doc_search_tool(gemini, supabase, doc_llm, log):
    # 문서 검색 도구를 만들어 돌려줍니다. log에는 검색이 끝날 때마다 상태와 토큰이 쌓입니다.
    @tool
    def search_documents(question: str) -> str:
        """쇼핑몰 안내 문서(배송, 환불, 교환, 회원 등급 등)에서 답을 찾아 줍니다. 쇼핑몰 규정을 묻는 질문에만 쓰고, 계산이나 시각에는 쓰지 마세요."""
        try:
            result = answer_with_sources(gemini, supabase, doc_llm, question)
        except Exception as e:
            log.append({"status": "error", "in": 0, "out": 0})
            return f"문서를 검색하지 못했어요 ({type(e).__name__})"
        log.append({"status": result["status"], "in": result["input_tokens"], "out": result["output_tokens"]})
        text = result["answer"]
        sources = format_sources(result["sources"])
        if sources != "":
            text = text + "\n" + sources
        return text

    return search_documents

QUESTIONS = [
    "교환은 어떤 경우에 되나요?",
    "17 곱하기 23은 얼마야?",
    "오늘 서울 날씨는 어때요?",
    "문서에서 배송비 규정을 찾아서, 25000원짜리 상품 하나를 사면 상품값과 배송비를 합쳐 얼마인지 계산해 줘.",
]

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
    supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
    llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)

    doc_log = []
    search_tool = make_doc_search_tool(gemini, supabase, make_doc_llm(llm), doc_log)
    agent = create_agent(model=llm, tools=tools + [search_tool], system_prompt=SYSTEM_PROMPT)

    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    try:
        for question in QUESTIONS:
            doc_log.clear()
            print(f"\n질문: {question}")
            answer, steps, in_tokens, out_tokens = ask_create_agent(agent, question)
            for step in steps:
                print(f" - 도구 {step['name']}({step['args']}) → {step['result']} ({'성공' if step['ok'] else '실패'})")
            print(f"답: {answer}")
            print(f"Agent 토큰: 입력 {in_tokens} / 출력 {out_tokens}")
            for item in doc_log:
                print(f"문서 검색 안쪽 Claude: 상태 {item['status']} / 입력 {item['in']} / 출력 {item['out']}")
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)

    auth_sign_out(supabase)
```

**실행** (이메일과 비밀번호를 직접 입력합니다. 다른 명령과 함께 붙여 넣으면 뒤 줄이 입력으로 들어가므로 **혼자** 실행합니다.)

```bash
python -m scripts.agent_docs
```

실제 출력입니다. 이메일은 가렸습니다.

```text
이메일: (본인 이메일 입력)
비밀번호: (입력해도 화면에 보이지 않음)

질문: 교환은 어떤 경우에 되나요?
 - 도구 search_documents({'question': '교환은 어떤 경우에 가능한가요?'}) → 상품이 불량이거나 잘못 배송된 경우에는 받은 날부터 30일 안에 교환할 수 있습니다. 이때 배송비는 초록상점이 부담합니다. 단순 변심으로 인한 교환은 왕복 배송비 6,000원을 고객이 부담합니다.
출처: docs/shop_guide.txt #3 (성공)
답: 교환은 크게 두 가지 경우로 나뉩니다.

- **상품 불량이거나 잘못 배송된 경우:** 받은 날부터 30일 안에 교환할 수 있습니다. 이때 배송비는 쇼핑몰이 부담합니다.
- **단순 변심에 의한 교환:** 왕복 배송비 6,000원을 고객이 부담합니다.

출처: 쇼핑몰 안내 문서 (docs/shop_guide.txt #3)
Agent 토큰: 입력 2255 / 출력 264
문서 검색 안쪽 Claude: 상태 ok / 입력 1476 / 출력 184

질문: 17 곱하기 23은 얼마야?
 - 도구 multiply({'a': 17, 'b': 23}) → 391 (성공)
답: 17 곱하기 23은 391입니다.
Agent 토큰: 입력 2132 / 출력 85

질문: 오늘 서울 날씨는 어때요?
답: 죄송하지만 저는 실시간 날씨 정보를 확인할 수 있는 도구가 없어서 오늘 서울 날씨는 알려 드릴 수 없습니다. 기상청 날씨누리(weather.go.kr)나 포털 사이트의 날씨 검색, 또는 날씨 앱에서 확인하시는 것이 정확합니다.

쇼핑몰 관련해서는 배송, 환불, 교환, 회원 등급 같은 규정을 도와드릴 수 있습니다. 궁금한 점이 있으시면 말씀해 주세요.
Agent 토큰: 입력 1030 / 출력 321

질문: 문서에서 배송비 규정을 찾아서, 25000원짜리 상품 하나를 사면 상품값과 배송비를 합쳐 얼마인지 계산해 줘.
 - 도구 search_documents({'question': '배송비 규정은 어떻게 되나요?'}) → 배송비는 3,000원이며, 30,000원 이상 구매하면 무료입니다. 제주와 도서 산간 지역은 배송비가 2,000원 더 붙습니다. 또한 최근 6개월 동안 100,000원 이상 구매해 우수 등급이 되면 배송비가 항상 무료입니다.
출처: docs/shop_guide.txt #2, docs/membership.txt #2 (성공)
 - 도구 add({'a': 25000, 'b': 3000}) → 28000 (성공)
답: 상품값 25,000원과 배송비 3,000원을 합치면 **총 28,000원**입니다.

배송비 규정(출처: docs/shop_guide.txt #2, docs/membership.txt #2)은 다음과 같습니다.
- 기본 배송비는 3,000원입니다.
- 30,000원 이상 구매하면 배송비가 무료입니다. 이 상품은 25,000원이라 해당하지 않습니다.
- 제주와 도서 산간 지역은 배송비가 2,000원 더 붙습니다. 이 경우 총액은 30,000원이 됩니다.
- 최근 6개월 동안 100,000원 이상 구매해 우수 등급이 되면 배송비가 항상 무료입니다.
Agent 토큰: 입력 3892 / 출력 505
문서 검색 안쪽 Claude: 상태 ok / 입력 1418 / 출력 194
```

- **질문마다 Claude가 길을 골랐습니다.** 교환 질문은 검색, 곱셈은 `multiply`, 날씨는 **도구를 하나도 쓰지 않고** 도구가 없다고 안내, 배송비 계산은 **검색 → `add`** 두 종류를 이어서 썼습니다. 40~41단계 그래프는 날씨 질문도 검색부터 했고, 점수가 낮아 Claude를 부르지 않고 끝났습니다(상태 `low_score`, 토큰 0/0).
- **도구를 늘리면 쓰지 않는 질문도 비싸집니다.** 같은 곱셈 질문의 입력 토큰이 3번 실습의 1640에서 2132로 **+492**(Claude 호출 2번이라 호출당 약 +246) 늘었습니다. 새 도구의 설명글과 더 길어진 `system_prompt`가 호출마다 함께 전송되기 때문으로 **추정**합니다(둘을 따로 재지는 않았습니다).
- **실제 비용은 Agent와 안쪽 Claude의 합입니다.** 교환 질문은 2255 + 1476 = 3731, 배송비 계산은 3892 + 1418 = 5310입니다.
- **출처 표기는 Claude가 정합니다.** 도구 결과의 `출처:` 줄은 코드가 만든 것이지만, 최종 답의 출처 표기는 Claude가 다시 쓴 글입니다. 같은 질문을 두 번 실행했을 때 `(출처: docs/shop_guide.txt #3)`와 `출처: 쇼핑몰 안내 문서 (docs/shop_guide.txt #3)`처럼 **표기가 달랐습니다.** 출처를 반드시 같은 모양으로 보여야 한다면 코드가 도구 결과(`steps`)에서 읽어 붙여야 합니다. 이번 단계에서는 이 부분을 구현하지 않았습니다.
- 두 번 실행의 입력 토큰은 처음 세 질문에서 같았고(2255, 2132, 1030), 출력 토큰은 달랐습니다. 입력은 우리가 보내는 글이 같아서 같고, 출력은 Claude가 쓴 글이라 달라집니다.
- 단계 줄의 `성공`/`실패`는 **도구가 정상적으로 값을 돌려줬는지**를 뜻합니다. 검색이 `not_found`여도 안내문이 정상 값으로 돌아오면 `성공`으로 찍히므로, 검색의 결과 상태는 "안쪽 Claude" 줄의 상태로 봅니다.
- 네 번째 답은 필요한 계산(28,000원) 외에 제주 추가 비용, 우수 등급 무료 같은 **문서 내용도 길게 풀어 썼습니다.** 말투와 길이는 `system_prompt`로 조절할 수 있지만 이번 단계에서는 바꾸지 않았고, 45단계 평가에서 다룹니다.

---

### 실습 5. 안전장치: 도구 오류와 끝없는 반복

`create_agent`에 기본으로 없는 안전장치를 가짜 Claude로 **일부러 일으켜서** 확인합니다. 가짜 Claude를 쓰므로 API를 부르지 않아 비용이 들지 않고, 새 패키지도 필요 없습니다.

| 새 이름                           | 뜻                                                                                                                 |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `class FakeClaude(BaseChatModel)` | `ForeverLLM`과 같은 연습용 가짜인데, `create_agent`에 넣으려면 진짜 모델의 틀을 따라야 해서 조금 깁니다            |
| `@wrap_tool_call`                 | 함수 위에 붙이는 표시(데코레이터)로, 이 함수가 **도구 실행을 감쌉니다.** `handler(request)`가 진짜 도구 실행입니다 |
| `middleware=[...]`                | `create_agent`에 안전장치를 끼우는 칸                                                                              |
| `exit_behavior`                   | 한도에 닿았을 때 `"end"`(깨끗이 끝내기), `"continue"`(그 도구만 막고 계속), `"error"`(오류 내기)                   |

**파일 만들기: `scripts/agent_safety.py`**

```python
# Agent 안전장치 실험: 도구 오류와 끝없는 반복 (터미널 실습, API 호출 없음)
# 실행: python -m scripts.agent_safety

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware, wrap_tool_call
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.errors import GraphRecursionError

from chatbot import get_message_text, tools

class FakeClaude(BaseChatModel):
    # 연습용 가짜 Claude. mode가 "zero"면 0으로 나누기를 한 번 부탁한 뒤 마무리하고,
    # "forever"면 도구를 끝없이 부탁합니다. (진짜 Claude를 부르지 않아서 돈이 들지 않아요)
    mode: str
    count: int = 0

    @property
    def _llm_type(self):
        return "fake-claude"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.count = self.count + 1
        if self.mode == "zero" and self.count > 1:
            message = AIMessage(content="0으로는 나눌 수 없어요.")
        elif self.mode == "zero":
            message = AIMessage(content="", tool_calls=[{"name": "divide", "args": {"a": 1, "b": 0}, "id": "call_1"}])
        else:
            call = {"name": "multiply", "args": {"a": self.count, "b": 2}, "id": f"call_{self.count}"}
            message = AIMessage(content="", tool_calls=[call])
        return ChatResult(generations=[ChatGeneration(message=message)])

@wrap_tool_call
def catch_tool_errors(request, handler):
    # 도구가 예외를 내면 프로그램을 멈추지 않고, 실패했다는 도구 결과로 바꿔 줍니다.
    try:
        return handler(request)
    except Exception as e:
        return ToolMessage(content=f"도구를 실행하지 못했어요 ({type(e).__name__})",
                           tool_call_id=request.tool_call["id"], status="error")

def run(mode, middleware=(), recursion_limit=25):
    # 돌려주는 값: (어떻게 끝났는지, 도구 결과 개수와 그중 성공 개수, 마지막 말)
    agent = create_agent(model=FakeClaude(mode=mode), tools=tools, middleware=list(middleware))
    try:
        final = agent.invoke({"messages": [{"role": "user", "content": "시작"}]},
                             config={"recursion_limit": recursion_limit})
    except GraphRecursionError:
        return "recursion_limit에서 멈춤", "?", "(오류로 끝나서 마지막 말 없음)"
    except Exception as e:
        return f"프로그램 오류: {type(e).__name__}", "?", "(오류로 끝나서 마지막 말 없음)"
    results = [m for m in final["messages"] if isinstance(m, ToolMessage)]
    good = len([m for m in results if m.status != "error"])
    return "정상 종료", f"{len(results)}개(성공 {good}개)", get_message_text(final["messages"][-1])

if __name__ == "__main__":
    print("[1] 도구가 예외를 낼 때 (0으로 나누기)")
    for name, middleware in [("기본", []), ("오류 처리 추가", [catch_tool_errors])]:
        how, done, last = run("zero", middleware)
        print(f" {name}: {how} / 도구 결과 {done} / 마지막 말: {last}")

    print("\n[2] 도구를 끝없이 부탁할 때 (recursion_limit=25 기준)")
    cases = [
        ("아무 장치 없음", []),
        ("모델 호출 3번까지", [ModelCallLimitMiddleware(run_limit=3, exit_behavior="end")]),
        ("도구 3번까지(end)", [ToolCallLimitMiddleware(run_limit=3, exit_behavior="end")]),
        ("도구 3번까지(continue)", [ToolCallLimitMiddleware(run_limit=3, exit_behavior="continue")]),
    ]
    for name, middleware in cases:
        how, done, last = run("forever", middleware)
        print(f" {name}: {how} / 도구 결과 {done} / 마지막 말: {last}")
```

**실행**

```bash
python -m scripts.agent_safety
```

실제 출력입니다.

```text
[1] 도구가 예외를 낼 때 (0으로 나누기)
 기본: 프로그램 오류: ZeroDivisionError / 도구 결과 ? / 마지막 말: (오류로 끝나서 마지막 말 없음)
 오류 처리 추가: 정상 종료 / 도구 결과 1개(성공 0개) / 마지막 말: 0으로는 나눌 수 없어요.

[2] 도구를 끝없이 부탁할 때 (recursion_limit=25 기준)
 아무 장치 없음: recursion_limit에서 멈춤 / 도구 결과 ? / 마지막 말: (오류로 끝나서 마지막 말 없음)
 모델 호출 3번까지: 정상 종료 / 도구 결과 3개(성공 3개) / 마지막 말: Model call limits exceeded: run limit (3/3)
 도구 3번까지(end): 정상 종료 / 도구 결과 4개(성공 3개) / 마지막 말: Tool call limit reached: run limit exceeded (4/3 calls).
 도구 3번까지(continue): recursion_limit에서 멈춤 / 도구 결과 ? / 마지막 말: (오류로 끝나서 마지막 말 없음)
```

| 줄                       | 의미                                                                                                                                                                                       |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [1] 기본                 | 도구 안의 예외가 그대로 올라와 **프로그램이 멈춥니다.** 33~34단계의 `run_tool_call`이 하던 "도구 오류를 안내문으로 바꾸기"가 `create_agent`에는 기본으로 없습니다                          |
| [1] 오류 처리 추가       | `@wrap_tool_call`로 예외를 "도구 실패" 결과로 바꾸면 Claude가 이어서 마무리합니다                                                                                                          |
| [2] 아무 장치 없음       | `recursion_limit`(25단계)에서야 오류로 멈춥니다. 정상 종료가 아니라 안전망입니다                                                                                                           |
| 모델 호출 3번까지        | Claude를 3번 부른 뒤 깨끗이 끝납니다. 가장 직접적인 "최대 반복 횟수"입니다                                                                                                                 |
| 도구 3번까지(`end`)      | 도구 결과 4개는 **3개 실행 + 1개 "한도 초과"로 막힌 결과**입니다                                                                                                                           |
| 도구 3번까지(`continue`) | 막힌 도구만 거절하고 Claude는 계속 부탁하므로 결국 `recursion_limit`까지 갑니다. 이 가짜는 거절을 봐도 멈추지 않지만, 진짜 Claude는 거절을 보면 보통 멈출 것으로 예상합니다(확인하지 않음) |

- 한도에 걸려 끝난 줄의 마지막 말이 **영어 문장**입니다. 화면에 그대로 보여 주면 안 되고, 6번 실습에서 우리 말 문장으로 바꿉니다.
- [문서](https://docs.langchain.com/oss/python/langchain/middleware/built-in)에는 `ModelCallLimitMiddleware`의 `exit_behavior`가 `end`(기본)와 `error`, `ToolCallLimitMiddleware`가 `continue`(기본), `error`, `end`라고 나와 있습니다.
- 같은 문서는 도구 호출 한도의 `end`가 **도구 하나만 제한할 때만 동작하고, 다른 도구의 호출이 대기 중이면 `NotImplementedError`가 난다**고 설명합니다. 그런데 설치된 `langchain 1.5.2`에서는 도구를 가리지 않는 한도(`tool_name` 없음)에 `end`를 써도 오류가 나지 않았습니다. 도구 5종류를 한 번에 부탁하는 가짜 Claude로 한도를 3으로 걸었더니 **오류 없이 멈췄고, 그 묶음의 도구는 하나도 실행되지 않았습니다**(막힌 2개는 "한도 초과", 나머지 3개는 "다른 호출 때문에 실행 전에 멈춤").(샌드박스에서 확인, PC에서는 이 시험을 돌리지 않음) 버전에 따라 동작이 다를 수 있으니, `langchain`을 올릴 때는 이 부분을 다시 확인해야 합니다.
- 도구 오류 처리는 [Agents 문서](https://docs.langchain.com/oss/python/langchain/agents)에 `wrap_tool_call`이 언급되어 있지 않고 일시적 실패를 위한 재시도 미들웨어를 안내합니다. 이 단계의 `catch_tool_errors`는 `langchain.agents.middleware`의 `wrap_tool_call`로 직접 만든 것이고, 설치한 버전에서 동작하는 것을 위 시험으로 확인했습니다.

---

### 실습 6. `chatbot.py`에 추가하고 기존 방식과 비교

5번 실습의 안전장치를 `chatbot.py`의 함수로 옮깁니다. `ask_with_tools`가 하던 장치 중 `create_agent`로 **그대로 옮길 수 있는 것과 없는 것**을 나누고, 어디까지 옮길지는 직접 정했습니다.

| `ask_with_tools`의 장치 | 새 방식                                 |
| ----------------------- | --------------------------------------- |
| 최대 바퀴 수 5          | 옮김 (`ModelCallLimitMiddleware`)       |
| 전체 도구 개수 10       | 옮김 (`ToolCallLimitMiddleware`, `end`) |
| 도구 오류를 안내문으로  | 옮김 (`catch_tool_errors`)              |
| 한 번에 5개까지만 실행  | **옮기지 않음**                         |
| 같은 요청 건너뛰기      | **옮기지 않음**                         |

마지막 두 가지는 "한도 2개만"(모델 호출 5번, 도구 10번)을 선택했습니다. 코드가 짧아지는 대신, 같은 요청이 반복되면 그냥 실행되고 한도가 비용을 막아 줍니다.

- 한도 안내문(영어)은 진짜 답과 겉모양이 같아서 **개수로 판별**합니다. AI 메시지가 `max_rounds`보다 많으면 모델 호출 한도, 도구 결과가 `max_total_calls`보다 많으면 도구 한도로 멈춘 것입니다. 이때 `ask_with_tools`(33~34단계)와 같은 우리 말 문장을 돌려줍니다.
- 한도 안내문은 토큰 정보가 없는 메시지라서, 토큰은 `usage_metadata or {}`로 **없으면 0**으로 셉니다.
- `ask_tool_agent`의 `recursion_limit` 기본값은 **50**입니다. 처음에 25로 두었더니, 가짜 Claude가 끝없이 도구를 부탁하는 시험에서 모델 호출 한도(5번)가 아니라 `recursion_limit`에서 먼저 멈췄습니다. `recursion_limit`은 바퀴 수가 아니라 **그래프 단계 수**를 세는데, 장치 없이는 한 바퀴가 약 2단계(모델, 도구)지만 한도 장치 2개를 끼우면 **5단계**(한도 확인, 모델, 한도 확인 2개, 도구)가 되어 5바퀴에 25단계가 필요했기 때문입니다.(샌드박스에서 확인)
- `ask_tool_agent`는 `ask_with_tools`와 **같은 모양**(답, 기록, 입력 토큰, 출력 토큰)으로 돌려줍니다. 나중에 화면 코드에서 둘을 바꿔 끼우기 쉽게 하기 위해서입니다.

**1) `chatbot.py` 맨 위 import 고치기**

19번 줄에 `AIMessage`를 추가합니다.

```python
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
```

20번 줄(`from langchain_core.tools import tool`) 바로 아래에 세 줄을 추가합니다.

```python
from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware, wrap_tool_call
from langgraph.errors import GraphRecursionError
```

**2) `chatbot.py` 맨 끝에 붙이기**

- 파일의 마지막 줄(`return builder.compile()`) 끝에 줄바꿈이 없었으므로 `Ctrl + End` → **Enter 세 번** → 붙여넣기 순서로 합니다.

```python
MAX_AGENT_ROUNDS = 5
MAX_AGENT_TOOL_CALLS = 10
AGENT_SYSTEM_PROMPT = "당신은 친절한 한국어 도우미입니다. 계산이나 시각, 글자 수는 도구로 확인해서 답하세요."


@wrap_tool_call
def catch_tool_errors(request, handler):
    # 도구가 예외를 내면 프로그램을 멈추지 않고, 실패했다는 도구 결과로 바꿔 줍니다.
    try:
        return handler(request)
    except Exception as e:
        return ToolMessage(
            content=f"도구를 실행하지 못했어요 ({type(e).__name__})",
            tool_call_id=request.tool_call["id"],
            status="error",
        )


def build_tool_agent(llm, tool_list=None, system_prompt=AGENT_SYSTEM_PROMPT,
                     max_rounds=MAX_AGENT_ROUNDS, max_total_calls=MAX_AGENT_TOOL_CALLS):
    # create_agent로 Agent를 만듭니다. 모델 호출 횟수와 도구 실행 횟수에 한도를 걸고, 도구 오류는 안내문으로 바꿉니다.
    if tool_list is None:
        tool_list = tools
    middleware = [
        ModelCallLimitMiddleware(run_limit=max_rounds, exit_behavior="end"),
        ToolCallLimitMiddleware(run_limit=max_total_calls, exit_behavior="end"),
        catch_tool_errors,
    ]
    return create_agent(model=llm, tools=tool_list, system_prompt=system_prompt, middleware=middleware)


def ask_tool_agent(agent, question, max_rounds=MAX_AGENT_ROUNDS, max_total_calls=MAX_AGENT_TOOL_CALLS,
                   recursion_limit=50):
    # 돌려주는 값: (최종 답, 도구 실행 기록 목록, 입력 토큰, 출력 토큰)  (ask_with_tools와 같은 모양)
    # max_rounds, max_total_calls는 build_tool_agent에 준 값과 같아야 합니다.
    try:
        final = agent.invoke({"messages": [HumanMessage(question)]}, config={"recursion_limit": recursion_limit})
    except GraphRecursionError:
        return f"{recursion_limit}단계를 돌아도 끝나지 않아서 멈췄어요.", [], 0, 0

    messages = final["messages"]
    steps = []
    in_tokens = 0
    out_tokens = 0
    round_number = 0
    pending = {}  # 도구 요청 번호 -> (몇 번째 바퀴, 이름, 입력값)
    ai_count = 0
    tool_count = 0
    for message in messages:
        if isinstance(message, AIMessage):
            ai_count = ai_count + 1
            round_number = round_number + 1
            usage = message.usage_metadata or {}
            in_tokens = in_tokens + usage.get("input_tokens", 0)
            out_tokens = out_tokens + usage.get("output_tokens", 0)
            for call in message.tool_calls:
                pending[call["id"]] = (round_number, call["name"], call["args"])
        elif isinstance(message, ToolMessage):
            tool_count = tool_count + 1
            number, name, args = pending.get(message.tool_call_id, (round_number, "알 수 없음", {}))
            steps.append(
                {"round": number, "name": name, "args": args, "result": get_message_text(message),
                 "ok": message.status != "error"}
            )

    if ai_count > max_rounds:
        answer = f"{max_rounds}바퀴를 돌아도 끝나지 않아서 멈췄어요."
    elif tool_count > max_total_calls:
        answer = f"도구는 질문 하나에 {max_total_calls}번까지만 실행해서 멈췄어요."
    else:
        answer = get_message_text(messages[-1])
        if answer == "":
            answer = "답을 만들지 못했어요."
    return answer, steps, in_tokens, out_tokens
```

**3) 비교 시험 파일 만들기: `scripts/agent_lib_test.py`**

같은 가짜 Claude로 `ask_with_tools`와 `ask_tool_agent`를 돌려 비교합니다. 위쪽 7개는 **같아야** 통과이고, 아래쪽 3개는 일부러 옮기지 않은 기능이라 **달라야** 통과입니다. 도구 결과 글자는 두 방식의 오류 문장이 달라서 비교에서 뺐습니다.

```python
# 직접 만든 방식(ask_with_tools)과 create_agent 방식(ask_tool_agent)을 같은 가짜 Claude로 비교하기
# (터미널 실습, API 호출 없음)
# 실행: python -m scripts.agent_lib_test

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from chatbot import ask_tool_agent, ask_with_tools, build_tool_agent

def usage():
    return {"input_tokens": 7, "output_tokens": 3, "total_tokens": 10}

def call(name, args, number):
    return {"name": name, "args": args, "id": f"call_{number}", "type": "tool_call"}

def reply(text="", calls=()):
    return AIMessage(content=text, tool_calls=list(calls), usage_metadata=usage())

class ScriptedClaude(BaseChatModel):
    # 정해 둔 답을 차례로 돌려주는 가짜 Claude. forever가 True면 도구를 끝없이 부탁합니다.
    replies: list
    forever: bool = False
    count: int = 0

    @property
    def _llm_type(self):
        return "scripted-claude"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.count = self.count + 1
        if self.forever:
            message = reply(calls=[call("multiply", {"a": self.count, "b": 2}, self.count)])
        else:
            message = self.replies[min(self.count - 1, len(self.replies) - 1)]
        return ChatResult(generations=[ChatGeneration(message=message)])

def many_calls(numbers):
    return reply(calls=[call("multiply", {"a": n, "b": 2}, n) for n in numbers])

# (이름, 가짜 Claude의 답 목록, forever 여부, 같아야 하는가, 설명)
SCENARIOS = [
    ("도구 없이 바로 답", [reply("안녕하세요")], False, True, ""),
    ("도구 한 번", [reply(calls=[call("multiply", {"a": 17, "b": 23}, 1)]), reply("391이에요")], False, True, ""),
    ("두 도구 한 번에", [reply(calls=[call("multiply", {"a": 12, "b": 12}, 1), call("get_time", {}, 2)]), reply("끝")],
     False, True, ""),
    ("없는 도구", [reply(calls=[call("delete_all", {}, 1)]), reply("못 했어요")], False, True, ""),
    ("잘못된 인자", [reply(calls=[call("multiply", {"a": "열", "b": 23}, 1)]), reply("실패했어요")], False, True, ""),
    ("0으로 나누기", [reply(calls=[call("divide", {"a": 1, "b": 0}, 1)]), reply("나눌 수 없어요")], False, True, ""),
    ("끝나지 않음", [], True, True, ""),
    ("한 번에 7개", [many_calls(range(1, 8)), reply("끝")], False, False,
     "기존은 5개만 실행하고 2개를 건너뜀 / 새 방식은 7개 모두 실행 (한 번에 N개 제한을 넣지 않기로 함)"),
    ("같은 요청 반복",
     [reply(calls=[call("multiply", {"a": 2, "b": 3}, 1)]), reply(calls=[call("multiply", {"a": 2, "b": 3}, 2)]), reply("6")],
     False, False, "기존은 두 번째 요청을 건너뜀 / 새 방식은 그대로 실행 (중복 건너뛰기를 넣지 않기로 함)"),
    ("도구 10번 초과", [many_calls(range(r * 10 + 1, r * 10 + 5)) for r in range(1, 5)] + [reply("끝")], False, False,
     "기존은 10번 이후를 건너뛰고 계속 / 새 방식은 한도에 닿으면 바로 멈춤"),
]

def summarize(result):
    # result: (답, 기록 목록, 입력 토큰, 출력 토큰). 도구 결과 글자는 오류 문장이 서로 달라서 빼고 비교합니다.
    answer, steps, in_tokens, out_tokens = result
    return answer, [(s["round"], s["name"], s["args"], s["ok"]) for s in steps], in_tokens, out_tokens

if __name__ == "__main__":
    passed = 0
    for name, replies, forever, expect_same, note in SCENARIOS:
        old = summarize(ask_with_tools(ScriptedClaude(replies=replies, forever=forever), "질문"))
        new_agent = build_tool_agent(ScriptedClaude(replies=replies, forever=forever))
        new = summarize(ask_tool_agent(new_agent, "질문"))
        same = old == new
        good = same == expect_same
        if good:
            passed = passed + 1
        label = "같음" if same else "다름"
        print(f"{name}: {label} -> {'통과' if good else '실패'}")
        if note != "":
            print(f"  이유: {note}")
        if not good:
            print("  기존:", old)
            print("  새 방식:", new)
    print(f"\n예상과 일치: {passed}/{len(SCENARIOS)}")
```

**4) 실행**

```bash
python -c "from chatbot import build_tool_agent, ask_tool_agent, catch_tool_errors; print('가져오기 성공')"
python -m scripts.agent_lib_test
```

실제 출력입니다.

```text
가져오기 성공
도구 없이 바로 답: 같음 -> 통과
도구 한 번: 같음 -> 통과
두 도구 한 번에: 같음 -> 통과
없는 도구: 같음 -> 통과
잘못된 인자: 같음 -> 통과
0으로 나누기: 같음 -> 통과
끝나지 않음: 같음 -> 통과
한 번에 7개: 다름 -> 통과
  이유: 기존은 5개만 실행하고 2개를 건너뜀 / 새 방식은 7개 모두 실행 (한 번에 N개 제한을 넣지 않기로 함)
같은 요청 반복: 다름 -> 통과
  이유: 기존은 두 번째 요청을 건너뜀 / 새 방식은 그대로 실행 (중복 건너뛰기를 넣지 않기로 함)
도구 10번 초과: 다름 -> 통과
  이유: 기존은 10번 이후를 건너뛰고 계속 / 새 방식은 한도에 닿으면 바로 멈춤

예상과 일치: 10/10
```

- 위쪽 7개는 답, 도구 기록(몇 번째 바퀴, 도구 이름, 입력값, 성공 여부), 토큰이 모두 같았습니다. 새 방식이 기존 방식과 **같은 일을 같은 모양으로** 합니다.
- 아래쪽 3개의 차이는 모두 우리가 "옮기지 않기로 한" 기능에서 나왔습니다. 의도하지 않은 차이는 없었습니다.
- **남은 과제:** 같은 요청 건너뛰기와 한 번에 N개 제한을 넣을지, 최종 답에 출처를 코드가 붙일지는 정하지 않았습니다.
- 이 시험은 가짜 Claude로만 했습니다. `build_tool_agent`와 `ask_tool_agent`를 **진짜 Claude로 돌려 본 적은 아직 없습니다.**

---

### 자주 발생하는 오류

| 증상                                                                                   | 원인                                                                                                | 해결                                                                                                             |
| -------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `WARNING: Package(s) not found: langchain`, `ModuleNotFoundError`                      | `langchain` 패키지가 설치되어 있지 않음 (이 단계에서 PC에서 실제로 확인)                            | `pip install langchain` 후 `requirements.txt`에 `langchain` 한 줄 추가                                           |
| 설치했는데 `cat requirements.txt`에 `langchain` 줄이 없음 (이 단계에서 실제로 발생)    | 파일 저장이 안 됐거나 입력 전에 확인함                                                              | `printf '\nlangchain\n' >> requirements.txt`로 추가하고 `cat`으로 다시 확인                                      |
| `ZeroDivisionError`로 프로그램이 멈춤                                                  | `create_agent`는 도구 안의 예외를 기본으로 잡지 않음 (5번 실습 출력에서 실제로 확인)                | `@wrap_tool_call` 함수에서 예외를 잡아 `status="error"`인 `ToolMessage`로 바꾼다                                 |
| 모델 호출 한도를 걸었는데 `recursion_limit`에서 먼저 멈춤 (샌드박스에서 일부러 일으킴) | `recursion_limit`은 바퀴 수가 아니라 **단계 수**. 한도 장치를 끼울수록 한 바퀴가 쓰는 단계가 늘어남 | `recursion_limit`을 넉넉히(예: 50) 둔다. 정상 멈춤은 한도 장치가 맡고 `recursion_limit`은 최후의 안전망으로 쓴다 |
| `KeyError: 'model'` (샌드박스에서 일부러 일으킴)                                       | 가짜 모델이 **같은 도구 요청 번호**(`id`)의 메시지를 반복해서 돌려줌                                | 가짜 모델이 호출마다 새 `id`를 만들어 돌려주게 한다                                                              |
| `ModuleNotFoundError: No module named 'chatbot'` (샌드박스에서 일으킴)                 | `chatbot.py`를 가져오는 파일을 `python scripts/agent_create.py`처럼 실행함                          | `python -m scripts.agent_create`처럼 `-m`으로 실행한다                                                           |

---

### 확인 문제

**1.** Workflow와 Agent는 어떻게 다른가요? 40~41단계 RAG 그래프와 이 단계의 `agent_docs.py`로 설명해 보세요.

<details>
<summary>정답 보기</summary>

Workflow는 노드의 순서를 **우리 코드가 미리 정해 둡니다.** 40~41단계 RAG 그래프는 질문이 오면 항상 검색부터 했고, 날씨 질문도 검색했습니다. Agent는 **LLM이 도구를 고르고 결과를 보고 다시 고릅니다.** `agent_docs.py`에서는 날씨 질문에 도구를 쓰지 않고, 교환 질문에는 검색을, 배송비 계산에는 검색 후 `add`를 썼습니다.

</details>

**2.** `create_agent` 한 줄이 2번 실습의 어떤 부분을 대신해 주나요? 그리고 기본으로 빠져 있는 것은 무엇인가요?

<details>
<summary>정답 보기</summary>

`AgentState`, `call_llm`, `run_tools` 노드, 두 갈림길(도구 요청이 있으면 실행, 없으면 끝)을 대신 만들어 줍니다. 기본으로 빠진 것은 **도구 예외 처리, 한 번에 N개 제한, 같은 요청 건너뛰기, 전체 도구 개수 제한, 최대 반복 횟수**입니다. 기본 `recursion_limit`은 문서 기준 9,999단계라서 한도에 기대면 비용이 큽니다.

</details>

**3.** 도구를 하나도 쓰지 않는 질문인데도 도구를 추가하면 입력 토큰이 늘어난 이유는 무엇인가요?

<details>
<summary>정답 보기</summary>

Claude를 부를 때마다 **도구 설명글과 `system_prompt`, 지금까지의 대화**를 함께 보내기 때문입니다. 도구를 쓰지 않아도 설명글은 매번 전송되므로 같은 질문의 입력 토큰이 늘었습니다(곱셈 질문 1640 → 2132). 도구를 쓰면 Claude를 두 번 이상 부르므로 그만큼 곱해집니다.

</details>

**4.** 모델 호출 한도(`ModelCallLimitMiddleware`)와 `recursion_limit`은 무엇이 다른가요?

<details>
<summary>정답 보기</summary>

모델 호출 한도는 **Claude를 부르는 횟수**를 세고, 닿으면 깨끗이 끝내는 정상 멈춤입니다. `recursion_limit`은 **그래프가 도는 단계 수**를 세고, 닿으면 `GraphRecursionError`로 멈추는 안전망입니다. 한도 장치를 끼울수록 한 바퀴가 쓰는 단계가 늘어서(이 단계에서는 2단계에서 5단계로), `recursion_limit`을 작게 두면 모델 호출 한도보다 먼저 멈출 수 있습니다.

</details>

**5.** `create_agent`로 만든 Agent의 도구 안에서 예외가 나면 기본으로 어떻게 되나요? 어떻게 해결했나요?

<details>
<summary>정답 보기</summary>

예외가 그대로 올라와 **프로그램이 멈춥니다**(`ZeroDivisionError`). `@wrap_tool_call`로 도구 실행을 감싸서 예외를 잡고, `status="error"`인 `ToolMessage`("도구를 실행하지 못했어요 (오류 이름)")로 바꾸면 Claude가 그 결과를 보고 이어서 마무리합니다.

</details>

**6.** 문서 검색을 도구로 만들었을 때 토큰 비용은 어떻게 계산해야 하나요?

<details>
<summary>정답 보기</summary>

Agent의 토큰과 **도구 안쪽에서 부른 Claude의 토큰을 더해야** 합니다. 안쪽 호출은 Agent 토큰에 잡히지 않기 때문입니다. 교환 질문은 2255 + 1476 = 3731, 배송비 계산은 3892 + 1418 = 5310이었습니다. 그래서 `agent_docs.py`는 안쪽 호출의 상태와 토큰을 `log`에 따로 기록합니다.

</details>

---

### 핵심 정리

- **Workflow**는 길을 코드가 정하고, **Agent**는 LLM이 도구를 고르며 반복한다. 문서 검색을 도구로 만들면 "검색할지 말지"도 LLM이 정한다.
- 도구 반복은 직접 짠 반복문(`ask_with_tools`), LangGraph 그래프(`agent_graph`), `create_agent` 한 줄로 모두 만들 수 있고, 같은 질문에서 같은 선택을 했다.
- `create_agent`에는 **도구 예외 처리, 도구 개수 제한, 같은 요청 건너뛰기, 최대 반복 횟수가 기본으로 없다.** `@wrap_tool_call`, `ModelCallLimitMiddleware`, `ToolCallLimitMiddleware`로 직접 끼운다.
- `recursion_limit`은 **단계 수**를 센다. 한도 장치를 끼우면 한 바퀴가 쓰는 단계가 늘므로 넉넉히 두고, 정상 멈춤은 호출 한도에 맡긴다.
- 도구가 늘면 **쓰지 않는 질문도** 호출마다 도구 설명글이 전송되어 입력 토큰이 늘고, 도구 안에서 LLM을 부르면 그 토큰은 따로 더해야 한다.
- 최종 답의 출처 표기는 Claude가 다시 쓰므로 호출마다 모양이 달라질 수 있다. 같은 모양으로 보여야 한다면 코드가 도구 결과에서 읽어 붙여야 한다.
- `chatbot.py`에 `build_tool_agent`, `ask_tool_agent`, `catch_tool_errors`를 추가했고, 기존 `ask_with_tools`와 같은 모양으로 돌려준다. 가짜 Claude로는 비교했지만 **진짜 Claude로는 아직 돌려 보지 않았다.**

### 참고 자료

- [LangChain Agents 문서 (정의, `create_agent`, 재귀 한도, `system_prompt`)](https://docs.langchain.com/oss/python/langchain/agents)
- [LangChain 내장 미들웨어 문서 (`ModelCallLimitMiddleware`, `ToolCallLimitMiddleware`, `exit_behavior`)](https://docs.langchain.com/oss/python/langchain/middleware/built-in)
- [LangGraph 워크플로와 에이전트 문서 (Workflow와 Agent의 차이)](https://docs.langchain.com/oss/python/langgraph/workflows-agents)
- [LangGraph Graph API 개요 (상태, 노드, 조건부 엣지, recursion limit)](https://docs.langchain.com/oss/python/langgraph/graph-api)
