## 40. Workflow와 LangGraph

> 브랜치: `40` · 이 단계에서 만든 파일: `scripts/graph_first.py`, `scripts/graph_reducer.py`, `scripts/graph_claude.py`, `scripts/graph_rag.py`, `scripts/graph_rag_test.py`, `chatbot.py`(함수 3개 추가), `requirements.txt`(`langgraph` 추가)

### 이 단계의 목표

- **Workflow**(우리 코드가 순서를 정하는 흐름)가 무엇인지 알고, LangGraph로 만든다.
- **State(메모판), Node(일하는 함수), Edge(화살표)** 세 가지로 흐름을 그래프로 표현한다.
- 칸마다 **덮어쓰기**와 **쌓기(reducer)** 규칙을 정할 수 있다.
- 노드 안에서 Claude를 부르는 2단계 워크플로(요약 → 번역)를 만든다.
- 38단계의 RAG 흐름(`answer_with_sources`)을 그래프로 바꾸고, 기존 함수와 결과가 같은지 비교한다.

### 핵심 개념

| 낱말           | 한마디로                                              | 이 단계의 예                                |
| -------------- | ----------------------------------------------------- | ------------------------------------------- |
| Workflow       | 순서를 **우리 코드가** 정한 흐름                      | 요약 → 번역, 검색 → 점수 확인 → 답변 → 출처 |
| Agent          | 순서를 **LLM이** 고르는 흐름 (42단계)                 | 아직 만들지 않음                            |
| State          | 모든 노드가 같이 보는 메모판 (딕셔너리)               | `{"text": ..., "length": ...}`              |
| Node           | 메모판을 보고 일하는 함수 하나                        | `clean`, `count`, `summarize`, `search`     |
| Edge           | 다음에 누구에게 넘길지 정한 화살표                    | `add_edge("clean", "count")`                |
| `START`, `END` | 출발점, 도착점 표시                                   | `add_edge(START, "clean")`                  |
| `compile()`    | 조립을 끝내고 실행 가능하게 확정                      | `graph = builder.compile()`                 |
| `invoke()`     | 처음 메모판을 넣고 한 번 실행, 최종 메모판을 돌려받음 | `graph.invoke({...})`                       |
| reducer        | 칸에 새 값이 올 때 **어떻게 합칠지** 정한 규칙        | `Annotated[list, operator.add]`             |
| Mermaid 글     | 순서도를 그리는 설계도 글                             | `graph.get_graph().draw_mermaid()`          |

노드 함수는 **바꿀 칸만** 딕셔너리로 돌려주고, 돌려주지 않은 칸은 그대로 남습니다. 칸에 규칙이 없으면 새 값이 **덮어씁니다.**

---

### 실습 1. 첫 그래프: 글 정리 → 글자 수 세기

Claude 없이 LangGraph의 뼈대(State, Node, Edge, compile, invoke)만 익힙니다.

**1) 설치와 `requirements.txt`**

```bash
pip install langgraph
pip show langgraph
```

`requirements.txt`의 **마지막 줄에 `langgraph`를 추가**합니다. (마지막 줄 끝에 줄바꿈이 없으면 줄이 붙으니, 파일 끝에서 Enter를 먼저 누른 뒤 입력합니다.)

```bash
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
```

**2) 파일 만들기: `scripts/graph_first.py`**

```python
# LangGraph 첫 그래프: 글 정리 -> 글자 수 세기 (Claude 없이, 터미널 실습)

from typing import TypedDict
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    text: str
    length: int

def clean(state):
    # 앞뒤 공백을 지우고, 여러 칸 띄어쓰기를 한 칸으로 줄입니다. 바꾼 칸(text)만 돌려줍니다.
    print(" [노드 clean] 받은 상태:", state)
    cleaned = " ".join(state["text"].split())
    return {"text": cleaned}

def count(state):
    # 정리된 글의 글자 수를 셉니다. 바꾼 칸(length)만 돌려줍니다.
    print(" [노드 count] 받은 상태:", state)
    return {"length": len(state["text"])}

builder = StateGraph(State)
builder.add_node("clean", clean)
builder.add_node("count", count)
builder.add_edge(START, "clean")
builder.add_edge("clean", "count")
builder.add_edge("count", END)
graph = builder.compile()

print("[1] 실행")
result = graph.invoke({"text": "  안녕   하세요   반가워요  "})
print("최종 상태:", result)

print("\n[2] 그림(Mermaid 글)")
print(graph.get_graph().draw_mermaid())
```

**3) 실행**

```bash
python scripts/graph_first.py
```

**실행 결과**

```text
[1] 실행
 [노드 clean] 받은 상태: {'text': '  안녕   하세요   반가워요  '}
 [노드 count] 받은 상태: {'text': '안녕 하세요 반가워요'}
최종 상태: {'text': '안녕 하세요 반가워요', 'length': 11}

[2] 그림(Mermaid 글)
---
config:
  flowchart:
    curve: linear
---
graph TD;
        __start__([<p>__start__</p>]):::first
        clean(clean)
        count(count)
        __end__([<p>__end__</p>]):::last
        __start__ --> clean;
        clean --> count;
        count --> __end__;
        classDef default fill:#f2f0ff,line-height:1.2
        classDef first fill-opacity:0
        classDef last fill:#bfb6fc
```

**4) 기존 기능이 그대로인지 확인** (`langgraph`를 설치한 뒤에도 기존 동작이 같아야 합니다)

```bash
python -m scripts.source_fake_test
python -m scripts.tool_safety_test
```

```text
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
```

#### 질문과 답변

**Q. 순서도를 그려준다는 거니? LangGraph가?**

