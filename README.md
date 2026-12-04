## 46. MCP: 도구를 서버로 분리해서 Agent에 연결하기

> 브랜치: `46` · 이 단계에서 만든 파일: `scripts/shop_tools_server.py`, `scripts/mcp_list.py`, `scripts/mcp_agent.py`, `scripts/mcp_compare.py`, `chatbot.py`(`build_tool_agent`에 `use_async` 인자, `catch_tool_errors_async` 추가), `requirements.txt`(`langchain` → `langchain[mcp]`)

### 이 단계의 목표

- **MCP**(도구를 공통 규격으로 서버에 두고 가져다 쓰는 방식)가 무엇인지 이해하고, 내 컴퓨터 안에서 도는 **작은 MCP 서버를 직접 만든다.**
- 서버에 연결해 도구 목록을 받고, 도구 하나를 직접 불러 본다. 이 과정에서 `async`/`await`를 처음 쓴다.
- 서버에서 받은 도구를 **직접 만든 도구와 함께** Agent에 연결해 진짜 Claude로 실행한다.
- 직접 만든 도구와 MCP 도구를 같은 질문으로 비교해서, 정확도·비용·오류 처리가 어떻게 다른지 본다.

### 핵심 개념

| 낱말                         | 한마디로                                                                                                                   | 이 단계의 예                                       |
| ---------------------------- | -------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| MCP (Model Context Protocol) | AI가 도구를 쓰는 방법을 정해 둔 **공통 규칙**. 비유하면 도구의 USB 규격                                                    | 도구를 서버로 분리                                 |
| MCP 서버                     | 도구를 제공하는 쪽 프로그램                                                                                                | `scripts/shop_tools_server.py`                     |
| MCP 어댑터(클라이언트)       | 서버에 연결해서 도구 목록을 받아 LangChain 도구로 바꿔 주는 쪽                                                             | `MCPAdapter`                                       |
| FastMCP                      | 파이썬으로 MCP 서버를 쉽게 만들어 주는 도구                                                                                | `FastMCP("shop-tools")`                            |
| `@mcp.tool`                  | 함수를 MCP 도구로 등록하는 표시(데코레이터). 함수 설명과 자료형이 Claude가 읽는 설명서가 된다                              | `multiply`, `add` 등                               |
| stdio                        | 서버와 어댑터가 **글자 통로(표준 입출력)**로 대화하는 방식. 스크립트 경로를 주면 자식 프로세스로 켜서 이 방식으로 연결한다 | `MCPAdapter(Path("scripts/shop_tools_server.py"))` |
| 비동기 `async`/`await`       | 답을 기다리는 일이 들어 있는 코드를 쓰는 문법                                                                              | `await adapter.list_tools()`                       |
| 내용 조각 목록               | MCP 도구가 돌려주는 결과의 모양. 글자도 `[{'type': 'text', 'text': '391', ...}]`처럼 조각으로 온다                         | `result[0]["text"]`                                |

