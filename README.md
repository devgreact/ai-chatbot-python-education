## 33. Tool Calling

> 브랜치: `33` / 학습 시간: 4시간

### 목표

- Tool Calling이 무엇인지 이해합니다. Claude는 함수를 **직접 실행하지 못하고**, "이 도구를 이 값으로 실행해 주세요"라는 **쪽지**를 쓰며, 실행은 **우리 프로그램**이 합니다.
- 함수를 `@tool`로 **도구**로 만들고, `bind_tools`로 Claude에게 도구 목록을 줍니다.
- Claude가 쓴 쪽지(`tool_calls`)를 읽고, 도구를 실행하고, 결과를 돌려줘서 **최종 답**까지 받는 한 바퀴를 만듭니다.
- 한 바퀴를 `chatbot.py`의 함수로 정리하고, 웹 앱에 "도구 사용" 화면을 붙입니다.
- 없는 도구, 이상한 값, 너무 많은 쪽지가 와도 앱이 멈추지 않는 **안전장치**를 만듭니다.
- 연습 파일을 `scripts/` 폴더로 정리하고, `python -m scripts.이름` 실행 방법을 익힙니다.

### 핵심 개념

| 개념                                           | 설명                                                                                                                                                                                |
| ---------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Tool Calling                                   | 모델이 도구(함수)를 부를 값을 만들어 내고, 앱이 그 함수를 실행해 결과를 돌려주는 방식입니다. ([LangChain 문서](https://python.langchain.com/docs/concepts/tool_calling))            |
| 비서와 쪽지 (비유)                             | Claude는 계산기도 시계도 직접 누르지 못하는 **비서**입니다. "계산기로 17×23을 눌러 주세요"라는 **쪽지**를 쓰면 우리 프로그램(주방)이 **진짜 계산**을 하고 결과를 쪽지로 돌려줍니다. |
| 도구                                           | 이름, 설명, 받는 값이 붙은 함수입니다. 이 이름표를 Claude가 읽고 언제 쓸지 정합니다.                                                                                                |
| `@tool`                                        | 함수 위에 붙이는 **도구 딱지**(데코레이터)입니다. 함수가 도구로 바뀝니다.                                                                                                           |
| 함수 설명 `"""..."""`                          | 함수 첫 줄의 설명 글입니다. Claude는 이 설명을 읽고 도구를 고르므로 정확하게 씁니다.                                                                                                |
| 타입 표시 `a: int`, `-> int`                   | "a는 정수, 결과도 정수"라는 표시입니다. Claude에게 전달되는 설명서의 일부입니다.                                                                                                    |
| `도구.invoke({...})`                           | 도구를 실행합니다. 값은 `{"이름": 값}` 딕셔너리로 줍니다.                                                                                                                           |
| `llm.bind_tools([...])`                        | Claude에게 도구 목록을 붙여 줍니다. 붙인 새 모델을 돌려줍니다. ([LangChain 블로그](https://www.blog.langchain.com/tool-calling-with-langchain))                                     |
| `answer.tool_calls`                            | Claude가 쓴 쪽지 목록입니다. 쪽지가 없으면 `[]`입니다.                                                                                                                              |
| 쪽지 한 장                                     | `{"name": 도구 이름, "args": 넣을 값, "id": 번호}` 모양의 딕셔너리입니다.                                                                                                           |
| `HumanMessage(글)`                             | 사람이 한 말을 담는 쪽지입니다.                                                                                                                                                     |
| `ToolMessage(content=결과, tool_call_id=번호)` | **도구 실행 결과를 돌려주는 쪽지**입니다. `tool_call_id`는 어느 쪽지에 대한 결과인지 짝을 맞추는 번호입니다.                                                                        |
| `messages` 목록                                | 사람의 말, Claude의 쪽지, 우리의 결과를 **순서대로** 쌓은 대화 목록입니다. Claude는 기억이 없어서 두 번째로 부를 때 이 목록 전체를 다시 보냅니다.                                   |
| 한 바퀴                                        | Claude 부탁 → 우리 실행 → 결과 돌려주기 → Claude 최종 답입니다. Claude를 **두 번** 부르므로 Token이 더 듭니다.                                                                      |
| `tools_by_name`                                | 이름으로 도구를 찾는 목록표(딕셔너리)입니다.                                                                                                                                        |
| `isinstance(값, str)`                          | 값이 글자인지 물어서 `True`/`False`를 줍니다.                                                                                                                                       |
| `dict.get("이름")`                             | `dict["이름"]`과 같지만 없으면 오류 대신 `None`을 줍니다.                                                                                                                           |
| `enumerate(목록)`                              | 목록을 돌면서 몇 번째인지(0부터)도 함께 줍니다.                                                                                                                                     |
| `try: ... except Exception as e:`              | 어떤 오류가 나도 잡아서 `e`에 담습니다.                                                                                                                                             |
| `status="error"`                               | 결과 쪽지에 "이 실행은 실패했어요" 표시를 붙입니다.                                                                                                                                 |
| 오류도 결과로 돌려준다                         | 실패해도 결과 쪽지를 만들어 돌려줍니다. Claude는 모든 부탁에 결과를 받아야 하고, 실패 사실을 알면 사용자에게 설명할 수 있습니다.                                                    |
| `python -m scripts.이름`                       | 파일 경로가 아니라 **이름**으로 찾아 실행합니다. 프로젝트 최상위 폴더부터 찾으므로 루트의 `chatbot.py`를 가져다 쓸 수 있습니다.                                                     |
| 가짜 Claude (`FakeToolLLM`)                    | `invoke`만 흉내 내는 시험용 클래스입니다. Claude를 부르지 않고 이상한 쪽지를 일부러 만들 수 있습니다.                                                                               |

### 실습 1. 브랜치 만들기와 파일 정리

```bash
git status
git switch -c 33
git branch
ls
```

예상 결과:

```text
On branch 32
nothing to commit, working tree clean
Switched to a new branch '33'
  01
  ...
  32
* 33
  main
```

루트 폴더에 연습 파일이 약 60개 쌓여 있어서, 진짜 파일(`chatbot.py`, `streamlit_app.py`)이 묻혔습니다. 연습 파일을 `scripts/` 폴더로 옮깁니다.

**남기는 파일(루트):** `chatbot.py`, `streamlit_app.py`, `db_chat.py`, `README.md`, `requirements.txt`
**옮기는 파일:** 나머지 `.py` 전부 → `scripts/`

`git mv`를 쓰면 Git이 이동으로 기록해서 파일 내용 기록이 이어집니다.

```bash
mkdir scripts
for f in *.py; do
  case "$f" in
    chatbot.py|streamlit_app.py|db_chat.py) ;;
    *) git mv "$f" scripts/ ;;
  esac
done
ls
```

예상 결과 (루트가 깔끔해집니다):

```text
__pycache__/       chatbot.py  README.md         scripts/
chat_history.json  db_chat.py  requirements.txt  streamlit_app.py
```

코드는 한 줄도 고치지 않았습니다. 대신 **실행 방법**이 바뀝니다. 프로젝트 최상위 폴더에서 실행합니다.

| 파일 종류                                                 | 실행 방법                                                          |
| --------------------------------------------------------- | ------------------------------------------------------------------ |
| `from chatbot import ...`가 있는 파일 (대부분)            | `python -m scripts.파일이름` (`.py`는 빼고, 폴더와 파일 사이는 점) |
| `chatbot`을 안 쓰는 파일 (`claude_hello`, `ui_claude` 등) | `python scripts/파일이름.py`                                       |
| `ui_demo.py`                                              | `streamlit run scripts/ui_demo.py`                                 |
| 루트의 `streamlit_app.py`                                 | `streamlit run streamlit_app.py` (그대로)                          |

확인하고 커밋합니다.

```bash
python -m scripts.ui_safety_test
python scripts/claude_hello.py
git add .
git commit -m "33: 연습 파일을 scripts 폴더로 정리"
git push -u origin 33
```

예상 결과: `ui_safety_test`는 브랜치 32와 같은 출력이 나옵니다. `claude_hello.py`는 Claude의 답이 오류 없이 나오면 정상입니다. push 끝에 `branch '33' set up to track 'origin/33'.`가 나옵니다.

**참고:** README 24~32의 실행 명령(`python 파일이름.py`)은 **옛 위치 기준**입니다. 그 섹션의 연습 파일을 실행할 때는 위 표의 방법으로 바꿔서 실행합니다. 브랜치 01~32 자체는 옛 구조 그대로 남아 있습니다.

| 증상                                             | 원인과 해결                                                                                                       |
| ------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------- |
| `ModuleNotFoundError: No module named 'chatbot'` | `python scripts/이름.py`로 실행했습니다. `python -m scripts.이름`으로 실행합니다.                                 |
| `FileNotFoundError: .streamlit/secrets.toml`     | 프로젝트 최상위 폴더에서 실행해야 합니다.                                                                         |
| `git mv` 후 `ls`에 파일이 남음                   | 남기는 파일 3개(`chatbot.py`, `streamlit_app.py`, `db_chat.py`)만 남아야 합니다. 명령을 처음부터 다시 확인합니다. |

### 질문과 답변

**Q. 지금 파일이 너무 많다.**

A. 맞습니다. 루트에 연습 파일이 약 60개 쌓여 있었습니다. 방법은 세 가지였습니다. (A) 앞으로 연습 파일을 하나로 합쳐 늘지 않게 하기, (B) 지난 연습 파일을 지우기, (C) 한 폴더로 옮기기. **C(폴더 이동)**를 선택했고, 폴더 이름은 `scripts`로 했습니다. 이 방법은 코드를 고치지 않고 파일만 옮길 수 있고, 실행 방법만 바뀝니다. (실습 1의 표 참고)

**Q. 파일이 늘어도 상관없다. 단계적으로 하는 게 좋다.**

A. 알겠습니다. 이번 브랜치도 단계마다 연습 파일을 따로 만들었고, 새 파일은 모두 `scripts/` 안에 둡니다. 한 파일에 합치면 앞 단계의 코드가 사라져서, 나중에 처음부터 복습할 때 단계를 따라가기 어렵기 때문입니다.

**Q. `python -m scripts.ui_safety_test` 이 명령이 무엇인가?**

A. `scripts` 폴더 안의 `ui_safety_test.py`를 실행하는 명령입니다.

| 부분                     | 뜻                                                                                                              |
| ------------------------ | --------------------------------------------------------------------------------------------------------------- |
| `python`                 | 파이썬으로 실행합니다.                                                                                          |
| `-m`                     | 파일 경로가 아니라 **이름**으로 찾아서 실행하라는 옵션입니다.                                                   |
| `scripts.ui_safety_test` | `scripts` 폴더 안의 `ui_safety_test`입니다. 폴더와 파일 사이는 `/`가 아니라 점(.)이고, `.py`는 붙이지 않습니다. |

`python scripts/ui_safety_test.py`로 실행하면 파이썬은 `scripts` 폴더 안만 찾습니다. 그런데 이 파일은 `from chatbot import ...`로 **루트 폴더**의 `chatbot.py`를 써야 하니 `ModuleNotFoundError`가 납니다. `-m`으로 실행하면 파이썬이 지금 있는 폴더(프로젝트 최상위 폴더)에서부터 찾아서 `chatbot.py`를 찾습니다. 그래서 코드를 고치지 않고 파일만 옮길 수 있었습니다.

외우는 규칙: 프로젝트 최상위 폴더에서 실행하고, `chatbot`을 가져다 쓰면 `python -m scripts.이름`, 안 쓰면 `python scripts/이름.py`입니다.

### 실습 2. 도구 만들기: `scripts/tool_basic.py`

함수를 `@tool`로 도구로 만들고 직접 불러 봅니다. Claude는 아직 부르지 않습니다.

```python
# 도구(함수)를 @tool로 만들고 직접 불러 보기 (API 호출 없음)

from langchain_core.tools import tool


@tool
def multiply(a: int, b: int) -> int:
    """두 정수를 곱합니다."""
    return a * b


@tool
def count_chars(text: str) -> int:
    """글자 수를 셉니다. 공백도 한 글자로 셉니다."""
    return len(text)


print("[도구의 이름표]")
print("이름:", multiply.name)
print("설명:", multiply.description)
print("받는 값:", multiply.args)

print("\n[직접 실행하기]")
print("17 x 23 =", multiply.invoke({"a": 17, "b": 23}))
print("글자 수:", count_chars.invoke({"text": "안녕 파이썬"}))

print("\n[잘못된 값을 주면]")
try:
    multiply.invoke({"a": "열", "b": 23})
except Exception as e:
    print("오류가 났어요:", type(e).__name__)
```

```bash
python scripts/tool_basic.py
```

예상 결과 (Claude를 부르지 않아 항상 같고, 제 환경에서 같은 코드를 실행해 확인했습니다. 설치된 버전에 따라 `받는 값`의 모양이 조금 다를 수 있습니다.)

```text
[도구의 이름표]
이름: multiply
설명: 두 정수를 곱합니다.
받는 값: {'a': {'title': 'A', 'type': 'integer'}, 'b': {'title': 'B', 'type': 'integer'}}

[직접 실행하기]
17 x 23 = 391
글자 수: 6

[잘못된 값을 주면]
오류가 났어요: ValidationError
```

- 도구는 **함수에 이름표(이름, 설명, 받는 값)가 붙은 것**입니다. 이 이름표가 다음 실습에서 Claude에게 전달됩니다.
- 정수가 아닌 `"열"`을 주면 `ValidationError`가 납니다. 브랜치 31에서 본 Pydantic 검사와 같은 원리입니다.

| 증상                                                    | 원인과 해결                                                                        |
| ------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| `ModuleNotFoundError: No module named 'langchain_core'` | 가상환경이 꺼져 있습니다. `(.venv)`를 확인합니다.                                  |
| `'StructuredTool' object is not callable`               | 도구는 `multiply(2, 3)`이 아니라 `multiply.invoke({"a": 2, "b": 3})`로 실행합니다. |
| 설명이 비어 나옴                                        | 함수 첫 줄의 `"""설명"""`이 빠졌습니다.                                            |

### 실습 3. Claude가 쪽지를 쓰게 하기: `scripts/tool_ask.py`

Claude에게 도구를 보여 주고, 도구를 쓰라는 쪽지(`tool_calls`)가 오는지 봅니다. 이 단계에서도 **도구는 실행하지 않습니다.**

```python
# Claude에게 도구를 보여 주고, 쪽지(tool_calls)가 오는지 보기 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)


@tool
def multiply(a: int, b: int) -> int:
    """두 정수를 곱합니다."""
    return a * b


@tool
def count_chars(text: str) -> int:
    """글자 수를 셉니다. 공백도 한 글자로 셉니다."""
    return len(text)


llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
llm_with_tools = llm.bind_tools([multiply, count_chars])

questions = [
    "17 곱하기 23은 얼마야?",
    "'안녕 파이썬'은 몇 글자야?",
    "오늘 기분이 어때?",
]

for question in questions:
    print("\n==============================")
    print("질문:", question)

    try:
        answer = llm_with_tools.invoke(question)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    print("글로 한 답:", repr(answer.content))
    print("쪽지 개수:", len(answer.tool_calls))
    for call in answer.tool_calls:
        print(" - 도구:", call["name"], "/ 값:", call["args"], "/ 번호:", call["id"])
```

```bash
python scripts/tool_ask.py
```

예상 결과 (Claude를 실제로 호출하므로 글과 번호는 달라질 수 있습니다. 쪽지의 모양은 제 환경에서 확인했고, 실제 응답은 예상입니다.)

```text
질문: 17 곱하기 23은 얼마야?
글로 한 답: ''   (또는 짧은 글)
쪽지 개수: 1
 - 도구: multiply / 값: {'a': 17, 'b': 23} / 번호: toolu_...

질문: '안녕 파이썬'은 몇 글자야?
쪽지 개수: 1
 - 도구: count_chars / 값: {'text': '안녕 파이썬'} / 번호: toolu_...

질문: 오늘 기분이 어때?
글로 한 답: '저는 AI라서...' 같은 보통의 답
쪽지 개수: 0
```

- 질문에 맞는 도구를 Claude가 고릅니다. 고르는 근거는 우리가 쓴 **함수 설명**입니다.
- 도구가 필요 없는 질문에는 쪽지 없이 글로만 답합니다. 도구를 쓸지는 Claude가 정합니다.

**Q. `391`이라는 계산 결과는 어디에도 없습니다. Claude는 "multiply에 17, 23을 넣어 주세요"라고 요청만 했습니다. 실제 계산은 다음 단계에서 우리가 합니다. 이게 무슨 의미이지?**

A. Claude가 계산을 한 것이 아니라 **계산해 달라고 부탁만 했다**는 뜻입니다. 식당으로 비유하면 종업원(Claude)이 주문을 받고 주방(우리 프로그램)에 쪽지를 넘겼는데, 쪽지에는 "17 × 23 계산해 주세요"라고만 적혀 있고 **답은 없습니다.** 화면의 `쪽지 개수: 1`, `도구: multiply / 값: {'a': 17, 'b': 23}`에는 도구 이름과 넣을 값뿐이고, `391`은 어디에도 찍히지 않았습니다. 곱셈을 실제로 실행하는 `multiply` 함수는 이 단계에서 **한 번도 불리지 않았습니다.**

이렇게 나누는 이유는, Claude는 우리 컴퓨터 안의 함수를 **직접 실행할 수 없고** 글로 요청만 할 수 있기 때문입니다. 그래서 실행은 우리 프로그램이 하고, 무엇을 실행할지도 우리가 정합니다. (정하지 않은 도구는 부를 수 없습니다.) 다음 실습에서 쪽지를 읽고 → 우리가 `multiply.invoke(...)`로 진짜 실행하고 → 결과 `391`을 Claude에게 돌려주면 → Claude가 최종 답을 씁니다.

| 증상                                         | 원인과 해결                                                                        |
| -------------------------------------------- | ---------------------------------------------------------------------------------- |
| `FileNotFoundError: .streamlit/secrets.toml` | 프로젝트 최상위 폴더에서 실행해야 합니다.                                          |
| `Claude 호출 중 오류가 났어요: ...`          | 키(`ANTHROPIC_API_KEY`), 모델 이름, 인터넷을 확인합니다.                           |
| 곱셈 질문인데 쪽지 개수가 0                  | Claude가 직접 계산해 글로 답한 경우입니다. 정상일 수 있고, 한 번 더 실행해 봅니다. |

### 실습 4. 한 바퀴 돌리기: `scripts/tool_loop.py`

쪽지대로 **도구를 실제로 실행**하고, 결과를 Claude에게 돌려줘서 **최종 답**까지 받습니다.

대화 목록(`messages`)의 순서가 중요합니다.

```text
1. 사람이 한 말       (HumanMessage)
2. Claude의 쪽지      (first, 도구를 불러 달라는 요청)
3. 우리의 결과 쪽지   (ToolMessage, 결과 391)
```

이 순서로 다시 Claude에게 보내야 Claude가 흐름을 이해하고 최종 답을 씁니다.

```python
# 도구를 실제로 실행하고 결과를 돌려줘서 최종 답까지 받기 (한 바퀴, 터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)


@tool
def multiply(a: int, b: int) -> int:
    """두 정수를 곱합니다."""
    return a * b


@tool
def count_chars(text: str) -> int:
    """글자 수를 셉니다. 공백도 한 글자로 셉니다."""
    return len(text)


tools = [multiply, count_chars]
tools_by_name = {}
for t in tools:
    tools_by_name[t.name] = t

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
llm_with_tools = llm.bind_tools(tools)

question = "17 곱하기 23은 얼마야?"
print("질문:", question)

messages = [HumanMessage(question)]

try:
    # 1) Claude가 쪽지를 씁니다.
    first = llm_with_tools.invoke(messages)
    messages.append(first)
    print("\n[1] 쪽지 개수:", len(first.tool_calls))

    # 2) 쪽지대로 우리가 도구를 실행하고, 결과를 쪽지로 돌려줍니다.
    for call in first.tool_calls:
        result = tools_by_name[call["name"]].invoke(call["args"])
        print(f"[2] 실행: {call['name']}({call['args']}) -> {result}")
        messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

    # 3) 결과를 본 Claude가 최종 답을 씁니다.
    final = llm_with_tools.invoke(messages)
    print("\n[3] 최종 답:", final.content)
    print("    (이번에 온 쪽지 개수:", len(final.tool_calls), ")")
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
```

```bash
python scripts/tool_loop.py
```

예상 결과 (실제 Claude 응답이라 `[3]`의 문장은 달라질 수 있습니다. 흐름은 가짜 Claude로 시험해 확인했고, 실제 응답은 예상입니다.)

```text
질문: 17 곱하기 23은 얼마야?

[1] 쪽지 개수: 1
[2] 실행: multiply({'a': 17, 'b': 23}) -> 391

[3] 최종 답: 17 × 23 = 391입니다.
    (이번에 온 쪽지 개수: 0 )
```

- `[2]`에서 **처음으로 `391`이 나옵니다.** 우리 프로그램의 `multiply`가 진짜 실행된 결과입니다.
- `[3]`의 최종 답은 Claude가 도구 결과를 보고 쓴 문장입니다. 쪽지가 0장이면 더 부탁할 게 없다는 뜻입니다.
- Claude를 **두 번** 불렀습니다. (쪽지 받기 1번, 최종 답 1번) 그래서 도구를 쓰면 Token과 비용이 더 듭니다.

**Q. 흐름이 잘 머리에 들어오지 않는다.**

A. 3번 말이 오가는 대화로 생각하면 됩니다. 식당 주문으로 풀면 **손님**은 사용자, **종업원**은 Claude(계산기가 없음), **주방**은 우리 프로그램(`multiply` 계산기가 있음)입니다.

| 순서 | 누가                  | 무엇을                                        | 코드                                      |
| ---- | --------------------- | --------------------------------------------- | ----------------------------------------- |
| ①    | 종업원(Claude) → 주방 | "계산기로 17×23을 눌러 주세요" 쪽지를 씁니다. | `first = llm_with_tools.invoke(messages)` |
| ②    | 주방(우리 프로그램)   | 쪽지대로 진짜 계산기를 눌러 `391`을 얻습니다. | `tools_by_name[...].invoke(...)`          |
| ③    | 주방 → 종업원         | "결과는 391입니다" 쪽지를 돌려줍니다.         | `ToolMessage(...)`                        |
| ④    | 종업원 → 손님         | 결과를 보고 "391입니다"라고 말합니다.         | `final = llm_with_tools.invoke(messages)` |

그림으로 보면 이렇습니다.

```text
 Claude (종업원)                         우리 프로그램 (주방)
 ┌──────────────────┐
 │ ① 쪽지 쓰기      │
 │ multiply, 17, 23 │ ───────────────▶ ┌──────────────────┐
 └──────────────────┘                  │ ② 도구 실행      │
                                       │ 17 × 23 = 391    │
                                       └────────┬─────────┘
                                                ▼
 ┌──────────────────┐                  ┌──────────────────┐
 │ ④ 최종 답 쓰기   │ ◀─────────────── │ ③ 결과 돌려주기  │
 │ 391입니다        │                  │ ToolMessage: 391 │
 └──────────────────┘                  └──────────────────┘
```

종업원(Claude)은 두 번 일합니다. 처음에는 부탁 쪽지를 쓰고, 결과를 받은 뒤에는 손님에게 할 말을 씁니다. 그 사이에 계산은 주방이 합니다. 두 번째로 부를 때 Claude는 기억이 없어서 **지금까지의 대화 전체**(`messages` 목록)를 다시 보여 줘야 하고, 그래서 사람의 말, Claude의 쪽지, 우리의 결과를 순서대로 쌓습니다. `tool_call_id`는 쪽지마다 붙은 번호표로, 쪽지가 여러 장일 때 어느 부탁에 대한 결과인지 짝을 맞춥니다.

한 줄 요약: Claude가 부탁하고 → 우리가 실행하고 → 결과를 돌려주면 → Claude가 답합니다.

| 증상                                                              | 원인과 해결                                                                         |
| ----------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| `[1] 쪽지 개수: 0`                                                | Claude가 직접 계산해 답한 경우입니다. 한 번 더 실행해 봅니다.                       |
| `BadRequestError ... tool_use ids were found without tool_result` | 결과 쪽지를 빠뜨렸거나 `first`를 `messages`에 붙이지 않았습니다. 순서를 확인합니다. |
| `KeyError: 'multiply'`                                            | `tools_by_name`에 도구가 담기지 않았습니다. `for t in tools:` 부분을 확인합니다.    |

### 실습 5. `chatbot.py`로 정리: `scripts/tool_func_test.py`

한 바퀴를 함수로 정리합니다. 질문 하나만 넣으면 **답, 실행한 도구 기록, Token**이 한 번에 나옵니다.

`chatbot.py` 맨 위 `import` 줄들 사이에 아래 두 줄을 추가합니다. (이미 있어도 중복되어 오류가 나지 않습니다.)

```python
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool
```

`chatbot.py` 맨 끝에 추가합니다. (이 코드는 실습 7에서 `run_tool_call`이 더해져 최종 모양이 됩니다. 최종 모양은 실습 7에 있습니다.)

```python
@tool
def multiply(a: int, b: int) -> int:
    """두 정수를 곱합니다."""
    return a * b


@tool
def count_chars(text: str) -> int:
    """글자 수를 셉니다. 공백도 한 글자로 셉니다."""
    return len(text)


tools = [multiply, count_chars]
tools_by_name = {}
for t in tools:
    tools_by_name[t.name] = t


def make_tool_llm(llm):
    return llm.bind_tools(tools)


def get_message_text(message):
    # Claude의 답이 글자일 수도, 조각 목록일 수도 있어서 글자만 모아 줍니다.
    if isinstance(message.content, str):
        return message.content

    texts = []
    for block in message.content:
        if isinstance(block, dict) and block.get("type") == "text":
            texts.append(block["text"])
    return "".join(texts)


def ask_with_tools(tool_llm, question):
    # 돌려주는 값: (최종 답, 도구 실행 기록 목록, 입력 Token, 출력 Token)
    messages = [HumanMessage(question)]

    first = tool_llm.invoke(messages)
    messages.append(first)
    in_tokens = first.usage_metadata["input_tokens"]
    out_tokens = first.usage_metadata["output_tokens"]

    steps = []
    if len(first.tool_calls) == 0:
        return get_message_text(first), steps, in_tokens, out_tokens

    for call in first.tool_calls:
        result = tools_by_name[call["name"]].invoke(call["args"])
        steps.append({"name": call["name"], "args": call["args"], "result": result})
        messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

    final = tool_llm.invoke(messages)
    in_tokens = in_tokens + final.usage_metadata["input_tokens"]
    out_tokens = out_tokens + final.usage_metadata["output_tokens"]
    return get_message_text(final), steps, in_tokens, out_tokens
```

Claude의 답은 글자 하나일 수도, 조각 목록(`[{"type": "text", "text": "..."}]`)일 수도 있어서 글자만 뽑아 주는 `get_message_text`를 둡니다. Claude 호출 오류(`anthropic.APIError`)는 함수 안에서 잡지 않고 부르는 쪽이 잡습니다. 지금까지와 같은 방식입니다.

`scripts/tool_func_test.py`를 만듭니다.

```python
# chatbot.py의 도구 함수 테스트 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import ask_with_tools, make_tool_llm

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
tool_llm = make_tool_llm(llm)

questions = [
    "17 곱하기 23은 얼마야?",
    "'안녕 파이썬'은 몇 글자야?",
    "오늘 기분이 어때?",
]

for question in questions:
    print("\n질문:", question)

    try:
        answer, steps, in_tokens, out_tokens = ask_with_tools(tool_llm, question)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    for step in steps:
        print(f" 도구 실행: {step['name']}({step['args']}) -> {step['result']}")
    print("답:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
```

`chatbot`을 쓰는 파일이라 `-m` 방식으로 실행합니다.

```bash
python -m scripts.tool_func_test
```

예상 결과 (Claude를 실제로 부르므로 문장과 Token 수는 달라집니다. 함수의 흐름은 가짜 Claude로 시험해 확인했고, 실제 응답은 예상입니다.)

```text
질문: 17 곱하기 23은 얼마야?
 도구 실행: multiply({'a': 17, 'b': 23}) -> 391
답: 17 × 23 = 391입니다.
입력 NNNN Token, 출력 NN Token

질문: '안녕 파이썬'은 몇 글자야?
 도구 실행: count_chars({'text': '안녕 파이썬'}) -> 6
답: '안녕 파이썬'은 6글자입니다.
입력 NNNN Token, 출력 NN Token

질문: 오늘 기분이 어때?
답: (보통의 대화 답)
입력 NNN Token, 출력 NN Token
```

계산·글자 수 질문에서만 `도구 실행` 줄이 나옵니다. 도구를 쓴 질문은 Claude를 두 번 불러서 입력 Token이 더 큽니다.

| 증상                                               | 원인과 해결                                              |
| -------------------------------------------------- | -------------------------------------------------------- |
| `ImportError: cannot import name 'ask_with_tools'` | `chatbot.py` 끝에 추가하지 않았거나 저장하지 않았습니다. |
| `NameError: name 'tool' is not defined`            | `chatbot.py` 위쪽 import 두 줄을 빠뜨렸습니다.           |
| `ModuleNotFoundError: No module named 'chatbot'`   | `python -m scripts.tool_func_test`로 실행합니다.         |

### 실습 6. 웹 앱에 "도구 사용" 화면

사이드바 `화면` 선택지에 **도구 사용**을 추가하고, 질문을 넣으면 실행한 도구 기록과 답을 보여 줍니다. 고친 곳은 4군데입니다.

| 번호 | 위치                                | 내용                                      |
| ---- | ----------------------------------- | ----------------------------------------- |
| ①    | `from chatbot import (` 목록        | `ask_with_tools,`와 `make_tool_llm,` 추가 |
| ②    | `review_llm = ...` 아래             | `tool_llm = make_tool_llm(llm)` 추가      |
| ③    | `mode = st.radio(...)`              | 선택지에 `"도구 사용"` 추가               |
| ④    | `if mode == "화면 구성":` 블록 아래 | `if mode == "도구 사용":` 블록 추가       |

실습 7까지 반영한 `streamlit_app.py`의 최종 전체 코드입니다.

```python
from langchain_anthropic import ChatAnthropic
import anthropic
import streamlit as st
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    add_message,
    analyze_review,
    ask_chain_stream,
    ask_claude_stream,
    ask_with_tools,
    auth_sign_in,
    auth_sign_out,
    auth_sign_up,
    build_system_prompt,
    calculate_cost,
    db_delete_room,
    db_load_messages,
    db_save_message,
    generate_screen,
    limit_messages,
    make_review_llm,
    make_screen_llm,
    make_tool_llm,
    personas,
)

st.set_page_config(page_title="AI Chat Studio", page_icon="💬")

ROOM = "web"


def render_block(block):
    if block.type == "metric":
        st.metric(block.label, block.value)
    elif block.type == "list":
        st.write("**" + block.title + "**")
        for item in block.items:
            st.write("- " + item)
    elif block.type == "table":
        rows = []
        for row in block.rows:
            rows.append(dict(zip(block.columns, row)))
        st.table(rows)


def render_screen(screen):
    st.subheader(screen.title)
    for block in screen.blocks:
        render_block(block)


client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=st.secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
review_llm = make_review_llm(llm)
tool_llm = make_tool_llm(llm)
screen_llm = make_screen_llm(
    ChatAnthropic(
        model="claude-haiku-5-5",
        api_key=st.secrets["ANTHROPIC_API_KEY"],
        max_tokens=2000,
    )
)

st.title("AI Chat Studio Python")
st.caption("Claude와 대화하는 챗봇입니다. 아래 입력창에 메시지를 입력해 대화를 시작해 보세요.")

# 방문자마다 Supabase 클라이언트를 하나씩 만듭니다. (모두가 함께 쓰면 로그인 상태가 섞입니다.)
if "supabase" not in st.session_state:
    st.session_state["supabase"] = create_client(
        st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_PUBLISHABLE_KEY"]
    )
supabase = st.session_state["supabase"]

if "user_id" not in st.session_state:
    st.session_state["user_id"] = None

if "email" not in st.session_state:
    st.session_state["email"] = ""

# 로그인하지 않았으면 로그인 화면만 보여 주고 여기서 멈춥니다.
if st.session_state["user_id"] is None:
    st.subheader("로그인")

    with st.form("login_form"):
        login_email = st.text_input("이메일")
        login_password = st.text_input("비밀번호 (6자 이상)", type="password")
        col_login, col_signup = st.columns(2)
        login_clicked = col_login.form_submit_button("로그인")
        signup_clicked = col_signup.form_submit_button("회원가입")

    if login_clicked or signup_clicked:
        if login_email.strip() == "" or login_password == "":
            st.error("이메일과 비밀번호를 모두 입력해 주세요.")
        else:
            try:
                if signup_clicked:
                    new_user_id = auth_sign_up(supabase, login_email.strip(), login_password)
                else:
                    new_user_id = auth_sign_in(supabase, login_email.strip(), login_password)
            except AuthError as e:
                st.error(f"로그인(가입)에 실패했어요: {e}")
            else:
                st.session_state["user_id"] = new_user_id
                st.session_state["email"] = login_email.strip()
                st.rerun()

    st.stop()

# 로그인한 뒤 처음 한 번, 내 대화 기록을 DB에서 불러옵니다.
if "messages" not in st.session_state:
    try:
        st.session_state["messages"] = db_load_messages(supabase, ROOM)
    except APIError as e:
        st.session_state["messages"] = []
        st.warning(f"기록을 불러오지 못했어요: {e}")

if "total_cost" not in st.session_state:
    st.session_state["total_cost"] = 0

if "total_input" not in st.session_state:
    st.session_state["total_input"] = 0

if "total_output" not in st.session_state:
    st.session_state["total_output"] = 0

with st.sidebar:
    st.caption(f"로그인: {st.session_state['email']}")

    if st.button("로그아웃"):
        auth_sign_out(supabase)
        st.session_state["user_id"] = None
        st.session_state["email"] = ""
        st.session_state.pop("messages", None)
        st.session_state["total_cost"] = 0
        st.session_state["total_input"] = 0
        st.session_state["total_output"] = 0
        st.rerun()

    mode = st.radio("화면", ["대화", "후기 분석", "화면 구성", "도구 사용"])

    st.header("챗봇 성격")
    persona_name = st.selectbox("성격을 고르세요", list(personas))

    engine = st.selectbox("엔진", ["Anthropic SDK", "LangChain"])

    limit_on = st.checkbox("기록 제한 사용", value=True)
    if limit_on:
        max_pairs = st.slider("보낼 최근 대화 수 (질문·답 쌍)", 1, 10, 3)
    else:
        max_pairs = None

    st.header("내 정보와 자료")
    user_name = st.text_input("내 이름 (선택)")
    reference = st.text_area("참고 자료 (선택)", height=150)
    st.caption(f"자료 글자 수: {len(reference)}")

    if len(reference) > 3000:
        st.warning("자료가 길면 질문할 때마다 비용이 커져요. 꼭 필요한 내용만 남겨 주세요.")

# 후기 분석 화면: 양식(Review)에 맞춰 정리된 결과를 칸으로 보여 줍니다.
if mode == "후기 분석":
    st.subheader("상품 후기 분석")
    review_text = st.text_area("후기를 붙여 넣으세요", height=150)

    if st.button("분석하기"):
        try:
            review, in_tokens, out_tokens, message = analyze_review(review_llm, review_text)
        except anthropic.APIError as e:
            st.error(f"Claude 호출 중 오류가 났어요: {e}")
        else:
            if review is None:
                st.warning(message)
            else:
                col_sentiment, col_score = st.columns(2)
                col_sentiment.metric("감정", review.sentiment)
                col_score.metric("점수", f"{review.score} / 5")

                st.write("**좋은 점**")
                if len(review.good_points) == 0:
                    st.caption("없음")
                for point in review.good_points:
                    st.write("- " + point)

                st.write("**아쉬운 점**")
                if len(review.bad_points) == 0:
                    st.caption("없음")
                for point in review.bad_points:
                    st.write("- " + point)

                st.caption(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")

    st.stop()

# 화면 구성: Claude가 쓴 주문서(Screen)를 숫자 칸, 목록, 표로 그립니다.
if mode == "화면 구성":
    st.subheader("화면 구성")
    st.caption("원하는 내용을 적으면 Claude가 숫자 칸, 목록, 표로 화면을 구성해 줍니다.")
    screen_request = st.text_area("무엇을 보여 드릴까요?", height=120)

    if st.button("화면 만들기"):
        try:
            screen, in_tokens, out_tokens, message = generate_screen(screen_llm, screen_request)
        except anthropic.APIError as e:
            st.error(f"Claude 호출 중 오류가 났어요: {e}")
        else:
            if screen is None:
                st.warning(message)
            else:
                render_screen(screen)
                if message != "":
                    st.info(message)
                st.caption(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")

    st.stop()

# 도구 사용: Claude가 부탁한 도구를 우리가 실행하고, 결과를 본 Claude가 답합니다.
if mode == "도구 사용":
    st.subheader("도구 사용")
    st.caption("곱셈이나 글자 수 세기처럼 도구가 필요한 질문을 해 보세요.")
    tool_question = st.text_area("무엇이 궁금하세요?", height=100)

    if st.button("물어보기"):
        if tool_question.strip() == "":
            st.warning("질문이 비어 있어요.")
        else:
            try:
                answer, steps, in_tokens, out_tokens = ask_with_tools(tool_llm, tool_question.strip())
            except anthropic.APIError as e:
                st.error(f"Claude 호출 중 오류가 났어요: {e}")
            else:
                if len(steps) == 0:
                    st.caption("이 질문에는 도구를 쓰지 않았어요.")
                else:
                    st.write("**실행한 도구**")
                    for step in steps:
                        if step["ok"]:
                            st.write(f"- `{step['name']}({step['args']})` → {step['result']}")
                        else:
                            st.write(f"- `{step['name']}({step['args']})` → (실패) {step['result']}")

                st.write("**답**")
                st.write(answer)
                st.caption(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")

    st.stop()

# 지난 대화를 먼저 그립니다.
for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

prompt = st.chat_input("메시지를 입력하세요")

# 새 질문은 지난 대화 아래에서 처리합니다.
if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        add_message(st.session_state["messages"], "user", question)

        with st.chat_message("user"):
            st.write(question)

        system_prompt = build_system_prompt(
            personas[persona_name], user_name.strip(), reference.strip()
        )
        usage = {}
        answer = ""
        error_message = ""

        try:
            with st.chat_message("assistant"):

                to_send = limit_messages(st.session_state.messages, max_pairs)

                if engine == "LangChain":
                    stream = ask_chain_stream(llm, to_send, system_prompt, usage=usage)
                else:
                    stream = ask_claude_stream(client, to_send, system_prompt, usage=usage)

                answer = st.write_stream(stream)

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
        elif answer == "":
            st.session_state["messages"].pop()
            st.warning("답이 비어 있어요. 방금 질문은 취소되었습니다.")
        else:
            add_message(st.session_state["messages"], "assistant", answer)

            try:
                db_save_message(supabase, st.session_state["user_id"], ROOM, "user", question)
                db_save_message(supabase, st.session_state["user_id"], ROOM, "assistant", answer)
            except APIError as e:
                st.warning(f"DB 저장에 실패했어요. 이 대화는 다음에 불러오지 못할 수 있어요: {e}")

            cost = calculate_cost(usage["input_tokens"], usage["output_tokens"])
            st.session_state["total_cost"] = st.session_state["total_cost"] + cost
            st.session_state["total_input"] = st.session_state["total_input"] + usage["input_tokens"]
            st.session_state["total_output"] = st.session_state["total_output"] + usage["output_tokens"]

with st.sidebar:
    st.header("대화 정보")

    if st.button("대화 기록 지우기"):
        try:
            db_delete_room(supabase, ROOM)
        except APIError as e:
            st.error(f"기록을 지우지 못했어요: {e}")
        else:
            st.session_state["messages"] = []
            st.session_state["total_cost"] = 0
            st.session_state["total_input"] = 0
            st.session_state["total_output"] = 0
            st.rerun()

    col1, col2 = st.columns(2)
    col1.metric("메시지 개수", len(st.session_state["messages"]))
    col2.metric("누적 비용", f"${st.session_state['total_cost']:.8f}")

    st.write(f"누적 입력 Token: {st.session_state['total_input']}")
    st.write(f"누적 출력 Token: {st.session_state['total_output']}")
    st.caption("새로고침(F5)하면 로그인이 풀립니다. 대화는 저장되어 있어서 다시 로그인하면 불러옵니다.")
```

```bash
streamlit run streamlit_app.py
```

확인 순서와 예상 결과:

1. 로그인하면 사이드바 `화면` 선택지가 **대화 / 후기 분석 / 화면 구성 / 도구 사용** 네 개로 보입니다.
2. **도구 사용**을 고르면 소제목, 안내 글, 입력칸, **물어보기** 버튼이 나오고 대화 입력창은 사라집니다.
3. 입력칸을 비우고 누르면 노란 안내 `질문이 비어 있어요.`가 나옵니다.
4. `17 곱하기 23은 얼마야?`를 입력하고 누르면 **실행한 도구**에 `multiply({'a': 17, 'b': 23}) → 391`, **답**에 Claude의 문장, 맨 아래에 Token이 나옵니다. (문장은 달라집니다.)
5. `오늘 기분이 어때?`를 물으면 `이 질문에는 도구를 쓰지 않았어요.`가 나오고 답만 나옵니다.
6. **대화**로 돌아가면 이전처럼 동작합니다.

가짜 함수로 화면 전환, 빈 질문 안내, 도구 실행 기록 표시, 실패한 도구 표시, 도구 없는 질문, 오류 처리, 대화로 복귀를 시험해 확인했습니다. 실제 Claude 응답은 요청에 따라 달라집니다.

| 증상                                               | 원인과 해결                                                  |
| -------------------------------------------------- | ------------------------------------------------------------ |
| `ImportError: cannot import name 'ask_with_tools'` | `chatbot.py`에 함수를 추가하지 않았거나 저장하지 않았습니다. |
| `NameError: name 'tool_llm' is not defined`        | ②의 `tool_llm = make_tool_llm(llm)` 줄이 빠졌습니다.         |
| 선택지에 `도구 사용`이 없음                        | ③의 `st.radio(...)` 줄을 확인합니다.                         |
| 도구 사용 화면 아래에 대화창이 같이 보임           | ④ 블록 끝의 `st.stop()`이 빠졌습니다.                        |

### 실습 7. 안전장치: `scripts/tool_safety_test.py`

Claude는 대체로 잘 쓰지만 가끔 이런 쪽지를 쓸 수 있습니다. 지금까지의 코드는 모두 오류로 앱이 멈춥니다. 어떻게 처리할지 정해 둡니다.

| 문제                              | 처리                                                               |
| --------------------------------- | ------------------------------------------------------------------ |
| 없는 도구를 부탁함 (`delete_all`) | "알 수 없는 도구예요"라는 **결과 쪽지**를 돌려줍니다.              |
| 값이 이상함 (`a`에 "열")          | "실행하지 못했어요"라는 결과 쪽지를 돌려줍니다.                    |
| 쪽지가 너무 많음                  | 한 번에 **5개까지만** 실행하고, 나머지는 건너뛴 사실을 돌려줍니다. |
| 최종 답이 비어 있음               | "답을 만들지 못했어요"라는 안내를 보여 줍니다.                     |

핵심은 **오류도 "결과 쪽지"로 돌려준다**는 것입니다. Claude는 모든 부탁 쪽지에 결과를 받아야 하고, 쪽지가 5개를 넘어도 모든 쪽지에 결과 쪽지를 하나씩 만듭니다. 실패했다고 알려 주면 Claude가 사용자에게 사정을 설명할 수 있습니다.

`chatbot.py`의 `ask_with_tools`를 통째로 지우고 아래 두 함수로 바꿉니다. 이것으로 `chatbot.py`의 도구 부분은 최종 모양이 됩니다. (`multiply`, `count_chars`, `tools_by_name`, `make_tool_llm`, `get_message_text`는 그대로 둡니다.)

```python
def run_tool_call(call):
    # 쪽지 한 장을 안전하게 실행합니다. 돌려주는 값: (결과 글자, 성공 여부)
    tool_obj = tools_by_name.get(call["name"])
    if tool_obj is None:
        return f"알 수 없는 도구예요: {call['name']}", False

    try:
        result = tool_obj.invoke(call["args"])
    except Exception as e:
        return f"도구를 실행하지 못했어요 ({type(e).__name__})", False

    return str(result), True


def ask_with_tools(tool_llm, question, max_calls=5):
    # 돌려주는 값: (최종 답, 도구 실행 기록 목록, 입력 Token, 출력 Token)
    messages = [HumanMessage(question)]

    first = tool_llm.invoke(messages)
    messages.append(first)
    in_tokens = first.usage_metadata["input_tokens"]
    out_tokens = first.usage_metadata["output_tokens"]

    steps = []
    if len(first.tool_calls) == 0:
        return get_message_text(first), steps, in_tokens, out_tokens

    for number, call in enumerate(first.tool_calls):
        if number >= max_calls:
            result, ok = f"한 번에 {max_calls}개까지만 실행해서 이 요청은 건너뛰었어요.", False
        else:
            result, ok = run_tool_call(call)

        steps.append({"name": call["name"], "args": call["args"], "result": result, "ok": ok})
        status = "success" if ok else "error"
        messages.append(ToolMessage(content=result, tool_call_id=call["id"], status=status))

    final = tool_llm.invoke(messages)
    in_tokens = in_tokens + final.usage_metadata["input_tokens"]
    out_tokens = out_tokens + final.usage_metadata["output_tokens"]

    answer = get_message_text(final)
    if answer == "":
        answer = "도구 결과를 받았지만 답을 만들지 못했어요."
    return answer, steps, in_tokens, out_tokens
```

실행 기록(`steps`)에 `"ok"` 칸이 새로 생겼습니다. 성공이면 `True`입니다. 웹 앱은 실습 6의 최종 코드처럼 실패한 도구를 `(실패)`로 표시합니다.

Claude를 부르지 않고, 쪽지를 일부러 이상하게 쓰는 **가짜 Claude**로 시험합니다. `scripts/tool_safety_test.py`를 만듭니다.

```python
# 도구 안전장치 시험: Claude를 부르지 않고 가짜 Claude로 시험합니다 (터미널 실습)

from langchain_core.messages import AIMessage
from chatbot import ask_with_tools, run_tool_call

print("[1] 도구 한 장씩 실행해 보기")
cases = [
    {"name": "multiply", "args": {"a": 17, "b": 23}},
    {"name": "delete_all", "args": {}},
    {"name": "multiply", "args": {"a": "열", "b": 23}},
]
for call in cases:
    result, ok = run_tool_call(call)
    print(f" {call['name']}({call['args']}) -> {result} / 성공: {ok}")


class FakeToolLLM:
    # Claude인 척하는 가짜입니다. 처음에는 정해 둔 쪽지를 쓰고, 결과를 받으면 짧게 답합니다.
    def __init__(self, calls):
        self.calls = calls

    def invoke(self, messages):
        usage = {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15}
        if len(messages) == 1:
            return AIMessage(content="", tool_calls=self.calls, usage_metadata=usage)

        last = messages[-1]
        return AIMessage(content=f"마지막 결과: {last.content} ({last.status})", usage_metadata=usage)


print("\n[2] 없는 도구를 부탁하는 가짜 Claude")
fake = FakeToolLLM([{"name": "delete_all", "args": {}, "id": "t1"}])
answer, steps, _, _ = ask_with_tools(fake, "아무거나")
print("답:", answer)
print("기록:", steps)

print("\n[3] 쪽지를 7장 쓰는 가짜 Claude (한 번에 5개까지만)")
calls = []
for number in range(7):
    calls.append({"name": "multiply", "args": {"a": number, "b": 2}, "id": f"t{number}"})
fake = FakeToolLLM(calls)
answer, steps, _, _ = ask_with_tools(fake, "아무거나")
print("실행 성공 개수:", len([s for s in steps if s["ok"]]))
print("건너뜀:", [s["result"] for s in steps if not s["ok"]])
```

```bash
python -m scripts.tool_safety_test
python -m scripts.tool_func_test
```

예상 결과 (`tool_safety_test`는 Claude를 부르지 않아 항상 같고, 같은 코드를 실행해 확인했습니다.)

```text
[1] 도구 한 장씩 실행해 보기
 multiply({'a': 17, 'b': 23}) -> 391 / 성공: True
 delete_all({}) -> 알 수 없는 도구예요: delete_all / 성공: False
 multiply({'a': '열', 'b': 23}) -> 도구를 실행하지 못했어요 (ValidationError) / 성공: False

[2] 없는 도구를 부탁하는 가짜 Claude
답: 마지막 결과: 알 수 없는 도구예요: delete_all (error)
기록: [{'name': 'delete_all', 'args': {}, 'result': '알 수 없는 도구예요: delete_all', 'ok': False}]

[3] 쪽지를 7장 쓰는 가짜 Claude (한 번에 5개까지만)
실행 성공 개수: 5
건너뜀: ['한 번에 5개까지만 실행해서 이 요청은 건너뛰었어요.', '한 번에 5개까지만 실행해서 이 요청은 건너뛰었어요.']
```

두 번째 명령(`tool_func_test`)은 실제 Claude를 부르는 실습 5의 테스트라서, 안전장치를 넣은 뒤에도 **여전히 잘 되는지** 확인하는 용도입니다.

- [1]에서 오류가 나도 프로그램이 멈추지 않고 결과 글자로 돌아옵니다.
- [2]의 `(error)`는 결과 쪽지에 붙인 `status="error"` 표시입니다.
- [3]에서 7개 중 5개만 실행되고 2개는 건너뛴 이유가 기록됩니다.

| 증상                                              | 원인과 해결                                                                    |
| ------------------------------------------------- | ------------------------------------------------------------------------------ |
| `ImportError: cannot import name 'run_tool_call'` | 두 함수를 넣지 않았거나 저장하지 않았습니다.                                   |
| `KeyError: 'ok'` (웹 앱)                          | `chatbot.py`가 옛 `ask_with_tools`입니다. 실습 7의 코드로 바꿨는지 확인합니다. |
| `[3]`에서 성공 개수가 7                           | `if number >= max_calls:` 부분을 확인합니다.                                   |

### 자주 발생하는 오류

| 증상                                                              | 원인과 해결                                                                                                                   |
| ----------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `ModuleNotFoundError: No module named 'chatbot'`                  | `scripts/`의 파일을 `python scripts/이름.py`로 실행했습니다. `chatbot`을 쓰는 파일은 `python -m scripts.이름`으로 실행합니다. |
| `'StructuredTool' object is not callable`                         | 도구는 `multiply(2, 3)`이 아니라 `multiply.invoke({"a": 2, "b": 3})`로 실행합니다.                                            |
| 곱셈 질문인데 쪽지가 0장                                          | Claude가 직접 계산해 답했습니다. 정상일 수 있습니다.                                                                          |
| `BadRequestError ... tool_use ids were found without tool_result` | 모든 쪽지에 결과 쪽지를 돌려주지 않았거나, Claude의 쪽지(`first`)를 `messages`에 붙이지 않았습니다.                           |
| `KeyError: 'delete_all'` 같은 오류                                | 없는 도구를 `[...]`로 바로 찾았습니다. `.get(...)`으로 찾고 `None`이면 오류 결과를 돌려줍니다.                                |
| `ValidationError` (도구 실행 중)                                  | Claude가 보낸 값이 타입과 맞지 않습니다. `try/except`로 잡아서 오류 결과로 돌려줍니다.                                        |
| `NameError: name 'tool' is not defined`                           | `chatbot.py` 위쪽에 `from langchain_core.tools import tool`이 없습니다.                                                       |
| `KeyError: 'ok'`                                                  | `ask_with_tools`가 옛 모양입니다. `steps`에 `"ok"` 칸이 있는지 확인합니다.                                                    |
| `FileNotFoundError: .streamlit/secrets.toml`                      | 프로젝트 최상위 폴더에서 실행해야 합니다.                                                                                     |

### 확인 문제

**문제 1.** Tool Calling에서 Claude는 무엇을 하고, 우리 프로그램은 무엇을 합니까?

<details>
<summary>정답 보기</summary>

Claude는 **어떤 도구를 어떤 값으로 실행해 달라는 쪽지**(`tool_calls`)를 씁니다. 실제로 도구(함수)를 **실행하는 것은 우리 프로그램**입니다. Claude는 우리 컴퓨터 안의 함수를 직접 실행할 수 없습니다. 그래서 무엇을 실행할지도 우리가 통제할 수 있습니다.

</details>

**문제 2.** Claude가 도구를 고를 때 근거로 삼는 것은 무엇입니까?

<details>
<summary>정답 보기</summary>

도구의 **이름, 함수 설명(`"""..."""`), 받는 값의 타입 표시**입니다. 그래서 설명을 정확하게 써야 합니다.

</details>

**문제 3.** 도구를 실행한 뒤에 Claude를 한 번 더 부르는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

Claude의 첫 응답은 "도구를 실행해 주세요"라는 쪽지일 뿐 사용자에게 할 최종 답이 아닙니다. 도구 **결과를 `ToolMessage`로 돌려줘야** Claude가 그 결과를 보고 최종 답을 씁니다. Claude는 기억이 없으므로 이때 지금까지의 대화 목록(사람의 말, Claude의 쪽지, 결과 쪽지)을 순서대로 다시 보냅니다.

</details>

**문제 4.** `ToolMessage`의 `tool_call_id`는 왜 필요합니까?

<details>
<summary>정답 보기</summary>

쪽지가 여러 장일 때 **어느 부탁에 대한 결과인지 짝을 맞추기** 위해서입니다. 부탁 쪽지의 `id`를 결과 쪽지에 똑같이 적습니다. 결과가 빠진 부탁이 있으면 Claude가 오류를 냅니다.

</details>

**문제 5.** 없는 도구나 이상한 값이 와도 앱이 멈추지 않게 하려면 어떻게 합니까?

<details>
<summary>정답 보기</summary>

`tools_by_name.get(...)`으로 도구를 찾고 없으면 "알 수 없는 도구예요"를 결과로 돌려줍니다. 실행은 `try/except`로 감싸서 오류가 나도 "실행하지 못했어요"를 결과로 돌려줍니다. 두 경우 모두 **오류도 결과 쪽지로 돌려주고**(`status="error"`), 앱은 계속 진행합니다.

</details>

**문제 6.** `python -m scripts.tool_func_test`로 실행해야 하고 `python scripts/tool_func_test.py`로는 안 되는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

이 파일이 루트 폴더의 `chatbot.py`를 `from chatbot import ...`로 가져다 쓰기 때문입니다. `python scripts/...`로 실행하면 파이썬은 `scripts` 폴더 안만 찾아서 `chatbot`을 못 찾습니다. `-m`으로 실행하면 프로젝트 최상위 폴더부터 찾아서 `chatbot.py`를 찾을 수 있습니다.

</details>

### 핵심 정리

- Tool Calling은 Claude가 함수를 직접 실행하는 것이 아니라 **실행해 달라는 쪽지를 쓰고, 우리 프로그램이 실행하는** 방식입니다.
- 함수는 `@tool`로 도구가 되고, 이름·설명·타입이 Claude에게 전달됩니다. `bind_tools`로 도구 목록을 붙입니다.
- 한 바퀴는 **Claude 부탁 → 우리 실행 → 결과 돌려주기 → Claude 최종 답**이고, Claude를 두 번 부르므로 Token이 더 듭니다.
- 대화 목록(`messages`)은 사람의 말, Claude의 쪽지, 결과 쪽지를 **순서대로** 쌓고, `tool_call_id`로 부탁과 결과의 짝을 맞춥니다.
- Claude가 쓴 쪽지는 믿지 않고 **검증**합니다. 없는 도구, 이상한 값, 너무 많은 쪽지가 와도 오류도 결과 쪽지로 돌려줘서 앱이 멈추지 않게 합니다.
- 연습 파일은 `scripts/`에 모읍니다. `chatbot`을 쓰는 파일은 `python -m scripts.이름`으로 실행합니다.
- 다음 브랜치(34)는 여러 도구와 오류 처리입니다.