반만 맞습니다. LangGraph의 **본업은 그래프를 실행하는 것**입니다. 노드를 화살표 순서대로 돌려 주는 진행 요원이고, 그림은 덤으로 얻는 기능입니다. 우리가 코드로 연결한 내용이 그대로 **순서도를 그리는 설계도 글(Mermaid)**로 되돌려져 나옵니다. 이 글을 그림 도구(예: GitHub의 mermaid 코드 블록)에 넣으면 순서도가 됩니다.

| 방법                 | 결과             | 추가로 필요한 것                         | 이 교재에서   |
| -------------------- | ---------------- | ---------------------------------------- | ------------- |
| `draw_mermaid()`     | Mermaid **글**   | 없음                                     | 사용          |
| `draw_mermaid_png()` | PNG 그림         | 인터넷(mermaid.ink 사이트를 이용)        | 사용하지 않음 |
| `draw_ascii()`       | 터미널 글자 그림 | `grandalf` 패키지 (없으면 `ImportError`) | 사용하지 않음 |

**Q. `graph_first.py`의 코드가 뭔지 하나도 모르겠습니다.**

회사의 접수 → 정리 담당 → 글자 수 세는 담당 → 출구로 이어지는 **릴레이**를 떠올려 보세요.

- 모두가 같은 **메모판(화이트보드)**을 봅니다. 이것이 **State**입니다.
- 각 담당자는 메모판을 보고 **자기가 한 일의 결과만** 적습니다. 이것이 **Node**입니다.
- 담당자 사이의 순서를 정한 화살표가 **Edge**입니다.
- LangGraph는 메모판을 들고 담당자들에게 차례로 돌려 주는 **진행 요원**입니다.

LangGraph 없이 같은 일을 하면 이렇습니다. (읽기용이며, 이해를 돕는 비유 코드입니다.)

```python
def clean(state):
    cleaned = " ".join(state["text"].split())
    return {"text": cleaned}

def count(state):
    return {"length": len(state["text"])}

state = {"text": "  안녕   하세요   반가워요  "}   # 처음 메모판

result = clean(state)     # 정리 담당: {"text": "안녕 하세요 반가워요"}
state.update(result)      # 메모판에 적기

result = count(state)     # 세는 담당: {"length": 11}
state.update(result)      # 메모판에 적기

print(state)              # {'text': '안녕 하세요 반가워요', 'length': 11}
```

`graph_first.py`는 이 **"부르고, 적고, 다음으로 넘기기"를 LangGraph가 대신** 하게 만든 것입니다. 노드가 둘뿐이면 직접 쓰는 편이 짧지만, 41단계에서 갈림길과 반복이 생기면 직접 쓰는 `if`는 복잡해지고 그래프는 화살표만 추가하면 됩니다.

코드를 다섯 덩어리로 보면 이렇습니다.

| 덩어리        | 코드                                                                                   | 뜻                                              |
| ------------- | -------------------------------------------------------------------------------------- | ----------------------------------------------- |
| 도구 가져오기 | `from typing import TypedDict`<br>`from langgraph.graph import END, START, StateGraph` | 메모판 설계 도구, 조립 도구, 출발점/도착점 표시 |
| 메모판 설계   | `class State(TypedDict): text: str; length: int`                                       | 메모판에 `text` 글 칸과 `length` 정수 칸이 있다 |
| 담당자        | `def clean(state): ...` / `def count(state): ...`                                      | `state`는 지금 메모판. **바꿀 칸만** 돌려준다   |
| 조립          | `add_node`, `add_edge`, `compile`                                                      | 담당자 등록, 화살표 연결, 조립 끝 확정          |
| 실행          | `graph.invoke({...})`, `draw_mermaid()`                                                | 처음 메모판을 넣고 실행, 설계도 글 뽑기         |

`add_node("clean", clean)`에서 따옴표 안의 `"clean"`은 **이름표(글자)**이고, 따옴표 없는 `clean`은 **함수 자체**입니다.

**Q. `state.update`라는 문법이 있나요?**

LangGraph나 Streamlit의 문법이 아니라 **파이썬 딕셔너리가 원래 가진 기능(메서드)**입니다. `딕셔너리.update(다른딕셔너리)`는 다른 딕셔너리의 칸을 내 딕셔너리에 **덮어써서 합칩니다.** 같은 이름의 칸은 새 값으로 바뀌고, 없던 칸은 새로 추가되며, 돌려주는 값은 없습니다(`state` 자체가 바뀝니다).

```python
state = {"text": "  안녕  ", "length": 0}
state.update({"text": "안녕"})
print(state)                      # {'text': '안녕', 'length': 0}
state.update({"length": 2})
print(state)                      # {'text': '안녕', 'length': 2}
```

주의할 점이 하나 있습니다. 위의 "LangGraph 없이" 코드는 **비유용**입니다. LangGraph가 안에서 `state.update(...)`를 그대로 부른다는 뜻이 아닙니다. 실제 LangGraph는 노드가 돌려준 칸을 메모판에 **덮어쓰는 것이 기본**이고, reducer를 지정하면 덮어쓰지 않고 **쌓을** 수 있습니다. ("돌려준 칸만 반영된다"는 결과가 같아서 `update`로 비유했습니다.)

**Q. 실행 결과를 해석해 주세요.**

_[1] 실행 부분_

| 출력                                                               | 뜻                                                                                                          |
| ------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------- |
| `[노드 clean] 받은 상태: {'text': '  안녕   하세요   반가워요  '}` | `clean`이 메모판을 받은 모습. 공백이 그대로 남아 있다                                                       |
| `[노드 count] 받은 상태: {'text': '안녕 하세요 반가워요'}`         | `count`가 받은 메모판. 공백이 정리된 글로 **바뀌어 있다**. `clean`의 결과가 다음 담당자에게 넘어왔다는 증거 |
| `최종 상태: {'text': '안녕 하세요 반가워요', 'length': 11}`        | `invoke`가 돌려준 최종 메모판. `length: 11`은 글자 9개 + 띄어쓰기 2칸                                       |