LangChain 문서는 LangChain **1.4.0 이상**에서 `pip install "langchain[mcp]"`로 MCP 기능(`langchain.mcp`, FastMCP 포함)을 설치하며, 이 기능이 **베타**라고 설명합니다. 연결 대상은 스크립트 경로(자식 프로세스, stdio), HTTP/HTTPS 주소(Streamable HTTP), 프로그램 안의 `FastMCP` 객체(시험용)이고, 사용은 `async with MCPAdapter(...)`로 연결해 `await adapter.list_tools()`로 도구를 받아 `create_agent`에 넘기는 모양이라고 합니다([문서](https://docs.langchain.com/oss/python/langchain/mcp)). 이 단계에서는 **스크립트 경로(stdio)** 방식만 썼습니다.

#### 질문과 답변

**Q. MCP가 뭐야?**

**MCP는 "도구의 USB 규격"입니다.** 마우스, 키보드, USB 메모리를 같은 USB 규격으로 꽂을 수 있듯이, AI가 날씨 조회, 파일 읽기, 계산 같은 도구를 쓸 때 도구마다 연결 코드를 따로 짜지 않고 **공통 규칙**으로 연결하게 해 줍니다.

- **지금까지**: `multiply`, `add` 같은 도구를 `chatbot.py` 안에 직접 만들어 Agent에게 줬습니다. 도구와 Agent가 한 몸입니다.
- **MCP**: 도구를 따로 파일(서버)에 두고, Agent가 거기에 연결해 "어떤 도구가 있어요?" 하고 물어서 받아 씁니다.

|                        | 지금까지                    | MCP                       |
| ---------------------- | --------------------------- | ------------------------- |
| 도구 위치              | `chatbot.py` 안             | 별도 서버                 |
| 다른 프로그램과 공유   | 코드 복사                   | 같은 서버에 연결          |
| Agent가 도구를 얻는 법 | 코드에서 리스트에 직접 넣음 | 서버에 물어서 목록을 받음 |

장점은 도구를 한 번 만들면 다른 프로그램도 같은 서버에 연결해 쓸 수 있다는 것이고, 단점은 서버라는 부품이 하나 더 생겨 구조가 복잡해진다는 것입니다. 도구가 몇 개 안 되는 규모에서는 직접 만드는 쪽이 더 단순합니다. 그리고 서버는 내 컴퓨터에서 실행되는 프로그램이라서, **모르는 사람이 만든 서버를 연결하면 그 코드가 내 컴퓨터에서 실행됩니다.** 이 단계는 직접 만든 서버만 연결했습니다.

**Q. 남은 과정은?**

46단계(MCP)의 마무리(README, 점검, 커밋, 푸시) 다음으로 **5개 브랜치**가 남아 있습니다.

| 브랜치 | 내용                                   |
| ------ | -------------------------------------- |
| 47     | 최종 프로젝트 기획                     |
| 48     | 구현 I                                 |
| 49     | 구현 II                                |
| 50     | 리뷰와 데모 준비                       |
| 51     | 배포(Streamlit Community Cloud)와 데모 |

배포 전(51)에 정해야 할 일도 남아 있습니다.

- 학생들에게 API 키(Anthropic, Gemini, Supabase, LangSmith)를 어떻게 나눠 줄지
- 실제 서비스 전에 Supabase의 "Confirm email" 설정을 다시 켤지
- 배포한 앱에서 LangSmith 추적을 켤지(켠다면 질문과 답이 서버에 저장되므로 숨기기 필요)

---

### 실습 1. 설치와 확인

`langchain[mcp]`는 이미 설치된 `langchain`에 MCP용 부품(FastMCP)을 더하는 것입니다. 대괄호 안의 `mcp`는 "MCP용 부품도 같이"라는 표시이고, 따옴표는 터미널이 대괄호를 특별하게 읽지 않게 하려는 것입니다. 이 단계에서 **새로 설치한 것은 이 패키지 하나**입니다(외부 서비스 가입은 없음).

```bash
pip install "langchain[mcp]"
```

```bash
python -W ignore -c "import langchain, fastmcp; from langchain.mcp import MCPAdapter; print('langchain', langchain.__version__, '/ fastmcp', fastmcp.__version__)"
```

`requirements.txt`의 마지막 `langchain` 줄을 `langchain[mcp]`로 바꿨습니다(줄 수는 8줄 그대로).

```text
streamlit
anthropic
langchain-anthropic
supabase
langchain-text-splitters
google-genai
langgraph
langchain[mcp]
```

학생 PC의 설치·확인 출력은 이 기록에 남기지 못했습니다. 제 환경에서는 `langchain 1.5.2 / fastmcp 4.2.6`이었고, `langchain` 버전은 그대로, FastMCP와 그에 딸린 작은 패키지들이 새로 설치됐습니다. `langchain.mcp`를 가져올 때 "베타 기능이라 바뀔 수 있다"는 `LangChainBetaWarning` 경고가 나오는데 오류가 아닙니다.

### 실습 2. MCP 서버 만들기

`chatbot.py`에 있던 도구 중 `multiply`, `add`, `divide`, `count_chars` 네 개를 서버로 옮긴 모양입니다. `get_time`은 일부러 `chatbot.py`에 남겨서, 실습 4에서 "직접 만든 도구 + MCP 도구"를 함께 쓰게 했습니다.

- `FastMCP("shop-tools")`는 서버 객체를 만듭니다. 이름은 마음대로 정합니다.
- 함수 위의 `@mcp.tool`은 `@tool`과 같은 종류의 표시로, 함수를 MCP 도구로 등록합니다. 함수의 `"""설명"""`이 **도구 설명**, `a: int` 같은 자료형이 **입력 규격**이 되므로 자료형을 꼭 적습니다.
- `mcp.run(show_banner=False)`는 서버를 시작합니다. 기본 통신 방식이 stdio이고, `show_banner=False`는 시작할 때 나오는 큰 안내 상자를 끕니다.
- 이 파일을 우리가 직접 실행할 일은 없습니다. 실습 3에서 다른 프로그램이 이 파일을 자식 프로세스로 켜서 연결합니다.

**경로:** `scripts/shop_tools_server.py`

```python
# 계산 도구를 가진 MCP 서버 (내 컴퓨터 안에서만 실행됨)
# 이 파일을 직접 실행하지 않아도 됩니다. 다른 프로그램이 이 파일을 자식 프로세스로 실행해서 연결합니다.

from fastmcp import FastMCP

mcp = FastMCP("shop-tools")

@mcp.tool
def multiply(a: int, b: int) -> int:
    """두 수를 곱합니다."""
    return a * b

@mcp.tool
def add(a: int, b: int) -> int:
    """두 수를 더합니다."""
    return a + b

@mcp.tool
def divide(a: int, b: int) -> float:
    """나눕니다."""
    return a / b

@mcp.tool
def count_chars(text: str) -> int:
    """글자 수를 셉니다."""
    return len(text)

if __name__ == "__main__":
    mcp.run(show_banner=False)
```

서버를 켜지 않고 파일이 올바른지만 확인했습니다.

```bash
python -W ignore -c "import scripts.shop_tools_server as s; print(s.mcp.name)"
```

제 환경에서의 출력은 `shop-tools`였고, 학생 PC의 출력은 이 기록에 남기지 못했습니다(실습 3이 정상 실행된 것으로 서버 파일이 올바르다고 확인됨).

### 실습 3. 서버에 연결해 도구 목록 읽기 (`async`/`await`)

지금까지의 코드는 한 줄이 끝나야 다음 줄로 갔습니다. 서버와 대화하는 코드는 "답이 올 때까지 기다리는 시간"이 있어서, 이를 위한 문법이 따로 있습니다. 이 단계에서 외운 네 가지입니다.

| 문법                   | 뜻                                                                           |
| ---------------------- | ---------------------------------------------------------------------------- |
| `async def main():`    | 기다리는 일이 들어 있는 함수를 만든다는 표시                                 |
| `await ...`            | 이 일의 답이 올 때까지 여기서 기다린다. `async def` 함수 안에서만 쓸 수 있다 |
| `async with ... as x:` | 연결을 열고, 블록이 끝나면 자동으로 닫는다(`with open(...)`과 같은 모양)     |
| `asyncio.run(main())`  | `async def` 함수를 실행하는 시작 버튼. 프로그램 맨 바깥에서 한 번만 쓴다     |

`Path("...")`는 파일 경로를 나타내는 값이고, `[t for t in tools if t.name == "multiply"][0]`은 목록에서 이름이 `multiply`인 것을 골라 첫 번째를 꺼냅니다. Claude는 부르지 않으므로 비용이 없습니다.

**경로:** `scripts/mcp_list.py`

```python
# MCP 서버에 연결해서 도구 목록을 읽고, 도구 하나를 직접 불러 보기 (터미널 실습)
# 실행: python -m scripts.mcp_list

import asyncio
from pathlib import Path

from langchain.mcp import MCPAdapter

SERVER = Path("scripts/shop_tools_server.py")

async def main():
    # async with: 연결을 열고, 블록이 끝나면 자동으로 닫습니다(서버 프로세스도 같이 끝남).
    async with MCPAdapter(SERVER) as adapter:
        tools = await adapter.list_tools()  # await: 서버가 대답할 때까지 기다립니다.
        print(f"서버에서 받은 도구: {len(tools)}개")
        for t in tools:
            print(f" - {t.name}: {t.description} / 입력 {list(t.args)}")

        multiply = [t for t in tools if t.name == "multiply"][0]
        result = await multiply.ainvoke({"a": 17, "b": 23})
        print("multiply(17, 23) 결과 전체:", result)
        print("글자만 꺼내면:", result[0]["text"])

if __name__ == "__main__":
    asyncio.run(main())  # 비동기 함수 main()을 실행하는 시작 버튼입니다.
```

```bash
python -m scripts.mcp_list
```

**실제 출력** (윈도우)

```text
D:\green-education\ai-chatbot-python-education\scripts\mcp_list.py:7: LangChainBetaWarning: `langchain.mcp` is in beta. It is actively being worked on, so the API may change.
  from langchain.mcp import MCPAdapter
서버에서 받은 도구: 4개
 - multiply: 두 수를 곱합니다. / 입력 ['a', 'b']
 - add: 두 수를 더합니다. / 입력 ['a', 'b']
 - divide: 나눕니다. / 입력 ['a', 'b']
 - count_chars: 글자 수를 셉니다. / 입력 ['text']
multiply(17, 23) 결과 전체: [{'type': 'text', 'text': '391', 'id': 'lc_4ad40c81-41d4-4899-a0be-399685e41149'}]
글자만 꺼내면: 391
```

**읽은 것**

- 도구 설명과 입력 이름이 서버 파일에 쓴 그대로 넘어왔습니다. Agent는 이 정보를 보고 어떤 도구를 쓸지 고릅니다.
- 도구 결과는 `391` 한 글자가 아니라 **내용 조각 목록**입니다. MCP는 글자뿐 아니라 이미지 같은 것도 돌려줄 수 있어서 이런 모양을 씁니다. 글자만 필요하면 `result[0]["text"]`로 꺼냅니다.
- 제 환경에서는 서버가 켜질 때 `INFO Starting MCP server` 기록 줄이 나왔지만 학생 화면에는 없었습니다. 서버의 기록을 보여 주는 방식의 차이로 보이고 동작에는 영향이 없었습니다.

### 실습 4. Agent에 MCP 도구 연결하기

MCP 도구는 `await`로 실행되는 **비동기 도구**라서, Agent도 `agent.invoke(...)` 대신 `await agent.ainvoke(...)`로 실행해야 합니다. 그런데 우리 `catch_tool_errors`(도구 오류를 안내문으로 바꾸는 장치)는 동기 전용이라 그대로 쓰면 오류가 납니다(아래 오류 표). 그래서 `chatbot.py`에 **비동기 버전을 하나 더** 만들고, `build_tool_agent`에 `use_async` 스위치를 달았습니다. 기본값이 `False`라 기존 동작은 그대로입니다.

새로 나온 문법입니다.

- `async def` 함수에 `@wrap_tool_call`을 붙이면 비동기용 장치가 되고, 안에서 `await handler(request)`로 도구 실행을 기다립니다.
- `a if 조건 else b`는 조건이 참이면 `a`, 거짓이면 `b`를 고르는 한 줄 표현입니다.
- `isinstance(m, ToolMessage)`는 `m`이 도구 결과 메시지인지 묻습니다.
- `counter.reset()`은 `UsageCounter` 장부 숫자를 0으로 돌립니다.

`chatbot.py`의 `build_tool_agent` 최종 모양입니다(바뀐 곳은 `use_async=False`와 `catch_tool_errors_async if use_async else catch_tool_errors`).

```python
def build_tool_agent(llm, tool_list=None, system_prompt=AGENT_SYSTEM_PROMPT,
                     max_rounds=MAX_AGENT_ROUNDS, max_total_calls=MAX_AGENT_TOOL_CALLS, name=None, guard=False, use_async=False):
    # create_agent로 Agent를 만듭니다. 모델 호출 횟수와 도구 실행 횟수에 한도를 걸고, 도구 오류는 안내문으로 바꿉니다.
    if tool_list is None:
        tool_list = tools
    middleware = [
        ModelCallLimitMiddleware(run_limit=max_rounds, exit_behavior="end"),
        ToolCallLimitMiddleware(run_limit=max_total_calls, exit_behavior="end"),
        catch_tool_errors_async if use_async else catch_tool_errors,
    ]
    if guard:
        middleware = [phone_guard, block_false_save] + middleware
    return create_agent(model=llm, tools=tool_list, system_prompt=system_prompt, middleware=middleware, name=name)
```

`chatbot.py` 맨 끝에 추가한 함수입니다. 처음에는 `name=` 줄이 없었는데, 실습 5에서 버그로 드러나 추가했습니다.

```python
@wrap_tool_call
async def catch_tool_errors_async(request, handler):
    # catch_tool_errors의 비동기 버전입니다. await agent.ainvoke(...)로 실행할 때는 이쪽을 씁니다.
    try:
        return await handler(request)
    except Exception as e:
        return ToolMessage(
            content=f"도구를 실행하지 못했어요 ({type(e).__name__})",
            tool_call_id=request.tool_call["id"],
            name=request.tool_call["name"],
            status="error",
        )
```

**경로:** `scripts/mcp_agent.py` (서버 도구 4개 + 직접 만든 `get_time` 1개를 함께 줍니다)

```python
# MCP 서버의 도구를 Agent에 연결하고 진짜 Claude로 실행하기 (터미널 실습)
# 실행: python -m scripts.mcp_agent      (로그인 없음, Claude 호출 약 10번)

import asyncio
import time
import tomllib
from pathlib import Path

import anthropic
from langchain.mcp import MCPAdapter
from langchain_core.messages import HumanMessage, ToolMessage

from chatbot import build_tool_agent, get_message_text, get_time
from scripts.compare_single_team import UsageCounter, make_llm

SERVER = Path("scripts/shop_tools_server.py")

QUESTIONS = [
    "17 곱하기 23은 얼마야?",
    "지금 한국 시각이 몇 시야?",
    "'안녕하세요 반갑습니다'는 몇 글자야?",
    "17 곱하기 23을 계산하고, 그 결과에 100을 더해 줘.",
]

async def ask(agent, question):
    # 돌려주는 값: (최종 답, 쓴 도구 이름 목록)
    final = await agent.ainvoke({"messages": [HumanMessage(question)]}, config={"recursion_limit": 50})
    messages = final["messages"]
    used = [m.name for m in messages if isinstance(m, ToolMessage)]
    return get_message_text(messages[-1]), used

async def main():
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    counter = UsageCounter()
    llm = make_llm(secrets["ANTHROPIC_API_KEY"], counter)

    async with MCPAdapter(SERVER) as adapter:
        mcp_tools = await adapter.list_tools()
        mcp_names = [t.name for t in mcp_tools]
        # 서버에서 받은 도구 4개 + 직접 만든 도구(get_time) 1개를 함께 줍니다.
        agent = build_tool_agent(llm, tool_list=mcp_tools + [get_time], use_async=True)

        try:
            for question in QUESTIONS:
                counter.reset()
                start = time.time()
                answer, used = await ask(agent, question)
                sec = time.time() - start
                labels = [f"{name}({'MCP' if name in mcp_names else '직접'})" for name in used]
                print(f"\n질문: {question}")
                print(f"  답: {answer}")
                print(f"  쓴 도구: {', '.join(labels) if labels else '(없음)'}")
                print(f"  Claude {counter.calls}번 / 입력 {counter.in_tokens} / 출력 {counter.out_tokens} / {sec:.1f}초")
        except anthropic.APIError as e:
            print("Claude 호출 중 오류가 났어요:", e)

if __name__ == "__main__":
    asyncio.run(main())
```

```bash
python -m scripts.mcp_agent
```

**실제 출력** (윈도우)

```text
D:\green-education\ai-chatbot-python-education\scripts\mcp_agent.py:10: LangChainBetaWarning: `langchain.mcp` is in beta. It is actively being worked on, so the API may change.
  from langchain.mcp import MCPAdapter

질문: 17 곱하기 23은 얼마야?
  답: 17 곱하기 23은 391입니다.
  쓴 도구: multiply(MCP)
  Claude 2번 / 입력 1654 / 출력 85 / 1.6초

질문: 지금 한국 시각이 몇 시야?
  답: 지금 한국 시각은 2026년 12월 4일 오전 10시 59분입니다.
  쓴 도구: get_time(직접)
  Claude 2번 / 입력 1623 / 출력 60 / 1.2초

질문: '안녕하세요 반갑습니다'는 몇 글자야?
  답: '안녕하세요 반갑습니다'는 공백을 포함해서 11글자입니다.
  쓴 도구: count_chars(MCP)
  Claude 2번 / 입력 1664 / 출력 95 / 1.4초

질문: 17 곱하기 23을 계산하고, 그 결과에 100을 더해 줘.
  답: 17 곱하기 23은 391이고, 여기에 100을 더하면 **491**입니다.
  쓴 도구: multiply(MCP), add(MCP)
  Claude 3번 / 입력 2686 / 출력 193 / 1.9초
```

Agent는 MCP 도구와 직접 만든 도구를 구별 없이 골라 썼습니다. `(MCP)`/`(직접)` 표시는 우리 프로그램이 붙인 것이고 Claude는 구별하지 않습니다. 3번 질문의 정답은 공백을 포함해 11글자입니다(안녕하세요 5 + 공백 1 + 반갑습니다 5).

### 실습 5. 직접 만든 도구와 MCP 도구 비교하기

같은 질문 5개를 두 방식으로 풀게 합니다. 직접 만든 도구는 `chatbot.py`의 `tools` 5개, MCP는 서버 도구 4개 + `get_time`입니다. 5번째 질문 "10을 0으로 나누면?"은 일부러 **오류를 내는 질문**입니다. 새로 나온 문법은 `from ... import X as Y`(이름을 바꿔서 가져오기), `zip(a, b)`(두 목록을 짝지어 꺼내기), `all(조건 for ...)`(모두 참이어야 참)입니다.

**경로:** `scripts/mcp_compare.py`

```python
# 직접 만든 도구와 MCP 서버 도구를 같은 질문으로 비교하기 (터미널 실습)
# 실행: python -m scripts.mcp_compare      (로그인 없음, Claude 호출 약 25번)

import asyncio
import time
import tomllib

import anthropic
from langchain.mcp import MCPAdapter
from langchain_core.messages import HumanMessage, ToolMessage

from chatbot import build_tool_agent, get_message_text, get_time, tools
from scripts.compare_single_team import UsageCounter, make_llm
from scripts.mcp_agent import QUESTIONS as BASE_QUESTIONS, SERVER

# 마지막 질문은 일부러 오류가 나는 질문입니다. (0으로 나누기)
QUESTIONS = BASE_QUESTIONS + ["10을 0으로 나누면 얼마야?"]

# 질문마다 답에 들어 있어야 하는 글자 (빈 목록이면 채점하지 않고 눈으로 봅니다)
EXPECT = [["391"], ["2026"], ["11"], ["491"], []]

async def ask(agent, question):
    # 돌려주는 값: (최종 답, 쓴 도구 이름 목록, 도구 결과 글 목록)
    final = await agent.ainvoke({"messages": [HumanMessage(question)]}, config={"recursion_limit": 50})
    messages = final["messages"]
    tool_messages = [m for m in messages if isinstance(m, ToolMessage)]
    return get_message_text(messages[-1]), [m.name for m in tool_messages], [get_message_text(m) for m in tool_messages]

async def run_mode(label, agent, counter):
    # 질문 5개를 풀게 하고 (맞힌 개수, 호출 수, 토큰, 걸린 초)를 돌려줍니다.
    print(f"\n=== {label} ===")
    right = 0
    graded = 0
    calls = 0
    tokens = 0
    seconds = 0.0
    for question, words in zip(QUESTIONS, EXPECT):
        counter.reset()
        start = time.time()
        answer, used, results = await ask(agent, question)
        sec = time.time() - start
        calls = calls + counter.calls
        tokens = tokens + counter.in_tokens + counter.out_tokens
        seconds = seconds + sec
        if words:
            graded = graded + 1
            ok = all(word in answer for word in words)
            if ok:
                right = right + 1
            mark = "맞음" if ok else "틀림"
        else:
            mark = "눈으로 확인"
        print(f"[{mark}] {question}")
        print(f"    답: {answer[:80]}")
        print(f"    도구: {', '.join(used) if used else '(없음)'} / 결과: {[r[:60] for r in results]}")
        print(f"    Claude {counter.calls}번 / 입력 {counter.in_tokens} / 출력 {counter.out_tokens} / {sec:.1f}초")
    return right, graded, calls, tokens, seconds

def summary_line(label, result):
    right, graded, calls, tokens, seconds = result
    return f"{label}: {right}/{graded} 맞음 / Claude {calls}번 / 토큰 {tokens} / {seconds:.1f}초"

async def main():
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    key = secrets["ANTHROPIC_API_KEY"]

    try:
        # 1) 직접 만든 도구 5개 (chatbot.py의 tools)
        direct_counter = UsageCounter()
        direct_agent = build_tool_agent(make_llm(key, direct_counter), tool_list=tools, use_async=True)
        direct = await run_mode("직접 만든 도구", direct_agent, direct_counter)

        # 2) MCP 서버 도구 4개 + 직접 만든 get_time 1개
        mcp_counter = UsageCounter()
        start = time.time()
        async with MCPAdapter(SERVER) as adapter:
            mcp_tools = await adapter.list_tools()
            setup_sec = time.time() - start  # 서버를 켜고 도구 목록을 받는 데 걸린 시간
            mcp_agent = build_tool_agent(make_llm(key, mcp_counter), tool_list=mcp_tools + [get_time], use_async=True)
            mcp = await run_mode("MCP 서버 도구", mcp_agent, mcp_counter)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        return

    print("\n=== 요약 ===")
    print(summary_line("직접 만든 도구", direct))
    print(summary_line("MCP 서버 도구  ", mcp))
    print(f"MCP 서버를 켜고 도구 목록을 받는 데 걸린 시간: {setup_sec:.2f}초")

if __name__ == "__main__":
    asyncio.run(main())
```

```bash
python -m scripts.mcp_compare
```

**처음 실행: 직접 도구 모드의 5번째 질문에서 멈춤**

```text
[눈으로 확인] 10을 0으로 나누면 얼마야?
    답: 10을 0으로 나누는 것은 수학적으로 정의되지 않습니다. ...
Traceback (most recent call last):
  ...
  File "D:\green-education\ai-chatbot-python-education\scripts\mcp_compare.py", line 55, in run_mode
    print(f"    도구: {', '.join(used) if used else '(없음)'} / 결과: {[r[:60] for r in results]}")
                       ^^^^^^^^^^^^^^^
TypeError: sequence item 0: expected str instance, NoneType found
```

원인은 `catch_tool_errors_async`가 만든 "도구를 실행하지 못했어요" 안내문 메시지에 **도구 이름(`name`)이 없어서**, 이름 목록에 `None`이 들어간 것입니다. 앞의 실습 4에서는 오류가 한 번도 안 나서 드러나지 않았습니다. `ToolMessage(...)`에 `name=request.tool_call["name"],` 한 줄을 더해 고쳤습니다(위 실습 4의 최종 함수에 반영됨).

**수정 후 실제 출력** (윈도우)

```text
=== 직접 만든 도구 ===
[맞음] 17 곱하기 23은 얼마야?
    답: 17 곱하기 23은 391입니다.
    도구: multiply / 결과: ['391']
    Claude 2번 / 입력 1640 / 출력 85 / 1.8초
[맞음] 지금 한국 시각이 몇 시야?
    답: 지금 한국 시각은 2026년 12월 4일 오전 11시 2분입니다.
    도구: get_time / 결과: ['2026-12-04 11:02']
    Claude 2번 / 입력 1609 / 출력 60 / 1.4초
[맞음] '안녕하세요 반갑습니다'는 몇 글자야?
    답: '안녕하세요 반갑습니다'는 공백을 포함해서 11글자입니다.
    도구: count_chars / 결과: ['11']
    Claude 2번 / 입력 1650 / 출력 95 / 1.4초
[맞음] 17 곱하기 23을 계산하고, 그 결과에 100을 더해 줘.
    답: 17 곱하기 23은 391이고, 여기에 100을 더한 결과는 **491**입니다.
    도구: multiply, add / 결과: ['391', '491']
    Claude 3번 / 입력 2652 / 출력 207 / 2.2초
[눈으로 확인] 10을 0으로 나누면 얼마야?
    답: 10을 0으로 나눈 값은 **정의되지 않습니다.** 어떤 수에 0을 곱해도 10이 될 수 없으므로 답이 되는 수가 존재하지 않습니다. 계산기에서
    도구: divide / 결과: ['도구를 실행하지 못했어요 (ZeroDivisionError)']
    Claude 2번 / 입력 1671 / 출력 301 / 2.5초

=== MCP 서버 도구 ===
[맞음] 17 곱하기 23은 얼마야?
    답: 17 곱하기 23은 391입니다.
    도구: multiply / 결과: ['391']
    Claude 2번 / 입력 1654 / 출력 85 / 1.6초
[맞음] 지금 한국 시각이 몇 시야?
    답: 지금 한국 시각은 2026년 12월 4일 오전 11시 2분입니다.
    도구: get_time / 결과: ['2026-12-04 11:02']
    Claude 2번 / 입력 1623 / 출력 60 / 1.4초
[맞음] '안녕하세요 반갑습니다'는 몇 글자야?
    답: '안녕하세요 반갑습니다'는 공백을 포함해서 11글자입니다.
    도구: count_chars / 결과: ['11']
    Claude 2번 / 입력 1664 / 출력 95 / 1.6초
[맞음] 17 곱하기 23을 계산하고, 그 결과에 100을 더해 줘.
    답: 17 × 23은 391이고, 여기에 100을 더하면 **491**입니다.
    도구: multiply, add / 결과: ['391', '491']
    Claude 3번 / 입력 2690 / 출력 192 / 2.3초
[눈으로 확인] 10을 0으로 나누면 얼마야?
    답: 10을 0으로 나눌 수는 없습니다. 0으로 나누는 계산은 수학적으로 정의되어 있지 않아서, 도구에서도 "division by zero" 오류가
    도구: divide / 결과: ["Error calling tool 'divide': division by zero"]
    Claude 2번 / 입력 1675 / 출력 145 / 1.8초

=== 요약 ===
직접 만든 도구: 4/4 맞음 / Claude 11번 / 토큰 9970 / 9.3초
MCP 서버 도구  : 4/4 맞음 / Claude 11번 / 토큰 9883 / 8.5초
MCP 서버를 켜고 도구 목록을 받는 데 걸린 시간: 2.07초
```

|                          | 직접 만든 도구 | MCP 서버 도구 |
| ------------------------ | -------------- | ------------- |
| 맞음                     | 4/4            | 4/4           |
| Claude 호출              | 11번           | 11번          |
| 토큰                     | 9,970          | 9,883         |
| 시간                     | 9.3초          | 8.5초         |
| 서버 켜고 도구 목록 받기 | 없음           | 2.07초        |

**읽은 것**

- 정확도와 호출 수는 같았습니다. 토큰과 시간 차이(약 1%, 0.8초)는 Claude 답 표현이 달라서 생기는 **오차 범위**로 봅니다. 같은 질문의 입력 토큰은 MCP 쪽이 질문마다 약 14개 더 많았는데(예: 1640 → 1654), 서버를 거치며 도구 설명이 조금 길어지는 것으로 **추정**하며 확인하지는 않았습니다.
- MCP의 눈에 띄는 비용은 **연결 시작 시간 2.07초**입니다. 서버를 켤 때 한 번 드는 시간입니다. 화면이 매번 처음부터 다시 실행되는 Streamlit 앱에서 연결을 어떻게 유지할지는 시험하지 않았습니다.
- **오류 문구가 달랐습니다.** 직접 도구는 우리 장치가 만든 `도구를 실행하지 못했어요 (ZeroDivisionError)`(오류 종류만)가, MCP 도구는 서버 오류가 바뀐 `Error calling tool 'divide': division by zero`(원인까지)가 Claude에게 전달됐습니다. 둘 다 Claude는 올바르게 답했습니다.
- 질문이 5개이고 한 번씩만 돌린 결과입니다. "MCP가 똑같이 정확하다"가 아니라 "이 작은 도구 4개로는 차이가 안 보였다"까지만 말할 수 있습니다.
- **MCP 도구는 아직 Streamlit 앱에 연결하지 않았습니다.** 앱이 쓰는 동기 방식(`agent.invoke`)으로는 호출이 안 됩니다(아래 오류 표). 이 단계의 MCP는 터미널 스크립트에서만 확인했습니다.

---

### 자주 발생하는 오류

| 증상                                                                                                               | 원인                                                                             | 해결                                                                                        |
| ------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| `TypeError: sequence item 0: expected str instance, NoneType found` (이 단계에서 실제로 발생)                      | 도구 오류 안내문 `ToolMessage`에 `name`이 없어서, 도구 이름 목록에 `None`이 섞임 | `catch_tool_errors_async`의 `ToolMessage(...)`에 `name=request.tool_call["name"],`를 더한다 |
| `NotImplementedError: Asynchronous implementation of awrap_tool_call is not available` (제 환경에서 일부러 일으킴) | `agent.ainvoke`로 실행하는데 도구 오류 장치 `catch_tool_errors`는 동기 전용      | 비동기 버전 `catch_tool_errors_async`를 쓴다 (`build_tool_agent(..., use_async=True)`)      |
| MCP 도구 결과가 `도구를 실행하지 못했어요 (NotImplementedError)` (제 환경에서 일부러 일으킴)                       | MCP 도구는 비동기 전용이라 동기 방식 `agent.invoke`로는 실행되지 않음            | MCP 도구를 쓰는 Agent는 `async` 함수 안에서 `await agent.ainvoke(...)`로 실행한다           |
| `LangChainBetaWarning: langchain.mcp is in beta` (이 단계에서 실제로 확인)                                         | 오류가 아니라 "베타 기능이라 바뀔 수 있다"는 안내                                | 그대로 둔다. 버전이 바뀌면 사용법을 문서에서 다시 확인한다                                  |

---

### 확인 문제

**1.** MCP는 무엇이고, 왜 "도구의 USB 규격"이라고 하나요?

<details>
<summary>정답 보기</summary>

AI가 도구를 쓰는 방법을 정해 둔 공통 규칙입니다. USB 규격이 있으면 장치마다 연결 방법을 따로 만들지 않아도 되듯이, MCP 규격으로 제공된 도구는 서버가 누가 만들었든 같은 방법으로 연결해서 쓸 수 있습니다.

</details>

**2.** `@mcp.tool`을 붙인 함수에서 `"""설명"""`과 `a: int` 같은 자료형 표시는 각각 어떤 역할을 하나요?

<details>
<summary>정답 보기</summary>

`"""설명"""`은 Claude가 읽는 도구 설명이 되고, 자료형 표시는 도구가 받는 입력의 규격이 됩니다. 실습 3에서 서버 파일에 쓴 설명과 입력 이름(`a`, `b`, `text`)이 그대로 어댑터로 넘어온 것으로 확인했습니다.

</details>

**3.** `async def`, `await`, `async with`, `asyncio.run(main())`을 각각 한 줄로 설명해 보세요.

<details>
<summary>정답 보기</summary>

`async def`는 기다리는 일이 들어 있는 함수를 만든다는 표시, `await`는 그 일의 답이 올 때까지 기다리라는 뜻(`async def` 함수 안에서만 가능), `async with`는 연결을 열고 블록이 끝나면 자동으로 닫는 문법, `asyncio.run(main())`은 `async def` 함수를 시작하는 버튼으로 프로그램 맨 바깥에서 한 번만 씁니다.

</details>

**4.** MCP 도구를 Agent에 연결할 때 왜 `agent.ainvoke`를 써야 하고, `catch_tool_errors_async`를 따로 만든 이유는 무엇인가요?

<details>
<summary>정답 보기</summary>

MCP 도구는 `await`로 실행되는 비동기 도구라서 동기 방식 `agent.invoke`로 부르면 도구가 `NotImplementedError`로 실패했습니다. 또 동기 전용 `catch_tool_errors`를 `ainvoke`와 함께 쓰면 `Asynchronous implementation of awrap_tool_call is not available`가 나서, `await handler(request)`를 쓰는 비동기 버전을 만들었습니다.

</details>

**5.** 직접 만든 도구와 MCP 도구를 비교한 결과, 같았던 것과 달랐던 것을 각각 말해 보세요.

<details>
<summary>정답 보기</summary>

정확도(4/4)와 Claude 호출 수(11번)는 같았고, 토큰(9,970 대 9,883)과 시간(9.3초 대 8.5초)의 차이는 오차 범위로 봤습니다. 달랐던 것은 MCP에만 드는 서버 연결 시작 시간(2.07초)과, 오류가 났을 때 Claude에게 전달되는 문구(직접 도구는 오류 종류만, MCP는 원인까지)입니다.

</details>

**6.** 이 단계에서 아직 확인하지 못했거나, 조심해야 할 점을 두 가지 이상 말해 보세요.

<details>
<summary>정답 보기</summary>

MCP 도구는 비동기 전용이라 Streamlit 앱이 쓰는 동기 방식에는 아직 연결하지 못했고, 앱에서 서버 연결을 유지하는 방법도 시험하지 않았습니다. 질문 5개를 한 번씩만 돌려서 정확도 차이를 가리지 못했습니다. `langchain.mcp`는 베타 기능이라 이후 버전에서 사용법이 바뀔 수 있습니다. 모르는 사람이 만든 MCP 서버를 연결하면 그 코드가 내 컴퓨터에서 실행될 수 있어서, 이 단계는 직접 만든 서버만 연결했습니다.

</details>

---

### 핵심 정리

- **MCP**는 도구를 서버로 분리해 공통 규격으로 연결하는 방식이다. 도구를 다른 프로그램과 나눠 쓰거나 남이 만든 도구를 붙일 수 있지만, 서버라는 부품이 하나 더 생겨서 구조가 복잡해진다.
- `FastMCP`와 `@mcp.tool`로 파일 하나에 서버를 만들고, `async with MCPAdapter(Path("서버파일"))`로 연결해 `await adapter.list_tools()`로 도구를 받는다. 이 단계에서는 `async`/`await`를 처음 썼다.
- MCP 도구의 결과는 `[{'type': 'text', 'text': '391', ...}]` 같은 내용 조각 목록으로 온다.
- MCP 도구는 비동기 전용이므로 Agent도 `await agent.ainvoke(...)`로 실행하고, 도구 오류 장치도 비동기 버전(`catch_tool_errors_async`)을 쓴다. 동기 방식(`agent.invoke`)에서는 도구가 실패한다.
- 작은 도구 4개와 질문 5개로는 정확도(4/4)와 호출 수(11번)가 직접 만든 도구와 같았고, MCP에만 서버 연결 시작 시간(2.07초)이 들었다. 오류 때 Claude가 받는 문구가 달랐다.
- 한계: Streamlit 앱에는 아직 연결하지 않았고, `langchain.mcp`는 베타라 사용법이 바뀔 수 있다. 직접 만든 서버만 연결한다.

### 참고 자료

- [LangChain MCP (`langchain[mcp]` 설치, `MCPAdapter`, stdio·HTTP·프로그램 안 연결 방식)](https://docs.langchain.com/oss/python/langchain/mcp)
