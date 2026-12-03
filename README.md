## 34. 여러 도구와 오류 처리

> 브랜치: `34` / 학습 시간: 4시간

### 목표

- 도구 상자를 **5개**로 늘리고(곱하기, 글자 수, 더하기, 나누기, 지금 시각), Claude가 질문에 맞는 도구를 고르게 합니다.
- Claude가 **한 번에 쪽지를 여러 장** 쓰는 경우를 확인합니다.
- 앞 결과가 있어야 다음 부탁을 할 수 있는 경우를 위해, 쪽지가 없을 때까지 도는 **여러 바퀴**를 만듭니다.
- 도구가 **실패했을 때** Claude가 어떻게 설명하는지 확인합니다.
- 같은 부탁의 반복, 도구 실행 총량, 바퀴 수를 **제한**해서 비용이 끝없이 쌓이지 않게 합니다.
- 웹 앱의 "도구 사용" 화면에 바퀴 번호와 실패 표시를 보여 줍니다.

### 핵심 개념

| 개념                                    | 설명                                                                                                                                                                                         |
| --------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 도구 상자                               | 도구 목록(`tools`)입니다. Claude는 각 도구의 **이름과 설명**을 읽고 질문에 맞는 것을 고릅니다.                                                                                               |
| 받는 값이 없는 도구                     | `def get_time() -> str:`처럼 괄호가 빈 도구입니다. 쪽지의 값은 `{}`입니다.                                                                                                                   |
| 한 번에 여러 쪽지                       | 서로 상관없는 일이면 Claude가 한 응답에 쪽지를 **여러 장** 씁니다. ([Claude 문서: 병렬 도구 사용](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use))          |
| 앞 결과가 필요한 일                     | `(17+3)×5`는 `17+3`의 결과 `20`을 알아야 곱하기를 부탁할 수 있어서 쪽지가 **한 장씩 차례로** 옵니다.                                                                                         |
| 여러 바퀴                               | 쪽지 → 실행 → 결과 돌려주기를 **쪽지가 없는 답이 올 때까지** 반복합니다. 이 반복이 뒤에서 배울 에이전트의 기본 원리입니다.                                                                   |
| 쪽지마다 결과 하나                      | 도구 호출마다 `tool_call_id`가 맞는 `ToolMessage`가 하나씩 있어야 합니다. 빠지면 오류입니다. ([LangChain 문서](https://docs.langchain.com/oss/python/langchain/errors/INVALID_TOOL_RESULTS)) |
| 실패도 결과로 돌려준다                  | 도구가 실패해도 "실패했어요" 결과 쪽지(`status="error"`)를 돌려주면 Claude가 사용자에게 사정을 설명합니다.                                                                                   |
| `MAX_ROUNDS`(최대 바퀴 수)              | 바퀴를 무한히 돌지 않게 하는 상한입니다. 대문자 이름은 바꾸지 않는 값(상수)이라는 약속입니다.                                                                                                |
| `max_total_calls`                       | 질문 하나에 도구를 실행하는 총 횟수의 상한입니다.                                                                                                                                            |
| 같은 부탁 반복 방지                     | 도구 이름과 값을 이어 붙인 이름표(`key`)를 `seen` 목록표에 기록해서, 이미 실행한 부탁은 다시 실행하지 않고 앞의 결과를 알려 줍니다.                                                          |
| `as` (별명)                             | `from datetime import datetime as DateTime`처럼 이미 쓰는 이름과 겹치지 않게 별명을 붙입니다.                                                                                                |
| `timezone(timedelta(hours=9))`          | UTC보다 9시간 빠른 시간대, 즉 한국 시간입니다. 서버는 다른 나라 시간일 수 있어서 한국 시간으로 고정합니다.                                                                                   |
| `.strftime("%Y-%m-%d %H:%M")`           | 시각을 `2026-12-02 17:24` 같은 글자로 바꿉니다.                                                                                                                                              |
| `for 번호 in range(1, 6):`              | 번호를 1, 2, 3, 4, 5로 바꿔 가며 반복합니다. (끝 숫자는 포함되지 않습니다.)                                                                                                                  |
| `break`, `return`                       | `break`는 반복만 끝내고, `return`은 **함수 전체**를 끝냅니다.                                                                                                                                |
| `finished = False`                      | "정상적으로 끝났는지" 기억하는 표시(깃발)입니다.                                                                                                                                             |
| `if/elif/else`                          | 위에서부터 조건을 차례로 검사하고 **먼저 맞는 하나만** 실행합니다.                                                                                                                           |
| `status = "success" if ok else "error"` | `ok`가 `True`면 앞의 값, 아니면 뒤의 값을 고르는 한 줄 `if`입니다.                                                                                                                           |
| 가짜 Claude                             | `invoke`만 흉내 내는 시험용 클래스입니다. Claude를 부르지 않고 일부러 이상한 행동을 시험합니다.                                                                                              |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 34
git branch
```

예상 결과:

```text
On branch 33
nothing to commit, working tree clean
Switched to a new branch '34'
  01
  ...
  33
* 34
  main
```

### 실습 2. 도구 늘리기: `scripts/tool_more.py`

도구를 3개 늘려서 5개로 만들고, Claude 없이 직접 실행해 봅니다.

`chatbot.py` 위쪽 import에 한 줄을 추가합니다. (`from langchain_core.tools import tool` 바로 위)

```python
from datetime import datetime as DateTime, timedelta, timezone
```

`chatbot.py`에서 `tools = [multiply, count_chars]` 줄을 아래로 통째로 바꿉니다. `tools_by_name`을 만드는 `for t in tools:` 반복은 그대로 둡니다.

```python
@tool
def add(a: int, b: int) -> int:
    """두 정수를 더합니다."""
    return a + b


@tool
def divide(a: float, b: float) -> float:
    """첫 번째 수를 두 번째 수로 나눕니다."""
    return a / b


@tool
def get_time() -> str:
    """지금 한국 시각을 알려 줍니다."""
    korea = timezone(timedelta(hours=9))
    return DateTime.now(korea).strftime("%Y-%m-%d %H:%M")


tools = [multiply, count_chars, add, divide, get_time]
```

`divide`에는 일부러 `0` 검사를 넣지 않았습니다. `1 ÷ 0`은 파이썬이 `ZeroDivisionError`를 내고, 브랜치 33의 `run_tool_call`이 그 오류를 **실패 결과**로 바꿔 줍니다.

`scripts/tool_more.py`를 만듭니다.

```python
# 늘어난 도구 상자를 직접 실행해 보기 (API 호출 없음)

from chatbot import run_tool_call, tools

print("[도구 상자]")
for t in tools:
    print(f" - {t.name}: {t.description}")

print("\n[직접 실행]")
calls = [
    {"name": "add", "args": {"a": 17, "b": 3}},
    {"name": "divide", "args": {"a": 10, "b": 4}},
    {"name": "divide", "args": {"a": 1, "b": 0}},
    {"name": "get_time", "args": {}},
]
for call in calls:
    result, ok = run_tool_call(call)
    print(f" {call['name']}({call['args']}) -> {result} / 성공: {ok}")
```

`chatbot`을 쓰는 파일이라 `-m` 방식으로 실행합니다.

```bash
python -m scripts.tool_more
```

예상 결과 (`get_time`의 시각만 실행할 때마다 다르고, 나머지는 제 환경에서 같은 코드를 실행해 확인했습니다.)

```text
[도구 상자]
 - multiply: 두 정수를 곱합니다.
 - count_chars: 글자 수를 셉니다. 공백도 한 글자로 셉니다.
 - add: 두 정수를 더합니다.
 - divide: 첫 번째 수를 두 번째 수로 나눕니다.
 - get_time: 지금 한국 시각을 알려 줍니다.

[직접 실행]
 add({'a': 17, 'b': 3}) -> 20 / 성공: True
 divide({'a': 10, 'b': 4}) -> 2.5 / 성공: True
 divide({'a': 1, 'b': 0}) -> 도구를 실행하지 못했어요 (ZeroDivisionError) / 성공: False
 get_time({}) -> 2026-12-02 17:24 / 성공: True
```

- 도구가 5개로 늘었고, Claude는 각 도구의 **설명**을 읽고 고릅니다.
- `1 ÷ 0`은 프로그램이 멈추지 않고 **실패 결과**로 돌아옵니다.
- 받는 값이 없는 `get_time`은 `args`를 `{}`로 줍니다.

| 증상                                              | 원인과 해결                                                            |
| ------------------------------------------------- | ---------------------------------------------------------------------- |
| `ImportError: cannot import name 'run_tool_call'` | 브랜치 33의 `chatbot.py`가 아닙니다. `git branch`로 34인지 확인합니다. |
| `NameError: name 'DateTime' is not defined`       | `chatbot.py` 위쪽 import 줄을 빠뜨렸습니다.                            |
| `tools` 목록에 새 도구가 안 보임                  | `tools = [...]` 줄을 바꾸지 않았습니다.                                |
| `ModuleNotFoundError: No module named 'chatbot'`  | `python -m scripts.tool_more`로 실행합니다.                            |

### 질문과 답변

**Q. (채용 공고 캡처를 보여 주며) 여기서 잠깐 엉뚱한 질문인데, 이거를 보면 UI를 개발할 수 있어야 한다고 하는데 지금 필요한가?**

A. 이 과정에는 필요하지 않습니다. 공고의 세 줄은 PyTorch 모델 설계와 ONNX 추론 최적화, 산업용 비전 AI 프로그램 유지보수, Python GUI(Tkinter, PyQt) 기반 라이브러리와 실행 파일 제작입니다. 이 과정에서 만드는 화면은 Streamlit(웹 브라우저에서 보이는 화면)이고, Tkinter와 PyQt는 컴퓨터에서 직접 실행하는 **데스크톱 프로그램 화면**이라 종류가 다릅니다. 방향도 다릅니다. 공고는 카메라 영상을 분석하는 **비전 AI** 쪽이고, 이 과정은 Claude API로 대화, 도구, 검색, 에이전트를 만드는 **LLM 앱** 쪽입니다. 수강생은 코딩 경험이 없는 일반인이라 Streamlit만으로도 벅차고, 기술 스택을 바꾸는 일이라 승인 없이는 넣지 않습니다. 같은 일자리를 노린다면 이 과정을 마친 뒤 PyTorch와 ONNX 기본, Tkinter 순서로 따로 배우면 됩니다.

**Q. ONNX가 뭐지?**

A. AI 모델을 담는 **공용 파일 형식**입니다. (Open Neural Network Exchange) 워드 문서를 PDF로 바꾸면 어떤 컴퓨터에서든 열리듯, AI 모델의 PDF 같은 것입니다. 모델은 보통 PyTorch 같은 도구로 만들고 **학습**하는데, 공장 장비 PC처럼 가벼워야 하는 곳에서는 PyTorch를 통째로 쓰기 무겁습니다. 그래서 학습이 끝난 모델을 ONNX 파일로 변환해 가볍고 빠른 실행 도구로 돌립니다. 공고의 "추론 최적화"는 다 배운 모델로 현장에서 반복해서 답을 내는 **추론**을 빠르고 가볍게 만드는 일입니다. 우리는 Claude를 API로 부르고 모델은 Anthropic의 서버에서 돌아가므로, 모델 파일을 내 컴퓨터에서 돌릴 때 필요한 ONNX는 이 과정과 거의 관계가 없습니다.

**Q. PyTorch는 뭐지? 좀 이해하기 쉽게 설명해줘.**

A. AI 모델을 **직접 만들고 가르치는** 파이썬 도구입니다. 요리에 비유하면 PyTorch는 "요리사를 키우는 주방과 도구 세트", AI 모델은 "요리사", 학습은 "요리 연습", 추론은 "손님에게 내는 요리"입니다. 불량품 사진을 알아맞히는 AI를 만든다면 모델의 뼈대를 만들고, 정상과 불량 사진을 많이 보여 주며 틀리면 조금씩 고치는 과정을 반복(학습)한 뒤, 다 익힌 모델을 ONNX 같은 형식으로 변환해 현장에서 씁니다. 우리 과정은 이미 만들어진 Claude를 **빌려 쓰는** 쪽이라 요리사를 키우지 않고 완성된 요리사에게 주문하는 식당 운영에 가깝습니다. PyTorch는 수학, 많은 자료, 성능 좋은 컴퓨터(GPU)가 필요해서 배우는 범위가 훨씬 넓고, 이 과정에서는 쓰지 않습니다.

**Q. `python -m scripts.tool_more`를 잘 모르겠어.**

A. 하는 방법은 세 단계입니다. (1) 터미널을 엽니다. 맨 앞에 `(.venv)`, 맨 끝에 `(34)`가 보여야 합니다. (2) `python -m scripts.tool_more`를 그대로 입력하고 `Enter`를 칩니다. 띄어쓰기는 `python` `-m` `scripts.tool_more` 세 덩어리이고, `scripts`와 `tool_more` 사이는 **점(.)**이며 `.py`는 붙이지 않습니다. (3) 결과가 나옵니다. 이 명령은 `scripts` 폴더의 `tool_more.py`를 **실행하라**는 뜻입니다. `python scripts/tool_more.py`로 쓰면 `chatbot.py`를 못 찾아서 오류가 나므로, `chatbot`을 쓰는 파일은 `python -m scripts.이름`이라고 기억하면 됩니다. (브랜치 33의 질문과 답변에도 같은 설명이 있습니다.)

| 증상                                             | 해결                                                                          |
| ------------------------------------------------ | ----------------------------------------------------------------------------- |
| `No module named scripts.tool_more`              | `scripts` 폴더 안에 `tool_more.py`가 없습니다. 파일 이름과 위치를 확인합니다. |
| `ModuleNotFoundError: No module named 'chatbot'` | `-m`을 빼고 입력했거나 프로젝트 최상위 폴더가 아닙니다.                       |
| `ImportError: cannot import name ...`            | `chatbot.py`에 이번에 추가한 코드를 넣지 않았거나 저장하지 않았습니다.        |

### 실습 3. 한 번에 쪽지 여러 장: `scripts/tool_many.py`

Claude에게 도구 5개를 보여 주고, 질문마다 쪽지가 몇 장, 어떤 도구로 오는지 봅니다. 도구는 아직 실행하지 않습니다.

| 질문                                  | 예상되는 쪽지                                      |
| ------------------------------------- | -------------------------------------------------- |
| 일이 둘 ("곱하기와 글자 수를 둘 다")  | 한 번에 **2장** (서로 상관없는 일이라 동시에 부탁) |
| 받는 값이 없는 일 ("지금 몇 시야?")   | `get_time` 1장, 값은 `{}`                          |
| 앞 결과가 있어야 하는 일 ("(17+3)×5") | 먼저 `add` **1장**만                               |

```python
# Claude에게 도구 5개를 보여 주고, 한 번에 쪽지가 몇 장 오는지 보기 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import make_tool_llm

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
tool_llm = make_tool_llm(llm)

questions = [
    "17 곱하기 23과 '안녕 파이썬'의 글자 수를 알려 줘.",
    "지금 몇 시야?",
    "10을 4로 나누면 얼마야?",
    "(17 + 3) × 5는 얼마야?",
]

for question in questions:
    print("\n==============================")
    print("질문:", question)

    try:
        answer = tool_llm.invoke(question)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    print("쪽지 개수:", len(answer.tool_calls))
    for call in answer.tool_calls:
        print(" - 도구:", call["name"], "/ 값:", call["args"])
```

```bash
python -m scripts.tool_many
```

예상 결과 (Claude를 실제로 호출하므로 달라질 수 있습니다. 도구 5개가 Claude에게 정상적으로 전달되는 것까지는 확인했고, 실제 응답은 예상입니다.)

```text
질문: 17 곱하기 23과 '안녕 파이썬'의 글자 수를 알려 줘.
쪽지 개수: 2
 - 도구: multiply / 값: {'a': 17, 'b': 23}
 - 도구: count_chars / 값: {'text': '안녕 파이썬'}

질문: 지금 몇 시야?
쪽지 개수: 1
 - 도구: get_time / 값: {}

질문: 10을 4로 나누면 얼마야?
쪽지 개수: 1
 - 도구: divide / 값: {'a': 10, 'b': 4}

질문: (17 + 3) × 5는 얼마야?
쪽지 개수: 1
 - 도구: add / 값: {'a': 17, 'b': 3}
```

- 첫 질문은 서로 상관없는 일이라 쪽지가 **2장** 올 수 있습니다.
- 마지막 질문은 `add`만 오고 `multiply`는 오지 않는 것이 핵심입니다. 곱하기는 `20`이라는 결과를 알아야 부탁할 수 있어서, 이 단계에서는 부탁이 끝까지 이어지지 못합니다. 실습 4에서 해결합니다.

| 증상                                              | 원인과 해결                                                        |
| ------------------------------------------------- | ------------------------------------------------------------------ |
| `ImportError: cannot import name 'make_tool_llm'` | 브랜치 33 이후의 `chatbot.py`가 아닙니다. 브랜치를 확인합니다.     |
| `FileNotFoundError: .streamlit/secrets.toml`      | 프로젝트 최상위 폴더에서 실행합니다.                               |
| 쪽지 개수가 모두 0                                | Claude가 직접 계산해 글로 답한 경우입니다. 한 번 더 실행해 봅니다. |

### 실습 4. 여러 바퀴 돌리기: `scripts/tool_rounds.py`

`(17 + 3) × 5`는 한 번에 풀 수 없습니다.

| 바퀴 | 일어나는 일                                                           |
| ---- | --------------------------------------------------------------------- |
| 1    | Claude: "17+3을 계산해 주세요" → 우리: 실행, 결과 `20`                |
| 2    | Claude: (`20`을 보고) "20×5를 계산해 주세요" → 우리: 실행, 결과 `100` |
| 3    | Claude: 더 부탁할 게 없음 → **최종 답** "100입니다"                   |

쪽지가 없는 답이 올 때까지 도는 반복입니다. Claude가 계속 부탁만 하면 비용만 쌓이므로 `MAX_ROUNDS`로 최대 바퀴 수를 정합니다.

```python
# 결과를 보고 또 부탁하는 여러 바퀴 돌리기 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, ToolMessage
from chatbot import make_tool_llm, run_tool_call

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
tool_llm = make_tool_llm(llm)

MAX_ROUNDS = 5

questions = [
    "(17 + 3) × 5는 얼마야?",
    "17 곱하기 23과 '안녕 파이썬'의 글자 수를 알려 줘.",
]

for question in questions:
    print("\n==============================")
    print("질문:", question)

    messages = [HumanMessage(question)]
    finished = False

    try:
        for round_number in range(1, MAX_ROUNDS + 1):
            reply = tool_llm.invoke(messages)
            messages.append(reply)

            if len(reply.tool_calls) == 0:
                print(f"\n[바퀴 {round_number}] 쪽지가 없어요. 이제 최종 답입니다.")
                print("최종 답:", reply.content)
                finished = True
                break

            print(f"\n[바퀴 {round_number}] 쪽지 {len(reply.tool_calls)}장")
            for call in reply.tool_calls:
                result, ok = run_tool_call(call)
                print(f"  실행: {call['name']}({call['args']}) -> {result}")
                messages.append(ToolMessage(content=result, tool_call_id=call["id"]))
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    if not finished:
        print(f"\n{MAX_ROUNDS}바퀴를 돌아도 끝나지 않아서 멈췄어요.")
```

```bash
python -m scripts.tool_rounds
```

예상 결과 (Claude의 실제 응답이라 문장은 달라질 수 있습니다. 반복 흐름은 가짜 Claude로 시험해 확인했고, 실제 응답은 예상입니다.)

```text
질문: (17 + 3) × 5는 얼마야?

[바퀴 1] 쪽지 1장
  실행: add({'a': 17, 'b': 3}) -> 20

[바퀴 2] 쪽지 1장
  실행: multiply({'a': 20, 'b': 5}) -> 100

[바퀴 3] 쪽지가 없어요. 이제 최종 답입니다.
최종 답: (17 + 3) × 5 = 100입니다.

질문: 17 곱하기 23과 '안녕 파이썬'의 글자 수를 알려 줘.

[바퀴 1] 쪽지 2장
  실행: multiply({'a': 17, 'b': 23}) -> 391
  실행: count_chars({'text': '안녕 파이썬'}) -> 6

[바퀴 2] 쪽지가 없어요. 이제 최종 답입니다.
최종 답: 17 × 23은 391이고, '안녕 파이썬'은 6글자입니다.
```

- 첫 질문은 **3바퀴**(쪽지, 쪽지, 최종 답)이고, 두 번째 바퀴의 `multiply`가 첫 번째 바퀴 결과 `20`을 값으로 받았습니다.
- 둘째 질문은 일이 둘이지만 서로 상관없어서 쪽지 2장이 한 바퀴에 처리됩니다.
- `messages`는 바퀴마다 계속 쌓입니다. 매번 전체를 다시 보내므로 바퀴가 늘수록 Token이 늘어납니다.
- 바퀴 수는 Claude가 정해서 실행할 때마다 다를 수 있습니다. Claude가 직접 계산하면 도구 없이 1바퀴에 끝납니다.

| 증상                                                              | 원인과 해결                                                                                   |
| ----------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| `BadRequestError ... tool_use ids were found without tool_result` | 한 바퀴의 모든 쪽지에 결과를 돌려줘야 합니다. `messages.append(...)`의 들여쓰기를 확인합니다. |
| `5바퀴를 돌아도 끝나지 않아서 멈췄어요.`                          | Claude가 계속 도구를 부탁하는 경우입니다. 질문을 바꿔 다시 해 봅니다.                         |
| `ModuleNotFoundError: No module named 'chatbot'`                  | `python -m scripts.tool_rounds`로 실행합니다.                                                 |

### 실습 5. 도구가 실패하면: `scripts/tool_fail.py`

계산기가 "0으로 나눌 수 없음"을 띄웠을 때, 비서(Claude)가 어떻게 반응해야 할까요?

| 만약                                    | 결과                                                  |
| --------------------------------------- | ----------------------------------------------------- |
| 실패를 숨기고 아무것도 안 돌려줌        | Claude는 결과를 받지 못해 오류로 멈춥니다.            |
| 프로그램이 멈춤                         | 사용자는 빨간 오류 화면을 봅니다.                     |
| **"실패했어요"라는 결과 쪽지를 돌려줌** | Claude가 사정을 읽고 사용자에게 쉬운 말로 설명합니다. |

4단계 코드를 `ask_rounds` 함수로 묶고, 결과 쪽지에 성공/실패 표시(`status`)를 붙입니다.

```python
# 도구가 실패했을 때 Claude가 어떻게 말하는지 보기 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, ToolMessage
from chatbot import make_tool_llm, run_tool_call, get_message_text

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
tool_llm = make_tool_llm(llm)

MAX_ROUNDS = 5


def ask_rounds(question):
    messages = [HumanMessage(question)]

    for round_number in range(1, MAX_ROUNDS + 1):
        reply = tool_llm.invoke(messages)
        messages.append(reply)

        if len(reply.tool_calls) == 0:
            print(f"\n[바퀴 {round_number}] 최종 답:", get_message_text(reply))
            return

        print(f"\n[바퀴 {round_number}] 쪽지 {len(reply.tool_calls)}장")
        for call in reply.tool_calls:
            result, ok = run_tool_call(call)
            mark = "성공" if ok else "실패"
            print(f"  실행: {call['name']}({call['args']}) -> {result} [{mark}]")

            status = "success" if ok else "error"
            messages.append(ToolMessage(content=result, tool_call_id=call["id"], status=status))

    print(f"\n{MAX_ROUNDS}바퀴를 돌아도 끝나지 않아서 멈췄어요.")


questions = [
    "1을 0으로 나누면 얼마야?",
    "10을 4로 나눈 값과, 1을 0으로 나눈 값을 둘 다 알려 줘.",
]

for question in questions:
    print("\n==============================")
    print("질문:", question)

    try:
        ask_rounds(question)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
```

```bash
python -m scripts.tool_fail
```

예상 결과 (Claude의 실제 응답이라 문장과 바퀴 수는 달라질 수 있습니다. 코드의 흐름은 가짜 Claude로 시험해 확인했고, 실제 응답은 예상입니다.)

```text
질문: 1을 0으로 나누면 얼마야?

[바퀴 1] 쪽지 1장
  실행: divide({'a': 1, 'b': 0}) -> 도구를 실행하지 못했어요 (ZeroDivisionError) [실패]

[바퀴 2] 최종 답: 0으로는 나눌 수 없어서 계산할 수 없어요.

질문: 10을 4로 나눈 값과, 1을 0으로 나눈 값을 둘 다 알려 줘.

[바퀴 1] 쪽지 2장
  실행: divide({'a': 10, 'b': 4}) -> 2.5 [성공]
  실행: divide({'a': 1, 'b': 0}) -> 도구를 실행하지 못했어요 (ZeroDivisionError) [실패]

[바퀴 2] 최종 답: 10 ÷ 4는 2.5이고, 1 ÷ 0은 계산할 수 없어요.
```

- 실패해도 프로그램이 멈추지 않고 바퀴가 이어집니다.
- Claude가 실패 쪽지를 읽고 사용자에게 알아듣는 말로 설명합니다.
- 일부만 실패해도 성공한 부분은 그대로 답합니다.
- Claude가 실패를 보고 같은 도구를 다시 부탁할 수도 있어서 `MAX_ROUNDS`가 필요합니다.

| 증상                                                 | 원인과 해결                                                |
| ---------------------------------------------------- | ---------------------------------------------------------- |
| `ImportError: cannot import name 'get_message_text'` | 브랜치 33의 `chatbot.py`가 아닙니다. 브랜치를 확인합니다.  |
| `ZeroDivisionError`로 프로그램이 멈춤                | `run_tool_call`을 거치지 않고 도구를 직접 실행했습니다.    |
| 답이 `[{'type': 'text', ...}]`처럼 보임              | `get_message_text(reply)` 대신 `reply.content`를 썼습니다. |

### 실습 6. `chatbot.py`로 정리와 웹 앱: `scripts/tool_chain_test.py`

여러 바퀴를 `chatbot.py`의 함수로 정리합니다. 돌려주는 값의 모양은 브랜치 33과 같고, 실행 기록에 `"round"`(몇 바퀴째인지)가 추가됩니다.

| 항목          | 브랜치 33                | 브랜치 34                                     |
| ------------- | ------------------------ | --------------------------------------------- |
| 바퀴 수       | 1바퀴 고정               | 쪽지가 없을 때까지, 최대 `max_rounds`(기본 5) |
| 실행 기록     | `name, args, result, ok` | `round, name, args, result, ok`               |
| 끝나지 않으면 | (해당 없음)              | "N바퀴를 돌아도 끝나지 않아서 멈췄어요."      |
| Token         | 2번 호출의 합계          | 모든 바퀴의 합계                              |

`chatbot.py`의 `ask_with_tools`를 통째로 지우고 아래로 바꿉니다. (실습 7에서 제한이 더해져 최종 모양이 됩니다. 최종 모양은 실습 7에 있습니다.)

```python
def ask_with_tools(tool_llm, question, max_rounds=5, max_calls=5):
    # 돌려주는 값: (최종 답, 도구 실행 기록 목록, 입력 Token, 출력 Token)
    messages = [HumanMessage(question)]
    steps = []
    in_tokens = 0
    out_tokens = 0

    for round_number in range(1, max_rounds + 1):
        reply = tool_llm.invoke(messages)
        messages.append(reply)
        in_tokens = in_tokens + reply.usage_metadata["input_tokens"]
        out_tokens = out_tokens + reply.usage_metadata["output_tokens"]

        if len(reply.tool_calls) == 0:
            answer = get_message_text(reply)
            if answer == "":
                answer = "답을 만들지 못했어요."
            return answer, steps, in_tokens, out_tokens

        for number, call in enumerate(reply.tool_calls):
            if number >= max_calls:
                result, ok = f"한 번에 {max_calls}개까지만 실행해서 이 요청은 건너뛰었어요.", False
            else:
                result, ok = run_tool_call(call)

            steps.append(
                {"round": round_number, "name": call["name"], "args": call["args"], "result": result, "ok": ok}
            )
            status = "success" if ok else "error"
            messages.append(ToolMessage(content=result, tool_call_id=call["id"], status=status))

    return f"{max_rounds}바퀴를 돌아도 끝나지 않아서 멈췄어요.", steps, in_tokens, out_tokens
```

`scripts/tool_chain_test.py`를 만듭니다.

```python
# chatbot.py의 여러 바퀴 함수 테스트 (터미널 실습)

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
    "(17 + 3) × 5는 얼마야?",
    "10을 4로 나눈 값과, 1을 0으로 나눈 값을 둘 다 알려 줘.",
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
        mark = "성공" if step["ok"] else "실패"
        print(f" 바퀴 {step['round']}: {step['name']}({step['args']}) -> {step['result']} [{mark}]")
    print("답:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
```

```bash
python -m scripts.tool_chain_test
```

예상 결과 (Claude를 실제로 부르므로 문장과 Token은 달라질 수 있습니다. 함수의 흐름은 가짜 Claude로 시험해 확인했고, 실제 응답은 예상입니다.)

```text
질문: (17 + 3) × 5는 얼마야?
 바퀴 1: add({'a': 17, 'b': 3}) -> 20 [성공]
 바퀴 2: multiply({'a': 20, 'b': 5}) -> 100 [성공]
답: (17 + 3) × 5 = 100입니다.
입력 NNNN Token, 출력 NNN Token

질문: 10을 4로 나눈 값과, 1을 0으로 나눈 값을 둘 다 알려 줘.
 바퀴 1: divide({'a': 10, 'b': 4}) -> 2.5 [성공]
 바퀴 1: divide({'a': 1, 'b': 0}) -> 도구를 실행하지 못했어요 (ZeroDivisionError) [실패]
답: 10 ÷ 4는 2.5이고, 1 ÷ 0은 계산할 수 없어요.
입력 NNNN Token, 출력 NNN Token

질문: 오늘 기분이 어때?
답: (보통의 대화 답)
입력 NNN Token, 출력 NN Token
```

웹 앱에서는 "도구 사용" 블록 안의 실행 기록 표시가 이렇게 바뀝니다. (실습 7까지 반영한 `streamlit_app.py`의 최종 전체 코드입니다.)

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
                        line = f"- 바퀴 {step['round']}: `{step['name']}({step['args']})` → "
                        if step["ok"]:
                            st.write(line + step["result"])
                        else:
                            st.write(line + "(실패) " + step["result"])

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

1. 로그인하고 사이드바 `화면`에서 **도구 사용**을 고릅니다.
2. `(17 + 3) × 5는 얼마야?`를 입력하고 **물어보기**를 누릅니다.
3. **실행한 도구**에 `바퀴 1: add(...) → 20`, `바퀴 2: multiply(...) → 100`이 나오고 **답**이 나옵니다. (Claude에 따라 바퀴 수는 다를 수 있습니다.)
4. 입력칸을 비우고 누르면 `질문이 비어 있어요.`가 나옵니다.
5. **대화**로 돌아가면 이전처럼 동작합니다.

가짜 함수로 바퀴 번호와 실패 표시, 빈 질문 안내, 오류 처리, 대화 화면 복귀를 시험해 확인했습니다. 실제 Claude 응답은 확인하지 못했습니다.

브랜치 33의 `scripts/tool_safety_test.py`를 다시 실행하면 [2]의 `기록:`에 `'round': 1`이 추가로 보입니다. 정상입니다. 실행 기록에 `round` 칸이 생겼기 때문입니다.

| 증상                           | 원인과 해결                                                              |
| ------------------------------ | ------------------------------------------------------------------------ |
| `KeyError: 'round'` (웹 앱)    | `chatbot.py`가 옛 `ask_with_tools`입니다. 새 함수로 바꿨는지 확인합니다. |
| 맨 아래 `return`이 항상 실행됨 | `if len(reply.tool_calls) == 0:` 블록의 `return` 들여쓰기를 확인합니다.  |
| 웹 앱에 바퀴 번호가 안 보임    | `for step in steps:` 부분을 고치지 않았거나 저장하지 않았습니다.         |

### 실습 7. 사용 제한: `scripts/tool_limit_test.py`

Claude가 같은 부탁을 계속 반복하거나 도구를 끝없이 부탁해도 비용이 쌓이지 않게 제한합니다.

| 문제                       | 비유                                | 처리                                                            |
| -------------------------- | ----------------------------------- | --------------------------------------------------------------- |
| 같은 부탁을 계속 반복함    | "17+3 계산해 주세요"를 매번 또 부탁 | 이미 실행한 부탁이면 **다시 실행하지 않고** 앞의 결과를 알려 줌 |
| 서로 다른 부탁을 끝없이 함 | 계산기를 수십 번 누르게 함          | 질문 하나에 도구는 **10번까지만** 실행                          |
| 바퀴를 계속 돎             | 쪽지 주고받기가 끝나지 않음         | 최대 **5바퀴**에서 멈춤 (실습 6)                                |

브랜치 33의 "한 바퀴 5장 제한"은 한 바퀴 안의 제한이었고, 이번에는 **바퀴 전체**를 통틀어 제한합니다. 건너뛰는 경우에도 **결과 쪽지는 항상 만듭니다.** 결과가 빠지면 Claude가 오류를 냅니다.

`chatbot.py`의 `ask_with_tools`를 통째로 지우고 아래로 바꿉니다. 이것으로 `chatbot.py`의 도구 부분은 최종 모양이 됩니다. (`multiply`, `count_chars`, `add`, `divide`, `get_time`, `tools`, `tools_by_name`, `make_tool_llm`, `get_message_text`, `run_tool_call`은 그대로 둡니다.)

```python
def ask_with_tools(tool_llm, question, max_rounds=5, max_calls=5, max_total_calls=10):
    # 돌려주는 값: (최종 답, 도구 실행 기록 목록, 입력 Token, 출력 Token)
    messages = [HumanMessage(question)]
    steps = []
    in_tokens = 0
    out_tokens = 0
    total_calls = 0
    seen = {}

    for round_number in range(1, max_rounds + 1):
        reply = tool_llm.invoke(messages)
        messages.append(reply)
        in_tokens = in_tokens + reply.usage_metadata["input_tokens"]
        out_tokens = out_tokens + reply.usage_metadata["output_tokens"]

        if len(reply.tool_calls) == 0:
            answer = get_message_text(reply)
            if answer == "":
                answer = "답을 만들지 못했어요."
            return answer, steps, in_tokens, out_tokens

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

            steps.append(
                {"round": round_number, "name": call["name"], "args": call["args"], "result": result, "ok": ok}
            )
            status = "success" if ok else "error"
            messages.append(ToolMessage(content=result, tool_call_id=call["id"], status=status))

    return f"{max_rounds}바퀴를 돌아도 끝나지 않아서 멈췄어요.", steps, in_tokens, out_tokens
```

- 실패한 실행은 `seen`에 적지 않습니다. 실패한 부탁은 다시 시도할 수 있지만 총 10번 제한이 있어서 무한히 반복되지는 않습니다.
- `get_time`처럼 부를 때마다 결과가 다른 도구도 같은 값(`{}`)이면 두 번째부터는 앞의 결과를 알려 줍니다. 한 질문 안에서는 같아도 괜찮다고 보고 단순하게 정했습니다.

Claude를 부르지 않고 **일부러 이상하게 행동하는 가짜 Claude**로 시험합니다. `scripts/tool_limit_test.py`를 만듭니다.

```python
# 도구 사용 제한 시험: Claude를 부르지 않고 가짜 Claude로 시험합니다 (터미널 실습)

from langchain_core.messages import AIMessage
from chatbot import ask_with_tools

USAGE = {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15}


class RepeatLLM:
    # 매 바퀴마다 똑같은 부탁만 하는 가짜입니다.
    def invoke(self, messages):
        call = {"name": "add", "args": {"a": 1, "b": 2}, "id": f"r{len(messages)}"}
        return AIMessage(content="", tool_calls=[call], usage_metadata=USAGE)


class ManyLLM:
    # 매 바퀴마다 서로 다른 부탁을 4장씩 하는 가짜입니다.
    def invoke(self, messages):
        calls = []
        for number in range(4):
            calls.append({"name": "multiply", "args": {"a": len(messages), "b": number}, "id": f"m{len(messages)}-{number}"})
        return AIMessage(content="", tool_calls=calls, usage_metadata=USAGE)


class OnceLLM:
    # 도구를 한 번만 부탁하고, 결과를 받으면 답하는 정상적인 가짜입니다.
    def invoke(self, messages):
        if len(messages) == 1:
            call = {"name": "add", "args": {"a": 17, "b": 3}, "id": "o1"}
            return AIMessage(content="", tool_calls=[call], usage_metadata=USAGE)
        return AIMessage(content=f"답은 {messages[-1].content}입니다.", usage_metadata=USAGE)


print("[1] 같은 부탁만 반복하는 가짜 Claude")
answer, steps, _, _ = ask_with_tools(RepeatLLM(), "아무거나")
print("답:", answer)
print("실제로 실행한 횟수:", len([s for s in steps if s["ok"]]), "/ 전체 부탁:", len(steps))
print("두 번째 결과:", steps[1]["result"])

print("\n[2] 서로 다른 부탁을 계속하는 가짜 Claude (질문 하나에 10번까지)")
answer, steps, _, _ = ask_with_tools(ManyLLM(), "아무거나")
print("답:", answer)
print("실제로 실행한 횟수:", len([s for s in steps if s["ok"]]), "/ 전체 부탁:", len(steps))
print("건너뜀 이유:", steps[-1]["result"])

print("\n[3] 정상적인 경우는 영향이 없어요")
answer, steps, _, _ = ask_with_tools(OnceLLM(), "아무거나")
print("답:", answer)
print("실행:", [(s["name"], s["result"]) for s in steps])
```

```bash
python -m scripts.tool_limit_test
python -m scripts.tool_safety_test
python -m scripts.tool_chain_test
```

예상 결과 (`tool_limit_test`는 Claude를 부르지 않아 항상 같고, 같은 코드를 실행해 확인했습니다.)

```text
[1] 같은 부탁만 반복하는 가짜 Claude
답: 5바퀴를 돌아도 끝나지 않아서 멈췄어요.
실제로 실행한 횟수: 1 / 전체 부탁: 5
두 번째 결과: 같은 요청을 이미 실행했어요. 앞의 결과는 3입니다.

[2] 서로 다른 부탁을 계속하는 가짜 Claude (질문 하나에 10번까지)
답: 5바퀴를 돌아도 끝나지 않아서 멈췄어요.
실제로 실행한 횟수: 10 / 전체 부탁: 20
건너뜀 이유: 도구는 질문 하나에 10번까지만 실행해서 건너뛰었어요.

[3] 정상적인 경우는 영향이 없어요
답: 답은 20입니다.
실행: [('add', '20')]
```

- [1]에서 같은 부탁 5번 중 **1번만** 실제로 실행되고, 나머지는 앞의 결과를 알려 주고 건너뜁니다.
- [2]에서 부탁은 20번 왔지만 **10번까지만** 실행됩니다.
- [3]에서 정상적인 질문은 아무 영향이 없습니다.
- 두 번째, 세 번째 명령은 이전 단계의 테스트가 여전히 되는지 확인하는 용도입니다.

| 증상                                                              | 원인과 해결                                                                                     |
| ----------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `[1]`에서 실행 횟수가 5                                           | `elif key in seen:` 부분이나 `seen[key] = result`를 빠뜨렸습니다.                               |
| `[2]`에서 실행 횟수가 20                                          | `elif total_calls >= max_total_calls:` 부분이나 `total_calls = total_calls + 1`을 빠뜨렸습니다. |
| `NameError: name 'seen' is not defined`                           | `seen = {}` 줄이 함수 위쪽에 없습니다.                                                          |
| `BadRequestError ... tool_use ids were found without tool_result` | `steps.append(...)`와 `messages.append(...)`가 `for` 안에 들여쓰기로 들어 있는지 확인합니다.    |

### 자주 발생하는 오류

| 증상                                                              | 원인과 해결                                                                                                                   |
| ----------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `ModuleNotFoundError: No module named 'chatbot'`                  | `scripts/`의 파일을 `python scripts/이름.py`로 실행했습니다. `chatbot`을 쓰는 파일은 `python -m scripts.이름`으로 실행합니다. |
| `NameError: name 'DateTime' is not defined`                       | `chatbot.py` 위쪽에 `from datetime import datetime as DateTime, timedelta, timezone`이 없습니다.                              |
| `BadRequestError ... tool_use ids were found without tool_result` | 한 바퀴의 모든 쪽지에 결과를 돌려주지 않았거나, Claude의 쪽지(`reply`)를 `messages`에 붙이지 않았습니다.                      |
| `ZeroDivisionError`로 프로그램이 멈춤                             | `run_tool_call`을 거치지 않고 도구를 직접 실행했습니다.                                                                       |
| `5바퀴를 돌아도 끝나지 않아서 멈췄어요.`                          | Claude가 계속 도구를 부탁했습니다. 정상 처리된 안내입니다. 질문을 바꾸거나 `max_rounds`를 확인합니다.                         |
| `KeyError: 'round'`                                               | `ask_with_tools`가 옛 모양입니다. 실행 기록에 `"round"` 칸이 있는지 확인합니다.                                               |
| 곱셈 질문인데 쪽지가 0장                                          | Claude가 직접 계산해 답했습니다. 정상일 수 있습니다.                                                                          |
| 답이 `[{'type': 'text', ...}]`처럼 보임                           | `reply.content` 대신 `get_message_text(reply)`를 씁니다.                                                                      |
| `FileNotFoundError: .streamlit/secrets.toml`                      | 프로젝트 최상위 폴더에서 실행해야 합니다.                                                                                     |

### 확인 문제

**문제 1.** `(17 + 3) × 5` 같은 질문에서 쪽지가 한 장씩 차례로 오는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

곱하기는 `17 + 3`의 **결과(20)를 알아야** 부탁할 수 있기 때문입니다. 앞 결과가 필요한 일은 한 바퀴에 한 장씩, 서로 상관없는 일은 한 바퀴에 여러 장이 올 수 있습니다.

</details>

**문제 2.** 여러 바퀴 반복은 언제 끝납니까?

<details>
<summary>정답 보기</summary>

Claude가 **쪽지 없는 답**을 보낼 때 끝납니다. 계속 부탁만 하는 경우를 막기 위해 최대 바퀴 수(`max_rounds`, 기본 5)도 정해 두며, 그 바퀴를 다 돌고도 끝나지 않으면 "N바퀴를 돌아도 끝나지 않아서 멈췄어요."라고 알려 줍니다.

</details>

**문제 3.** 도구가 실패했을 때 오류로 멈추지 않고 "실패했어요" 결과를 Claude에게 돌려주는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

Claude는 모든 부탁 쪽지에 결과를 받아야 하고, 결과가 빠지면 오류가 납니다. 실패했다는 사실을 결과로 알려 주면(`status="error"`) Claude가 사정을 읽고 사용자에게 알아듣는 말로 설명할 수 있고, 일부만 실패해도 성공한 부분은 그대로 답할 수 있습니다.

</details>

**문제 4.** 같은 부탁의 반복을 막기 위해 `seen`과 `key`는 어떻게 쓰입니까?

<details>
<summary>정답 보기</summary>

`key`는 도구 이름과 값을 이어 붙인 **부탁의 이름표**입니다. 도구를 실행해 성공하면 `seen[key]`에 결과를 적어 두고, 같은 이름표의 부탁이 다시 오면 실행하지 않고 "같은 요청을 이미 실행했어요. 앞의 결과는 ...입니다."라고 돌려줍니다.

</details>

**문제 5.** `max_rounds`와 `max_total_calls`는 각각 무엇을 제한합니까?

<details>
<summary>정답 보기</summary>

`max_rounds`는 쪽지와 결과를 주고받는 **바퀴 수**를, `max_total_calls`는 질문 하나에서 도구를 **실제로 실행하는 총 횟수**를 제한합니다. 한 바퀴에 쪽지가 많이 오는 경우에는 `max_calls`(한 바퀴 안에서 실행할 수 있는 최대 쪽지 수)가 제한합니다. 모두 비용이 끝없이 쌓이는 것을 막습니다.

</details>

**문제 6.** `break`와 `return`은 어떻게 다릅니까?

<details>
<summary>정답 보기</summary>

`break`는 **반복만** 끝내고 그 아래 코드를 이어서 실행합니다. `return`은 **함수 전체**를 끝내고 값을 돌려줍니다. 이번 `ask_with_tools`는 쪽지 없는 답이 오면 `return`으로 바로 끝내고, 바퀴를 다 돌면 반복이 끝난 뒤 맨 아래 `return`이 실행됩니다.

</details>

### 핵심 정리

- Claude는 질문에 맞는 도구를 **이름과 설명**을 읽고 고릅니다. 서로 상관없는 일은 한 번에 여러 쪽지, 앞 결과가 필요한 일은 차례로 한 장씩 보냅니다.
- 쪽지가 없는 답이 올 때까지 도는 **여러 바퀴** 반복이 에이전트의 기본 원리입니다.
- 도구가 실패해도 **실패 결과를 돌려주면** Claude가 사용자에게 설명합니다. 쪽지마다 결과는 반드시 하나씩 돌려줍니다.
- Claude의 부탁은 믿지 않고 **제한**합니다. 최대 바퀴 수, 질문 하나당 총 실행 횟수, 한 바퀴 안의 쪽지 수, 같은 부탁의 반복을 막아서 비용이 끝없이 쌓이지 않게 합니다.
- Claude를 부르지 않고 일부러 이상하게 행동하는 **가짜 Claude**로 안전장치를 시험할 수 있습니다.
- 다음 브랜치(35)는 RAG의 개념과 문서 로드, 분할입니다.