_[2] Mermaid 글 부분_

| 줄                              | 뜻                                           |
| ------------------------------- | -------------------------------------------- |
| `config: ... curve: linear`     | 화살표를 직선으로 그리라는 옵션              |
| `graph TD;`                     | 순서도를 시작한다. TD는 위에서 아래로        |
| `__start__`, `__end__`          | 우리가 쓴 `START`, `END`가 나오는 이름       |
| `clean(clean)`, `count(count)`  | 담당자 칸                                    |
| `__start__ --> clean;` 등 세 줄 | 우리가 `add_edge`로 이은 화살표 세 개와 같다 |
| `classDef ...`                  | 칸 색깔 지정. 모양 꾸미기일 뿐이다           |

---

### 실습 2. 칸의 규칙: 덮어쓰기와 쌓기

**파일 만들기: `scripts/graph_reducer.py`**

```python
# LangGraph 상태 칸: 덮어쓰기 vs 쌓기 (Claude 없이, 터미널 실습)

import operator
from typing import Annotated, TypedDict
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    last_step: str                          # 덮어쓰기 칸
    log: Annotated[list, operator.add]      # 쌓기 칸

def step_a(state):
    return {"last_step": "A", "log": ["A 실행"]}

def step_b(state):
    return {"last_step": "B", "log": ["B 실행"]}

def step_c(state):
    return {"last_step": "C", "log": ["C 실행"]}

builder = StateGraph(State)
builder.add_node("a", step_a)
builder.add_node("b", step_b)
builder.add_node("c", step_c)
builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("b", "c")
builder.add_edge("c", END)
graph = builder.compile()

result = graph.invoke({"last_step": "", "log": ["시작"]})
print("last_step:", result["last_step"])
print("log:", result["log"])
```

**실행**

```bash
python scripts/graph_reducer.py
```

**실행 결과**

```text
last_step: C
log: ['시작', 'A 실행', 'B 실행', 'C 실행']
```

| 칸          | 규칙                 | A, B, C가 차례로 돌려준 뒤                |
| ----------- | -------------------- | ----------------------------------------- |
| `last_step` | 덮어쓰기(기본)       | 마지막 `C`만 남음                         |
| `log`       | 쌓기(`operator.add`) | 처음 `시작`부터 A, B, C까지 **전부 남음** |

`log: Annotated[list, operator.add]`를 `log: list`로 바꾸면 `log`도 덮어써져서 `['C 실행']`만 남습니다. 노드가 `"log": ["A 실행"]`처럼 **리스트로 감싸서** 돌려주는 이유는 더하는 대상이 리스트이기 때문입니다.

#### 질문과 답변

**Q. `graph_reducer.py`를 이해하고 싶습니다.**

이 코드는 `graph_first.py`와 거의 같고, 달라진 것은 **칸에 붙인 규칙** 하나입니다. 메모판에 두 종류의 칸이 있다고 생각하세요.

| 칸          | 비유                           | 담당자가 새 내용을 가져오면 |
| ----------- | ------------------------------ | --------------------------- |
| `last_step` | "지금 누가 일하는 중" 한 줄 칸 | 지우고 새로 씀 (덮어쓰기)   |
| `log`       | 방문 기록 장부                 | 아래에 한 줄 더 적음 (쌓기) |

LangGraph 없이 같은 일을 하면 이렇습니다. (읽기용 비유 코드)

```python
state = {"last_step": "", "log": ["시작"]}

def apply(state, result):
    if "last_step" in result:
        state["last_step"] = result["last_step"]         # 덮어쓰기
    if "log" in result:
        state["log"] = state["log"] + result["log"]      # 이어 붙이기

apply(state, {"last_step": "A", "log": ["A 실행"]})
apply(state, {"last_step": "B", "log": ["B 실행"]})
apply(state, {"last_step": "C", "log": ["C 실행"]})
```

```text
{'last_step': 'A', 'log': ['시작', 'A 실행']}
{'last_step': 'B', 'log': ['시작', 'A 실행', 'B 실행']}
{'last_step': 'C', 'log': ['시작', 'A 실행', 'B 실행', 'C 실행']}
```

이 `apply` 함수가 하는 일을 LangGraph에서는 **칸에 붙인 규칙**이 대신 합니다. `if`를 직접 쓰는 대신 칸을 선언할 때 한 번만 적는 것입니다.

핵심 줄은 이것입니다.

```python
log: Annotated[list, operator.add]
```

| 앞                       | 뒤                             |
| ------------------------ | ------------------------------ |
| `list`                   | `operator.add`                 |
| 칸에 **무엇이** 들어가나 | 새 값이 오면 **어떻게** 합치나 |

`operator.add`는 `+`를 함수로 만든 것입니다. `operator.add(["시작"], ["A 실행"])`는 `["시작", "A 실행"]`이 됩니다. 규칙을 붙이지 않은 칸(`last_step: str`)은 기본 규칙인 덮어쓰기입니다. 노드 함수는 어느 칸이 덮어쓰기인지 쌓기인지 **전혀 모릅니다.** 값만 돌려주고, 합치는 방법은 메모판(State)의 규칙이 정합니다.

한 단계씩 추적하면 이렇습니다.

| 순서      | 담당자가 돌려준 값                   | `last_step` | `log`                                 |
| --------- | ------------------------------------ | ----------- | ------------------------------------- |
| 처음      | (invoke에 넣은 값)                   | `""`        | `['시작']`                            |
| a 실행 후 | `{"last_step":"A","log":["A 실행"]}` | `A`         | `['시작','A 실행']`                   |
| b 실행 후 | `{"last_step":"B","log":["B 실행"]}` | `B`         | `['시작','A 실행','B 실행']`          |
| c 실행 후 | `{"last_step":"C","log":["C 실행"]}` | `C`         | `['시작','A 실행','B 실행','C 실행']` |

---

### 실습 3. 노드 안에서 Claude 부르기: 요약 → 번역

```text
[출발] → summarize(요약) → translate(번역) → [도착]
```

- 노드 함수는 `state`만 받으므로, Claude 연결(`claude`)은 파일 위쪽에서 한 번 만들어 두고 함수 안에서 그 이름을 그대로 씁니다.
- `translate`는 `state["summary"]`를 읽습니다. 앞 노드가 메모판에 적어 둔 값을 **메모판을 통해** 받는 것입니다.
- `usage` 칸은 **쌓기** 규칙이라 두 노드의 토큰 기록이 모두 남습니다.
- 이 파일은 `chatbot.py`를 가져오므로 `python -m scripts.graph_claude`로 실행합니다.

**파일 만들기: `scripts/graph_claude.py`**

```python
# LangGraph 워크플로: 요약 -> 번역 (노드 안에서 Claude를 부릅니다)
# 실행: python -m scripts.graph_claude

import operator
import tomllib
from typing import Annotated, TypedDict

import anthropic
from langgraph.graph import END, START, StateGraph

from chatbot import ask_claude

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

claude = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

SUMMARY_PROMPT = "다음 글을 한국어 한두 문장으로 요약합니다. 요약문만 출력합니다."
TRANSLATE_PROMPT = "다음 한국어 글을 자연스러운 영어로 번역합니다. 번역문만 출력합니다."


class State(TypedDict):
    text: str                             # 처음 글 (덮어쓰기)
    summary: str                          # 요약 (덮어쓰기)
    english: str                          # 영어 번역 (덮어쓰기)
    usage: Annotated[list, operator.add]  # 토큰 기록 (쌓기)


def summarize(state):
    print(" [노드 summarize] 받은 글 글자 수:", len(state["text"]))
    messages = [{"role": "user", "content": state["text"]}]
    answer, tokens_in, tokens_out = ask_claude(claude, messages, SUMMARY_PROMPT)
    record = {"node": "summarize", "input": tokens_in, "output": tokens_out}
    return {"summary": answer, "usage": [record]}


def translate(state):
    print(" [노드 translate] 받은 요약:", state["summary"])
    messages = [{"role": "user", "content": state["summary"]}]
    answer, tokens_in, tokens_out = ask_claude(claude, messages, TRANSLATE_PROMPT)
    record = {"node": "translate", "input": tokens_in, "output": tokens_out}
    return {"english": answer, "usage": [record]}


builder = StateGraph(State)
builder.add_node("summarize", summarize)
builder.add_node("translate", translate)
builder.add_edge(START, "summarize")
builder.add_edge("summarize", "translate")
builder.add_edge("translate", END)
graph = builder.compile()

SAMPLE_TEXT = (
    "그린몰은 주문 후 평일 기준 2~3일 안에 상품을 배송합니다. "
    "결제가 끝난 주문은 상품 준비 단계로 넘어가며, 이 단계에서는 주문을 취소할 수 있습니다. "
    "배송이 시작된 뒤에는 취소할 수 없고, 상품을 받은 날부터 7일 안에 교환이나 반품을 신청할 수 있습니다."
)

result = graph.invoke({"text": SAMPLE_TEXT, "summary": "", "english": "", "usage": []})

print("\n요약:", result["summary"])
print("영어:", result["english"])
print("\n토큰 기록:")
for record in result["usage"]:
    print(" ", record)
total_in = sum(record["input"] for record in result["usage"])
total_out = sum(record["output"] for record in result["usage"])
print(f"합계: 입력 {total_in}, 출력 {total_out}")
```

**실행**

```bash
python -m scripts.graph_claude
```

**실행 결과**

```text
 [노드 summarize] 받은 글 글자 수: 145
 [노드 translate] 받은 요약: 그린몰은 주문 후 평일 기준 2~3일 내에 배송하며, 상품 준비 단계에서는 취소가 가능하지만 배송이 시작되면 취소할 수 없습니다. 상품 수령일로부터 7일 이내에 교환이나 반품을 신청할 수 있습니다.

요약: 그린몰은 주문 후 평일 기준 2~3일 내에 배송하며, 상품 준비 단계에서는 취소가 가능하지만 배송이 시작되면 취소할 수 없습니다. 상품 수령일로부터 7일 이내에 교환이나 반품을 신청할 수 있습니다.
영어: Greenmall ships within 2–3 business days after your order is placed. You can cancel your order while the item is being prepared, but once shipping has begun, it can no longer be cancelled. Exchanges and returns can be requested within 7 days of receiving the item.

토큰 기록:
  {'node': 'summarize', 'input': 195, 'output': 113}
  {'node': 'translate', 'input': 158, 'output': 84}
합계: 입력 353, 출력 197
```

확인할 점은 세 가지였습니다. `[노드 translate] 받은 요약`과 `요약:` 줄의 글이 같은 것(앞 노드의 결과가 넘어옴), 토큰 기록이 두 줄 남은 것(쌓기), 합계가 두 줄의 합(195+158=353, 113+84=197)과 맞는 것입니다. 단계를 나누면 Claude를 두 번 부르므로 한 번에 처리할 때보다 **토큰이 더 듭니다.** 이 비용은 45단계(평가)에서 다시 다룹니다. 실제로 나온 Claude의 요약과 번역 문장은 호출할 때마다 조금씩 달라질 수 있습니다.

---

### 실습 4. RAG 흐름을 그래프로 바꾸기

38단계의 `answer_with_sources`가 한 함수 안에서 하던 일을 노드 네 개로 나눕니다.

```mermaid
graph TD
    S([START]) --> search
    search --> check_score
    check_score --> answer
    answer --> add_sources
    add_sources --> E([END])
```

| 노드          | 하는 일                                                | 쓰는 칸                           |
| ------------- | ------------------------------------------------------ | --------------------------------- |
| `search`      | 질문을 벡터로 바꿔 검색. 결과가 없으면 `no_data`       | `rows` (필요하면 `result`)        |
| `check_score` | 1등 점수가 0.60 미만이면 `low_score`                   | `result`                          |
| `answer`      | Claude 호출. 오류면 `error`, 자료에 없으면 `not_found` | `doc_answer`, 토큰, 또는 `result` |
| `add_sources` | 출처를 붙여 `ok` 결과를 완성                           | `result`                          |

- 노드가 `gemini`, `supabase`, `doc_llm`을 쓸 수 있도록 **함수 안에 노드를 만들었습니다** (`build_rag_graph`). 함수 안에서 만든 함수는 바깥 함수가 받은 값을 그대로 볼 수 있습니다.
- 이 단계는 화살표를 **직선**으로만 이었습니다. 그래서 `result`가 이미 정해졌으면 뒤 노드가 `{}`(바꿀 칸 없음)를 돌려주며 **스스로 건너뜁니다.** 갈림길 화살표는 41단계에서 배웁니다.

**파일 만들기: `scripts/graph_rag.py`**

```python
# RAG 흐름을 LangGraph로: 검색 -> 점수 확인 -> 답변 -> 출처 (직선 연결)
# 실행: python -m scripts.graph_rag

import getpass
import tomllib
from typing import Any, TypedDict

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


def build_rag_graph(gemini, supabase, doc_llm):
    # 노드들을 이 함수 안에 만들어서, 바깥 인자(gemini, supabase, doc_llm)를 그대로 씁니다.

    def search(state):
        query_vector = embed_texts(gemini, [state["question"]], "RETRIEVAL_QUERY")[0]
        rows = search_chunks(supabase, query_vector, RAG_TOP_K)
        print(f" [노드 search] 찾은 조각: {len(rows)}개")
        if not rows:
            return {"rows": rows, "result": make_rag_result(MSG_NO_DATA, [], "no_data")}
        return {"rows": rows}

    def check_score(state):
        if state["result"] is not None:
            print(" [노드 check_score] 건너뜀 (이미 결과가 정해졌어요)")
            return {}
        top = state["rows"][0]["similarity"]
        print(f" [노드 check_score] 1등 점수: {top:.3f}")
        if top < MIN_TOP_SIMILARITY:
            return {"result": make_rag_result(MSG_LOW_SCORE, [], "low_score")}
        return {}

    def answer(state):
        if state["result"] is not None:
            print(" [노드 answer] 건너뜀 (이미 결과가 정해졌어요)")
            return {}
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
        if state["result"] is not None:
            print(" [노드 add_sources] 건너뜀 (이미 결과가 정해졌어요)")
            return {}
        picked = pick_source_rows(state["doc_answer"], state["rows"])
        print(f" [노드 add_sources] 출처 {len(picked)}개 붙임")
        result = make_rag_result(
            state["doc_answer"].answer, picked, "ok", state["in_tokens"], state["out_tokens"]
        )
        return {"result": result}

    builder = StateGraph(State)
    builder.add_node("search", search)
    builder.add_node("check_score", check_score)
    builder.add_node("answer", answer)
    builder.add_node("add_sources", add_sources)
    builder.add_edge(START, "search")
    builder.add_edge("search", "check_score")
    builder.add_edge("check_score", "answer")
    builder.add_edge("answer", "add_sources")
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


def show(question, result):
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
graph = build_rag_graph(gemini, supabase, doc_llm)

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
        show(question, ask_graph(graph, question))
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
python -m scripts.graph_rag
```

**실행 결과** (이메일은 테스트 계정, 비밀번호는 입력해도 화면에 보이지 않는 것이 정상)

```text
[로그인 전]
 [노드 search] 찾은 조각: 0개
 [노드 check_score] 건너뜀 (이미 결과가 정해졌어요)
 [노드 answer] 건너뜀 (이미 결과가 정해졌어요)
 [노드 add_sources] 건너뜀 (이미 결과가 정해졌어요)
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
[답변] 제주도는 기본 배송비 3,000원에 2,000원이 더 붙어 총 5,000원입니다. 다만 30,000원 이상 구매하면 기본 배송비가 무료여서, 제주 추가 배송비 2,000원이 별도로 붙는지는 자료에 없어서 알 수 없어요.
출처: docs/shop_guide.txt #2
(토큰: 입력 1418, 출력 189)

질문: 주차장은 있나요?
 [노드 search] 찾은 조각: 3개
 [노드 check_score] 1등 점수: 0.619
 [노드 answer] Claude 호출 완료
 [노드 add_sources] 건너뜀 (이미 결과가 정해졌어요)
[상태] not_found
[답변] 자료에 없어서 알 수 없어요.
(토큰: 입력 1398, 출력 91)

질문: 오늘 서울 날씨는 어때요?
 [노드 search] 찾은 조각: 3개
 [노드 check_score] 1등 점수: 0.569
 [노드 answer] 건너뜀 (이미 결과가 정해졌어요)
 [노드 add_sources] 건너뜀 (이미 결과가 정해졌어요)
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
        answer --> add_sources;
        check_score --> answer;
        search --> check_score;
        add_sources --> __end__;
        classDef default fill:#f2f0ff,line-height:1.2
        classDef first fill-opacity:0
        classDef last fill:#bfb6fc
```

결과를 읽는 법은 다음과 같습니다.

| 질문        | 결과                  | 노드 줄                                               |
| ----------- | --------------------- | ----------------------------------------------------- |
| (로그인 전) | `no_data`             | `search` 뒤 세 노드 모두 건너뜀                       |
| 교환        | `ok` + 출처           | 네 노드 모두 실행                                     |
| 주차장      | `not_found`           | `add_sources`만 건너뜀                                |
| 날씨        | `low_score`, 토큰 0/0 | `answer`, `add_sources` 건너뜀 (Claude를 부르지 않음) |

- **주차장 질문**은 1등 점수가 0.619로 기준 0.60을 **넘어서** Claude까지 갔고, Claude가 `found=False`로 답해 `not_found`가 되었습니다. 38단계에서 측정한 "자료에 답이 없는 질문의 1등 점수 범위 0.569~0.682"에 들어가는 값입니다. 0.60 기준은 **느슨한 바닥선**이고, 걸러 내는 것은 Claude의 `found`입니다.
- **제주도 질문**은 38단계 반복 시험에서는 `not_found`였지만 이번에는 `ok`로 나왔고, 앞부분에서 "총 5,000원"이라고 계산해 말하면서 뒷부분에서는 "자료에 없어서 알 수 없어요"라고 말해 두 문장이 서로 반쯤 어긋납니다. Claude는 같은 입력에도 매번 똑같이 답하지는 않습니다. 상태와 출처가 붙었다고 해서 답이 항상 옳다는 보증은 아니므로, 이 한계는 45단계(평가)에서 반복 측정으로 다룹니다.

---

### 실습 5. `chatbot.py`로 옮기고 기존 함수와 비교하기

**1) `chatbot.py` 맨 위 import 고치기**

15번째 줄 `from typing import Literal`을 아래처럼 고치고, 바로 아래에 한 줄을 추가합니다.

```python
from typing import Any, Literal, TypedDict
from langgraph.graph import END, START, StateGraph
```

**2) `chatbot.py` 맨 끝에 붙이기**

파일의 마지막 줄 끝에 줄바꿈이 없었으므로, `Ctrl + End` → **Enter 두 번** → 붙여넣기 순서로 합니다. 노드 안의 `print`는 뺐습니다. 라이브러리 함수가 화면에 마음대로 글을 찍으면 안 되기 때문입니다.

```python


class RagState(TypedDict):
    question: str      # 사용자 질문
    rows: list         # 검색된 조각들
    doc_answer: Any    # Claude가 만든 구조화 답변 (없으면 None)
    in_tokens: int     # 입력 토큰
    out_tokens: int    # 출력 토큰
    result: Any        # 최종 결과 딕셔너리 (아직 없으면 None)


def build_rag_graph(gemini, supabase, doc_llm, top_k=RAG_TOP_K):
    # RAG 흐름(검색 -> 점수 확인 -> 답변 -> 출처)을 그래프로 만듭니다.
    # 노드를 이 함수 안에 만들어서 바깥 인자(gemini, supabase, doc_llm)를 그대로 씁니다.
    # result가 정해지면 뒤 노드는 건너뜁니다. (직선 연결이라서 41단계에서 화살표로 바꿉니다.)

    def search(state):
        query_vector = embed_texts(gemini, [state["question"]], "RETRIEVAL_QUERY")[0]
        rows = search_chunks(supabase, query_vector, top_k)
        if not rows:
            return {"rows": rows, "result": make_rag_result(MSG_NO_DATA, [], "no_data")}
        return {"rows": rows}

    def check_score(state):
        if state["result"] is not None:
            return {}
        if state["rows"][0]["similarity"] < MIN_TOP_SIMILARITY:
            return {"result": make_rag_result(MSG_LOW_SCORE, [], "low_score")}
        return {}

    def answer(state):
        if state["result"] is not None:
            return {}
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
        if state["result"] is not None:
            return {}
        picked = pick_source_rows(state["doc_answer"], state["rows"])
        result = make_rag_result(
            state["doc_answer"].answer, picked, "ok", state["in_tokens"], state["out_tokens"]
        )
        return {"result": result}

    builder = StateGraph(RagState)
    builder.add_node("search", search)
    builder.add_node("check_score", check_score)
    builder.add_node("answer", answer)
    builder.add_node("add_sources", add_sources)
    builder.add_edge(START, "search")
    builder.add_edge("search", "check_score")
    builder.add_edge("check_score", "answer")
    builder.add_edge("answer", "add_sources")
    builder.add_edge("add_sources", END)
    return builder.compile()


def answer_with_graph(graph, question):
    # build_rag_graph로 만든 그래프에 질문을 넣고 결과를 받습니다.
    # (돌려주는 값: answer_with_sources와 같은 make_rag_result의 딕셔너리)
    start = {
        "question": question,
        "rows": [],
        "doc_answer": None,
        "in_tokens": 0,
        "out_tokens": 0,
        "result": None,
    }
    return graph.invoke(start)["result"]
```

**3) 가져오기와 기존 기능 확인**

```bash
python -c "from chatbot import build_rag_graph, answer_with_graph; print('가져오기 성공')"
grep -nE "RagState|build_rag_graph|answer_with_graph|^from typing|^from langgraph" chatbot.py
python -m scripts.source_fake_test
python -m scripts.tool_safety_test
```

```text
가져오기 성공
15:from typing import Any, Literal, TypedDict
16:from langgraph.graph import END, START, StateGraph
844:class RagState(TypedDict):
853:def build_rag_graph(gemini, supabase, doc_llm, top_k=RAG_TOP_K):
895:    builder = StateGraph(RagState)
908:def answer_with_graph(graph, question):
909:    # build_rag_graph로 만든 그래프에 질문을 넣고 결과를 받습니다.
```

(`source_fake_test`와 `tool_safety_test`의 출력은 실습 1의 4)와 같았습니다.)

**4) 그래프 방식과 기존 방식 비교: `scripts/graph_rag_test.py`**

Claude가 매번 다르게 답할 수 있는 질문은 합격 여부를 매기지 않고(참고용), 결과가 고정되는 질문만 **상태가 같은지** 엄격하게 비교합니다.

```python
# 그래프 버전과 기존 함수(answer_with_sources) 비교하기 (터미널 실습)
# 실행: python -m scripts.graph_rag_test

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
    create_gemini_client,
    format_sources,
    make_doc_llm,
)

# (질문, 엄격 비교 여부). 엄격 비교는 두 방식의 상태가 같아야 통과입니다.
# 엄격하지 않은 질문은 Claude가 매번 다르게 답할 수 있어서 결과만 보여 줍니다.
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
graph = build_rag_graph(gemini, supabase, doc_llm)

try:
    print("[1] 로그인 전: 둘 다 no_data여야 합니다")
    old = answer_with_sources(gemini, supabase, doc_llm, "환불은 며칠 안에 되나요?")
    new = answer_with_graph(graph, "환불은 며칠 안에 되나요?")
    print(f" 기존: {old['status']} / 그래프: {new['status']}")
    passed = 1 if (old["status"] == "no_data" and new["status"] == "no_data") else 0
    total = 1

    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    print("\n[2] 로그인 후: 질문마다 두 방식을 비교")
    for question, strict in CASES:
        old = answer_with_sources(gemini, supabase, doc_llm, question)
        new = answer_with_graph(graph, question)
        old_sources = format_sources(old["sources"]) or "(없음)"
        new_sources = format_sources(new["sources"]) or "(없음)"
        print(f"\n질문: {question}")
        print(f" 기존:   {old['status']} / 출처 {old_sources} / 토큰 {old['input_tokens']}, {old['output_tokens']}")
        print(f" 그래프: {new['status']} / 출처 {new_sources} / 토큰 {new['input_tokens']}, {new['output_tokens']}")
        if strict:
            total += 1
            if old["status"] == new["status"]:
                passed += 1
                print(" 판정: 통과 (상태 같음)")
            else:
                print(" 판정: 실패 (상태 다름)")
        else:
            print(" 판정: 참고용 (Claude 답이 매번 다를 수 있어 합격 여부를 매기지 않아요)")

    print(f"\n엄격 비교 통과: {passed}/{total}")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)
```

```bash
python -m scripts.graph_rag_test
```

**실행 결과**

```text
[1] 로그인 전: 둘 다 no_data여야 합니다
 기존: no_data / 그래프: no_data
이메일: (테스트 계정 이메일)
비밀번호:

[2] 로그인 후: 질문마다 두 방식을 비교

질문: 오늘 서울 날씨는 어때요?
 기존:   low_score / 출처 (없음) / 토큰 0, 0
 그래프: low_score / 출처 (없음) / 토큰 0, 0
 판정: 통과 (상태 같음)

질문: 교환은 어떤 경우에 되나요?
 기존:   ok / 출처 출처: docs/shop_guide.txt #3 / 토큰 1474, 186
 그래프: ok / 출처 출처: docs/shop_guide.txt #3 / 토큰 1474, 184
 판정: 통과 (상태 같음)

질문: 주차장은 있나요?
 기존:   not_found / 출처 (없음) / 토큰 1398, 91
 그래프: not_found / 출처 (없음) / 토큰 1398, 91
 판정: 참고용 (Claude 답이 매번 다를 수 있어 합격 여부를 매기지 않아요)

질문: 제주도는 배송비가 얼마인가요?
 기존:   ok / 출처 출처: docs/shop_guide.txt #2 / 토큰 1418, 174
 그래프: ok / 출처 출처: docs/shop_guide.txt #2 / 토큰 1418, 213
 판정: 참고용 (Claude 답이 매번 다를 수 있어 합격 여부를 매기지 않아요)

엄격 비교 통과: 3/3
```

- **입력 토큰**이 네 질문 모두 똑같습니다(1474 / 1398 / 1418). 두 방식이 Claude에게 같은 내용을 보냈다는 뜻입니다.
- **출력 토큰**은 조금씩 다릅니다(186 vs 184, 174 vs 213). 같은 입력에도 Claude가 문장을 매번 조금 다르게 쓰기 때문이고, 그래프의 문제가 아닙니다.
- 출력의 `출처 출처: ...`는 `format_sources`가 이미 `출처:`를 붙여 주는데 시험 스크립트가 `출처`를 한 번 더 붙인 것입니다. 시험 출력 모양만 어색할 뿐 동작과는 무관합니다.

---

### 자주 발생하는 오류

| 증상                                                            | 원인                                                                           | 해결                                                             |
| --------------------------------------------------------------- | ------------------------------------------------------------------------------ | ---------------------------------------------------------------- |
| `AttributeError: 'StateGraph' object has no attribute 'invoke'` | `compile()`을 하지 않고 `builder.invoke(...)`를 부름                           | `graph = builder.compile()`로 만든 `graph`에서 `invoke`를 부른다 |
| `TypeError: can only concatenate list (not "str") to list`      | 쌓기 칸(`Annotated[list, operator.add]`)에 리스트가 아닌 글자를 돌려줌         | `"log": ["A 실행"]`처럼 **리스트로 감싸서** 돌려준다             |
| `KeyError: 'result'` 같은 칸 이름 오류                          | 노드가 메모판에 없는 칸을 읽음 (`State`에 없거나 `invoke`에 처음 값을 안 넣음) | `State`에 칸을 선언하고, 노드가 읽는 칸은 처음 값을 넣어 준다    |
| `ValueError: Found edge ending at unknown node ...`             | `add_edge`에 등록하지 않은 노드 이름을 적음                                    | `add_node`의 이름표와 `add_edge`의 이름을 똑같이 맞춘다          |
| `ImportError` (`draw_ascii()` 호출 시)                          | `draw_ascii()`는 `grandalf` 패키지가 필요함                                    | 이 교재는 `draw_mermaid()`만 사용한다                            |
| `ModuleNotFoundError: No module named 'chatbot'`                | `chatbot.py`를 가져오는 파일을 `python scripts/파일.py`로 실행함               | `python -m scripts.파일이름`으로 실행한다                        |
| `requirements.txt`의 마지막 두 줄이 한 줄로 붙음                | 마지막 줄 끝에 줄바꿈이 없었음                                                 | 파일 끝에서 Enter를 먼저 누른 뒤 새 줄을 입력한다                |
| 붙여 넣은 코드가 `chatbot.py`의 마지막 줄과 한 줄로 붙음        | 마지막 줄 끝에 줄바꿈이 없었음                                                 | `Ctrl + End` 후 Enter를 두 번 누르고 붙여 넣는다                 |

(앞의 여섯 오류는 샌드박스에서 일부러 일으켜 오류 메시지를 확인했습니다. 마지막 두 줄바꿈 함정은 이 단계의 실습 중 실제로 확인한 점검 사항입니다.)

---

### 확인 문제

**1.** LangGraph에서 **State**는 무엇인가요?

<details>
<summary>정답 보기</summary>

모든 노드가 같이 보는 **공유 메모판**입니다. 딕셔너리처럼 칸 이름과 값으로 이루어져 있고, `TypedDict`로 어떤 칸이 있는지 설계합니다.

</details>

**2.** 노드 함수가 `{"length": 11}`만 돌려주면 State의 `text` 칸은 어떻게 되나요?

<details>
<summary>정답 보기</summary>

**그대로 남습니다.** 노드는 바꿀 칸만 돌려주고, 돌려주지 않은 칸은 건드리지 않습니다. 돌려준 칸은 칸에 규칙이 없으면 새 값으로 덮어씁니다.

</details>

**3.** `log: Annotated[list, operator.add]`는 어떤 규칙인가요? 노드는 왜 `["A 실행"]`처럼 리스트로 감싸 돌려줘야 하나요?

<details>
<summary>정답 보기</summary>

새 값이 오면 **덮어쓰지 않고 기존 값에 더하는(이어 붙이는)** 규칙입니다. 더하는 대상이 리스트라서, 돌려주는 값도 리스트여야 합니다. 글자(`"A 실행"`)를 돌려주면 `TypeError: can only concatenate list (not "str") to list`가 납니다.

</details>

**4.** `compile()`을 하지 않고 `builder.invoke(...)`를 부르면 어떻게 되나요?

<details>
<summary>정답 보기</summary>

`AttributeError: 'StateGraph' object has no attribute 'invoke'` 오류가 납니다. `invoke`는 `compile()`로 만든 그래프에 있는 기능입니다.

</details>

**5.** Workflow와 Agent는 어떻게 다른가요?

<details>
<summary>정답 보기</summary>

Workflow는 실행 순서를 **우리 코드가 미리 정해 둔** 흐름이고, Agent는 **LLM이 스스로 다음 단계와 도구 사용을 고르는** 흐름입니다. 이 단계의 그래프는 모두 Workflow이고, Agent는 42단계에서 만듭니다.

</details>

**6.** "주차장은 있나요?"가 `low_score`가 아니라 `not_found`가 된 이유는 무엇인가요?

<details>
<summary>정답 보기</summary>

1등 점수가 0.619로 기준 0.60을 **넘었기 때문에** Claude까지 갔고, Claude가 자료에 답이 없다고(`found=False`) 판단해 `not_found`가 되었습니다. 점수 기준은 느슨한 바닥선일 뿐이며, 자료에 답이 있는 질문과 없는 질문의 점수 범위가 겹치므로 최종 판단은 Claude의 `found`가 맡습니다.

</details>

---

### 핵심 정리

- Workflow는 **순서를 우리 코드가 정한** 흐름이고, LangGraph는 State, Node, Edge로 그것을 만들고 실행해 준다.
- 노드는 **바꿀 칸만** 돌려준다. 칸의 기본 규칙은 덮어쓰기이고, `Annotated[list, operator.add]`를 붙이면 쌓는다.
- `compile()` 후에 `invoke()`로 실행한다. `graph.get_graph().draw_mermaid()`로 순서도 글을 뽑을 수 있다.
- 노드 안에서 Claude나 검색 같은 기존 함수를 그대로 불러도 된다. 앞 노드의 결과는 메모판을 통해 다음 노드로 넘어간다.
- 직선 연결에서는 "이미 끝났으면 건너뛰기"를 노드가 스스로 한다. 41단계에서 갈림길 화살표로 바뀐다.
- 그래프로 바꾼 뒤에도 기존 함수와 상태, 출처가 같은지 **비교 시험**으로 확인한다. Claude의 답 문장은 매번 달라질 수 있어 결과가 고정되는 부분을 엄격하게 비교한다.

### 참고 자료

- [LangGraph Graph API 개요 (State, Node, Edge, reducer, compile)](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [LangGraph: Workflows와 Agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents)
- [Python 문서: 내장 타입 (dict.update)](https://docs.python.org/3/library/stdtypes.html#dict.update)
