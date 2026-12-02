## 32. Generative UI

> 브랜치: `32` / 학습 시간: 4시간

### 목표

- Generative UI가 무엇인지 이해합니다. Claude가 글 대신 **"화면 주문서"**를 쓰고, 우리 앱이 **미리 만들어 둔 부품**으로 화면을 그리는 방식입니다.
- 접시 종류(숫자 칸, 목록, 표)를 Pydantic 양식으로 만들고, 주문서를 Streamlit 화면으로 그리는 **렌더러**를 만듭니다.
- 브랜치 31의 `with_structured_output`으로 Claude가 주문서를 쓰게 합니다.
- 주문서를 `chatbot.py`로 정리하고, 웹 앱에 "화면 구성" 화면을 붙입니다.
- Claude가 이상한 주문서를 써도 화면이 깨지지 않도록 **안전장치**(행 길이 맞추기, 블록 수 제한, 빈 표 건너뛰기)를 만듭니다.

### 핵심 개념

| 개념                             | 설명                                                                                                                                                                                                                                                                                             |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Generative UI                    | AI의 출력이 글이 아니라 화면(카드, 표, 폼 등)이 되는 방식입니다. [LangChain 문서](https://docs.langchain.com/oss/python/langchain/frontend/generative-ui-overview)에 따르면 컴포넌트는 내가 만들고, 에이전트는 어떤 컴포넌트를 어떤 데이터로 그릴지 고릅니다.                                    |
| 주문서와 접시 (비유)             | Claude는 "큰 숫자 칸 하나, 표 하나, 목록 하나"처럼 **주문서**를 쓰고, 우리 프로그램(주방)이 **미리 만들어 둔 접시**에 담아 냅니다. 접시는 우리가 정한 것만 있어서 Claude가 새로 만들 수 없습니다.                                                                                                |
| 선언형 Generative UI             | 에이전트가 구조화된 명세(spec)를 내놓고, 프런트엔드가 **미리 등록해 둔 컴포넌트 목록**에서 골라 화면을 구성하는 방식입니다. ([LangChain 문서](https://docs.langchain.com/oss/python/langchain/frontend/declarative-generative-ui)) 이 과정은 이 방식을 Streamlit(Python)에 맞춰 구성한 것입니다. |
| 모델은 고르고, 앱이 소유한다     | 모델은 어휘(블록 종류)에서 고르고, 그 어휘는 앱이 소유합니다. 모델이 실행 가능한 코드를 만들어 내게 하지 않습니다. ([InfoWorld](https://www.infoworld.com/article/4210616/a-better-approach-to-generative-ui.html))                                                                              |
| 블록                             | 접시 하나입니다. 이번 과정에서는 `Metric`(큰 숫자 칸), `BulletList`(목록), `Table`(표) 세 가지입니다.                                                                                                                                                                                            |
| `Screen`                         | 화면 하나입니다. 제목(`title`)과 블록들(`blocks`)로 이루어진 **주문서**입니다.                                                                                                                                                                                                                   |
| 이름표 `type: Literal["metric"]` | 블록마다 "나는 어떤 접시"인지 적는 칸입니다. 값이 하나뿐인 `Literal`입니다.                                                                                                                                                                                                                      |
| `A \| B \| C`                    | "또는"입니다. `list[Metric \| BulletList \| Table]`은 "블록 목록인데 각 블록은 숫자 칸 또는 목록 또는 표"라는 뜻입니다.                                                                                                                                                                          |
| 렌더러                           | 블록의 종류에 따라 어떤 Streamlit 부품으로 그릴지 정하는 코드입니다. `render_block`, `render_screen`                                                                                                                                                                                             |
| `st.metric(이름, 값)`            | 큰 숫자 칸입니다.                                                                                                                                                                                                                                                                                |
| `st.table(데이터)`               | 표를 그립니다. 딕셔너리의 목록(행마다 `{"열 이름": 값}`)을 넘길 수 있습니다.                                                                                                                                                                                                                     |
| `zip(열 이름들, 한 행)`          | 두 목록을 짝지어 줍니다. `dict(zip(...))`으로 행 하나를 딕셔너리로 만듭니다.                                                                                                                                                                                                                     |
| `st.json`, `st.expander`         | 딕셔너리를 접었다 펼 수 있게 보여 주는 부품, 눌러서 펼치는 접이식 칸입니다.                                                                                                                                                                                                                      |
| 안전장치 `fix_screen`            | Claude가 쓴 주문서를 점검해서 고칠 수 있는 것은 고치고(행 길이 맞추기, 블록 수 제한), 못 쓰는 것은 건너뜁니다. 고친 내용은 안내 글로 알려 줍니다.                                                                                                                                                |
| `[""] * n`                       | 리스트를 n번 반복합니다. `[""] * 3`은 `["", "", ""]`입니다.                                                                                                                                                                                                                                      |
| `(row + [""] * width)[:width]`   | 짧은 행은 빈칸으로 채우고 긴 행은 잘라서 길이를 `width`로 맞춥니다.                                                                                                                                                                                                                              |
| 두뇌와 화면 분리                 | 주문서 양식과 만드는 함수는 `chatbot.py`(두뇌)에, 화면을 그리는 렌더러는 `streamlit_app.py`(화면)에 둡니다.                                                                                                                                                                                      |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 32
git branch
```

예상 결과:

```text
On branch 31
nothing to commit, working tree clean
Switched to a new branch '32'
  01
  ...
  31
* 32
  main
```

### 질문과 답변

**Q. 개념이 너무 어렵다.**

A. 한 줄로 말하면 **Claude가 글로 답하는 대신 "화면에 이런 걸 보여 줘"라고 주문서를 쓰고, 우리 프로그램이 그 주문서대로 화면을 그리는 것**입니다. 식당으로 비유하면, 지금까지는 직원이 말로 길게 설명했다면 이번에는 직원(Claude)이 주문서를 쓰고 주방(우리 프로그램)이 미리 만들어 둔 접시(숫자 칸, 표, 목록)에 담아 냅니다. 접시는 우리가 미리 정한 것만 있어서 Claude가 새로 만들 수 없고, "어느 접시에 무엇을 담을지"만 정합니다. 그래서 안전하고 예측할 수 있습니다. 브랜치 31에서 양식을 채우게 한 것과 같은 방식이고, 달라지는 것은 양식의 칸이 "감정, 점수"가 아니라 "어떤 접시를 쓸지"라는 점뿐입니다.

예를 들어 "이번 주 지출을 정리해 줘. 식비 5만 원, 교통비 2만 원, 커피 1만 원"에 글로 답하면 한 문장이지만, 화면으로 답하면 `총 지출 8만 원`이라는 큰 숫자 칸과 항목별 금액 표가 나옵니다.

### 실습 2. 접시 종류를 양식으로 만들기: `ui_blocks.py`

API를 부르지 않고 양식만 연습합니다. 프로젝트 최상위 폴더에 `ui_blocks.py`를 만듭니다. (4단계에서 연습용 출력 부분을 지우고 클래스만 남기므로, 최종 모양은 실습 4에 있습니다.)

```python
# 화면 블록 종류(접시)를 양식으로 만들기 (터미널 실습, API 호출 없음)

from typing import Literal
from pydantic import BaseModel, Field, ValidationError


class Metric(BaseModel):
    """큰 숫자 칸 하나"""

    type: Literal["metric"]
    label: str = Field(description="칸 이름. 예: 총 지출")
    value: str = Field(description="보여 줄 값. 예: 8만 원")


class BulletList(BaseModel):
    """글머리 목록"""

    type: Literal["list"]
    title: str = Field(description="목록 제목")
    items: list[str] = Field(description="목록의 항목들")


class Table(BaseModel):
    """표"""

    type: Literal["table"]
    columns: list[str] = Field(description="열 이름들")
    rows: list[list[str]] = Field(description="행들. 각 행은 열 개수와 같은 길이의 글자 목록")


class Screen(BaseModel):
    """화면 하나: 제목과 블록들"""

    title: str = Field(description="화면 제목")
    blocks: list[Metric | BulletList | Table] = Field(description="위에서 아래로 보여 줄 블록들")


screen = Screen(
    title="이번 주 지출",
    blocks=[
        Metric(type="metric", label="총 지출", value="8만 원"),
        Table(type="table", columns=["항목", "금액"], rows=[["식비", "5만 원"], ["교통비", "2만 원"], ["커피", "1만 원"]]),
        BulletList(type="list", title="메모", items=["식비가 가장 큼", "커피를 줄이면 좋음"]),
    ],
)

print("화면 제목:", screen.title)
print("블록 개수:", len(screen.blocks))
for block in screen.blocks:
    print(" -", block.type, "/", type(block).__name__)

print("\n[딕셔너리로 바꾸면]")
print(screen.model_dump()["blocks"][0])

print("\n[딕셔너리에서 다시 만들기: 종류가 type 칸으로 구분됩니다]")
data = {
    "title": "예시",
    "blocks": [
        {"type": "metric", "label": "합계", "value": "10"},
        {"type": "list", "title": "할 일", "items": ["a", "b"]},
    ],
}
screen2 = Screen.model_validate(data)
print([type(block).__name__ for block in screen2.blocks])

print("\n[우리가 정하지 않은 종류가 오면]")
try:
    Screen.model_validate({"title": "x", "blocks": [{"type": "button", "label": "누르기"}]})
except ValidationError:
    print("검증 오류가 났어요. 정하지 않은 종류(button)는 받지 않습니다.")
```

```bash
python ui_blocks.py
```

예상 결과 (Claude를 부르지 않아 항상 같고, Pydantic 2.13.5에서 실행해 확인했습니다):

```text
화면 제목: 이번 주 지출
블록 개수: 3
 - metric / Metric
 - table / Table
 - list / BulletList

[딕셔너리로 바꾸면]
{'type': 'metric', 'label': '총 지출', 'value': '8만 원'}

[딕셔너리에서 다시 만들기: 종류가 type 칸으로 구분됩니다]
['Metric', 'BulletList']

[우리가 정하지 않은 종류가 오면]
검증 오류가 났어요. 정하지 않은 종류(button)는 받지 않습니다.
```

- 딕셔너리로 만든 주문서도 `type` 칸의 이름표를 보고 알맞은 블록 객체(`Metric`, `BulletList`)로 바뀝니다.
- `button`처럼 우리가 만들지 않은 접시를 주문하면 오류가 납니다. Claude가 마음대로 새 접시를 만들 수 없다는 뜻이고, 이 방식이 안전한 이유입니다.
- 사용하는 Pydantic 버전에 따라 오류 내용은 다를 수 있습니다.

| 증상                                              | 원인과 해결                                                             |
| ------------------------------------------------- | ----------------------------------------------------------------------- |
| `ModuleNotFoundError: No module named 'pydantic'` | 가상환경이 꺼져 있습니다. 프롬프트의 `(.venv)`를 확인합니다.            |
| `TypeError: unsupported operand type(s) for \|`   | 파이썬 버전을 `python --version`으로 확인합니다. (3.12)                 |
| 첫 줄에서 `ValidationError`                       | `Metric(type="metric", ...)`처럼 `type`을 빠뜨리지 않았는지 확인합니다. |

### 실습 3. 주문서를 화면으로 그리는 렌더러: `ui_demo.py`

접시 종류마다 어느 Streamlit 부품으로 그릴지 정합니다. 이번에도 Claude는 쓰지 않고 직접 만든 예시 주문서 두 개로 연습합니다. 프로젝트 최상위 폴더에 `ui_demo.py`를 만듭니다.

```python
# 주문서(Screen)를 화면으로 그리는 렌더러 (Streamlit 실습, API 호출 없음)

import streamlit as st
from ui_blocks import Screen

st.set_page_config(page_title="화면 블록 연습", page_icon="🧩")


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


samples = {
    "이번 주 지출": {
        "title": "이번 주 지출",
        "blocks": [
            {"type": "metric", "label": "총 지출", "value": "8만 원"},
            {
                "type": "table",
                "columns": ["항목", "금액"],
                "rows": [["식비", "5만 원"], ["교통비", "2만 원"], ["커피", "1만 원"]],
            },
            {"type": "list", "title": "메모", "items": ["식비가 가장 큼", "커피를 줄이면 좋음"]},
        ],
    },
    "오늘 할 일": {
        "title": "오늘 할 일",
        "blocks": [
            {"type": "metric", "label": "남은 일", "value": "3개"},
            {"type": "list", "title": "목록", "items": ["README 쓰기", "커밋하기", "산책하기"]},
        ],
    },
}

st.title("화면 블록 연습")
choice = st.radio("예시 주문서를 고르세요", list(samples))

screen = Screen.model_validate(samples[choice])
render_screen(screen)

with st.expander("주문서(JSON) 보기"):
    st.json(screen.model_dump())
```

```bash
streamlit run ui_demo.py
```

예상 결과 (제 환경의 Streamlit 1.68.0에서 화면을 만들어 요소를 확인했습니다. 실제 모양은 화면에서 확인합니다):

1. 제목 `화면 블록 연습`과 선택 버튼 `이번 주 지출 / 오늘 할 일`.
2. **이번 주 지출**: 소제목, 큰 숫자 칸(`총 지출 8만 원`), 항목·금액 표 3행, 굵은 `메모`와 목록 2개.
3. **오늘 할 일**: 숫자 칸 `남은 일 3개`와 목록 3개. 이 주문서에는 표가 없어서 표는 나타나지 않습니다.
4. 맨 아래 `주문서(JSON) 보기`를 누르면 주문서 내용이 펼쳐집니다.

주문서가 바뀌면 화면이 바뀝니다. 같은 렌더러로 어떤 주문서든 그립니다. 끝낼 때는 터미널에서 `Ctrl+C`로 Streamlit을 멈춥니다.

| 증상                                               | 원인과 해결                                     |
| -------------------------------------------------- | ----------------------------------------------- |
| `ModuleNotFoundError: No module named 'ui_blocks'` | `ui_blocks.py`가 같은 폴더에 있는지 확인합니다. |
| `streamlit: command not found`                     | 가상환경이 꺼져 있습니다.                       |
| 화면이 안 바뀜                                     | `Ctrl+S`로 저장하고 브라우저를 새로고침합니다.  |

### 실습 4. Claude가 주문서를 쓰게 하기: `ui_claude.py`

**먼저 `ui_blocks.py`를 정리합니다.** `screen = Screen(`으로 시작하는 줄부터 파일 끝까지 지우고 클래스만 남깁니다. 최종 모양입니다.

```python
# 화면 블록 종류(접시)를 양식으로 만들기

from typing import Literal
from pydantic import BaseModel, Field


class Metric(BaseModel):
    """큰 숫자 칸 하나"""

    type: Literal["metric"]
    label: str = Field(description="칸 이름. 예: 총 지출")
    value: str = Field(description="보여 줄 값. 예: 8만 원")


class BulletList(BaseModel):
    """글머리 목록"""

    type: Literal["list"]
    title: str = Field(description="목록 제목")
    items: list[str] = Field(description="목록의 항목들")


class Table(BaseModel):
    """표"""

    type: Literal["table"]
    columns: list[str] = Field(description="열 이름들")
    rows: list[list[str]] = Field(description="행들. 각 행은 열 개수와 같은 길이의 글자 목록")


class Screen(BaseModel):
    """화면 하나: 제목과 블록들"""

    title: str = Field(description="화면 제목")
    blocks: list[Metric | BulletList | Table] = Field(description="위에서 아래로 보여 줄 블록들")
```

브랜치 31의 `with_structured_output(Review, include_raw=True)`와 같은 방식이고 양식만 `Screen`으로 바뀝니다. 프로젝트 최상위 폴더에 `ui_claude.py`를 만듭니다.

```python
# Claude가 화면 주문서(Screen)를 쓰게 하기 (터미널 실습)

import json
import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from ui_blocks import Screen

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1500,
)
screen_llm = llm.with_structured_output(Screen, include_raw=True)

questions = [
    "이번 주 지출을 정리해 줘. 식비 5만 원, 교통비 2만 원, 커피 1만 원.",
    "파이썬을 처음 배우는 사람을 위한 3단계 학습 계획을 만들어 줘.",
    "안녕?",
]

for question in questions:
    print("\n==============================")
    print("질문:", question)

    try:
        result = screen_llm.invoke(
            "사용자의 요청에 맞는 화면을 블록으로 구성해 주세요. "
            "숫자 하나를 강조할 때는 metric, 항목 나열은 list, 항목별 비교는 table을 쓰세요. "
            "표의 각 행은 열 개수와 같은 길이로 만드세요.\n\n"
            f"요청: {question}"
        )
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    usage = result["raw"].usage_metadata
    print(f"입력 {usage['input_tokens']} Token, 출력 {usage['output_tokens']} Token")

    if result["parsing_error"] is not None:
        print("양식에 맞지 않는 주문서가 왔어요:", result["parsing_error"])
        continue

    screen = result["parsed"]
    print("화면 제목:", screen.title)
    print("블록 종류:", [block.type for block in screen.blocks])
    print(json.dumps(screen.model_dump(), ensure_ascii=False, indent=2))
```

```bash
python ui_claude.py
```

실제로 실행한 결과의 요약입니다. (내용과 Token 수는 실행할 때마다 다를 수 있습니다.)

| 질문                     | 블록 종류                     | 입력 / 출력 Token |
| ------------------------ | ----------------------------- | ----------------- |
| 이번 주 지출을 정리해 줘 | `['metric', 'table']`         | 1204 / 162        |
| 파이썬 3단계 학습 계획   | `['metric', 'table', 'list']` | 1198 / 561        |
| 안녕?                    | `['list']`                    | 1164 / 109        |

```text
질문: 이번 주 지출을 정리해 줘. 식비 5만 원, 교통비 2만 원, 커피 1만 원.
화면 제목: 이번 주 지출 정리
블록 종류: ['metric', 'table']
{
  "title": "이번 주 지출 정리",
  "blocks": [
    { "type": "metric", "label": "이번 주 총 지출", "value": "8만 원" },
    { "type": "table", "columns": ["항목", "금액"], "rows": [["식비", "5만 원"], ["교통비", "2만 원"], ["커피", "1만 원"]] }
  ]
}
```

(실제 출력은 JSON이 줄마다 펼쳐져서 더 깁니다.)

- 같은 코드인데 **질문에 따라 블록 구성이 달라집니다.** 지출은 숫자 칸과 표, 학습 계획은 숫자 칸·표·목록, 인사는 목록 하나였습니다. 구성은 Claude가 정하므로 실행할 때마다 다를 수 있습니다.
- `A 또는 B 또는 C`로 묶은 양식도 Claude가 잘 채웠습니다.
- 입력 Token이 `안녕?` 같은 한 줄 질문에도 1,100대로 나옵니다. 양식 설명과 지시문이 질문과 함께 전달되기 때문이라고 보이지만, 정확한 전달 방식은 확인하지 못했습니다.

| 증상                                       | 원인과 해결                                                            |
| ------------------------------------------ | ---------------------------------------------------------------------- |
| `ImportError: cannot import name 'Screen'` | `ui_blocks.py`가 같은 폴더에 있고 클래스 4개가 남아 있는지 확인합니다. |
| `Claude 호출 중 오류가 났어요: ...`        | 키(`ANTHROPIC_API_KEY`), 모델 이름, 인터넷을 확인합니다.               |
| `양식에 맞지 않는 주문서가 왔어요: ...`    | 정상 처리된 것입니다. 반복되면 문구를 확인합니다.                      |

### 실습 5. `chatbot.py`로 정리: `ui_func_test.py`

접시 양식과 주문서 함수를 `chatbot.py` 맨 끝에 추가합니다. 브랜치 31에서 `Literal`, `BaseModel`, `Field` import를 이미 넣었으므로 import는 더하지 않습니다. 화면을 그리는 렌더러는 넣지 않습니다. (실습 7에서 최종 모양의 `generate_screen`과 `fix_screen`을 다룹니다.)

```python
class Metric(BaseModel):
    """큰 숫자 칸 하나"""

    type: Literal["metric"]
    label: str = Field(description="칸 이름. 예: 총 지출")
    value: str = Field(description="보여 줄 값. 예: 8만 원")


class BulletList(BaseModel):
    """글머리 목록"""

    type: Literal["list"]
    title: str = Field(description="목록 제목")
    items: list[str] = Field(description="목록의 항목들")


class Table(BaseModel):
    """표"""

    type: Literal["table"]
    columns: list[str] = Field(description="열 이름들")
    rows: list[list[str]] = Field(description="행들. 각 행은 열 개수와 같은 길이의 글자 목록")


class Screen(BaseModel):
    """화면 하나: 제목과 블록들"""

    title: str = Field(description="화면 제목")
    blocks: list[Metric | BulletList | Table] = Field(description="위에서 아래로 보여 줄 블록들")


def make_screen_llm(llm):
    return llm.with_structured_output(Screen, include_raw=True)


def generate_screen(screen_llm, request):
    # 돌려주는 값: (주문서 또는 None, 입력 Token, 출력 Token, 안내 글)
    if request.strip() == "":
        return None, 0, 0, "요청이 비어 있어요."

    result = screen_llm.invoke(
        "사용자의 요청에 맞는 화면을 블록으로 구성해 주세요. "
        "숫자 하나를 강조할 때는 metric, 항목 나열은 list, 항목별 비교는 table을 쓰세요. "
        "표의 각 행은 열 개수와 같은 길이로 만드세요.\n\n"
        f"요청: {request}"
    )

    usage = result["raw"].usage_metadata
    in_tokens = usage["input_tokens"]
    out_tokens = usage["output_tokens"]

    if result["parsing_error"] is not None:
        return None, in_tokens, out_tokens, f"양식에 맞지 않는 주문서가 왔어요: {result['parsing_error']}"

    return result["parsed"], in_tokens, out_tokens, ""
```

Claude 호출 오류(`anthropic.APIError`)는 함수 안에서 잡지 않고 부르는 쪽이 잡습니다. 지금까지와 같은 방식입니다. 프로젝트 최상위 폴더에 `ui_func_test.py`를 만듭니다.

```python
# chatbot.py의 주문서 함수 테스트 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import generate_screen, make_screen_llm

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1500,
)
screen_llm = make_screen_llm(llm)

requests = [
    "다음 주 운동 계획을 요일별 표로 만들어 줘. 월·수·금만 운동해.",
    "   ",
]

for request in requests:
    print("\n요청:", repr(request))

    try:
        screen, in_tokens, out_tokens, message = generate_screen(screen_llm, request)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    if screen is None:
        print("만들지 못했어요:", message)
    else:
        print("화면 제목:", screen.title)
        print("블록 종류:", [block.type for block in screen.blocks])
        print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
```

```bash
python ui_func_test.py
```

예상 결과 (첫 요청은 Claude를 호출한 결과라 내용이 다를 수 있고, 두 번째는 Claude를 부르지 않아 항상 같습니다):

```text
요청: '다음 주 운동 계획을 요일별 표로 만들어 줘. 월·수·금만 운동해.'
화면 제목: 다음 주 운동 계획
블록 종류: ['table']
입력 NNNN Token, 출력 NNN Token

요청: '   '
만들지 못했어요: 요청이 비어 있어요.
```

| 증상                                                | 원인과 해결                                               |
| --------------------------------------------------- | --------------------------------------------------------- |
| `ImportError: cannot import name 'generate_screen'` | `chatbot.py` 끝에 추가하지 않았거나 저장하지 않았습니다.  |
| `NameError: name 'BaseModel' is not defined`        | 브랜치 31의 `chatbot.py` 맨 위 import 두 줄을 확인합니다. |
| `KeyError: 'raw'`                                   | `make_screen_llm`을 거치지 않고 일반 `llm`을 넘겼습니다.  |

### 실습 6. 웹 앱에 "화면 구성" 화면

사이드바 선택지를 `["대화", "후기 분석", "화면 구성"]`으로 늘리고, "화면 구성"을 고르면 요청을 입력받아 주문서를 만들고 렌더러로 그린 뒤 `st.stop()`으로 멈춥니다. 렌더러(`render_block`, `render_screen`)는 `chatbot.py`가 아니라 화면 파일에 둡니다. 실습 7까지 반영한 `streamlit_app.py`의 최종 전체 코드입니다.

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

    mode = st.radio("화면", ["대화", "후기 분석", "화면 구성"])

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

1. 로그인하면 사이드바 `화면` 선택지가 **대화 / 후기 분석 / 화면 구성** 세 개로 보입니다. (화면에서 직접 확인했습니다.)
2. **화면 구성**을 고르면 소제목, 설명 글, 입력칸, **화면 만들기** 버튼이 나오고 대화 입력창은 사라집니다.
3. `다음 주 운동 계획을 월·수·금 요일별 표로 만들어 줘.`를 입력하고 **화면 만들기**를 누르면 소제목과 표가 그려집니다. (Claude의 답에 따라 내용은 달라집니다.)
4. 다른 요청(예: 이번 달 지출 정리)을 넣으면 **다른 모양**(숫자 칸과 표 등)의 화면이 나올 수 있습니다.
5. 입력칸을 비우고 누르면 노란 안내 `요청이 비어 있어요.`가 나옵니다.
6. **대화**와 **후기 분석**은 이전처럼 동작합니다.

가짜 함수로 화면 전환, 표·숫자 칸·목록 그리기, 빈 요청 안내, 다른 화면으로 돌아가기를 시험해 확인했습니다. Claude를 실제로 호출한 결과는 요청에 따라 달라집니다.

| 증상                                                | 원인과 해결                                                     |
| --------------------------------------------------- | --------------------------------------------------------------- |
| `ImportError: cannot import name 'generate_screen'` | `chatbot.py` 끝에 함수를 추가하지 않았거나 저장하지 않았습니다. |
| `NameError: name 'render_screen' is not defined`    | 위쪽의 `render_block`, `render_screen` 함수가 빠졌습니다.       |
| 선택지에 `화면 구성`이 없음                         | `st.radio(...)` 줄을 확인합니다.                                |

### 실습 7. 안전장치: `ui_safety_test.py`

Claude는 대체로 잘 쓰지만 가끔 이런 주문서를 쓸 수 있습니다. 어떻게 처리할지 정해 둡니다.

| 문제                               | 처리                                                    |
| ---------------------------------- | ------------------------------------------------------- |
| 표의 한 행이 열 개수보다 짧거나 긺 | 짧으면 빈칸으로 채우고, 길면 잘라서 열 개수에 맞춥니다. |
| 블록이 6개를 넘음                  | 앞의 6개만 보여 줍니다.                                 |
| 열이나 행이 없는 빈 표             | 그 블록은 건너뜁니다.                                   |
| 보여 줄 블록이 하나도 없음         | 그리지 않고 안내 글을 보여 줍니다.                      |

`chatbot.py`의 `generate_screen`을 아래 두 함수로 통째로 바꿉니다. (같은 모양의 마지막 줄이 `analyze_review`에도 있으니 `generate_screen` 쪽만 바꿉니다.)

```python
def fix_screen(screen, max_blocks=6):
    # 돌려주는 값: (고친 주문서 또는 None, 안내 글 목록)
    notes = []

    if len(screen.blocks) > max_blocks:
        notes.append(f"블록이 {len(screen.blocks)}개라서 앞의 {max_blocks}개만 보여 줘요.")
        screen.blocks = screen.blocks[:max_blocks]

    kept = []
    for block in screen.blocks:
        if block.type == "table":
            width = len(block.columns)
            if width == 0 or len(block.rows) == 0:
                notes.append("비어 있는 표 하나는 건너뛰었어요.")
                continue

            fixed_rows = []
            changed = 0
            for row in block.rows:
                if len(row) != width:
                    changed = changed + 1
                    row = (row + [""] * width)[:width]
                fixed_rows.append(row)
            block.rows = fixed_rows

            if changed > 0:
                notes.append(f"표에서 열 개수와 길이가 다른 행 {changed}개를 맞췄어요.")
        kept.append(block)

    if len(kept) == 0:
        notes.append("보여 줄 블록이 없어요.")
        return None, notes

    screen.blocks = kept
    return screen, notes


def generate_screen(screen_llm, request):
    # 돌려주는 값: (주문서 또는 None, 입력 Token, 출력 Token, 안내 글)
    if request.strip() == "":
        return None, 0, 0, "요청이 비어 있어요."

    result = screen_llm.invoke(
        "사용자의 요청에 맞는 화면을 블록으로 구성해 주세요. "
        "숫자 하나를 강조할 때는 metric, 항목 나열은 list, 항목별 비교는 table을 쓰세요. "
        "표의 각 행은 열 개수와 같은 길이로 만드세요.\n\n"
        f"요청: {request}"
    )

    usage = result["raw"].usage_metadata
    in_tokens = usage["input_tokens"]
    out_tokens = usage["output_tokens"]

    if result["parsing_error"] is not None:
        return None, in_tokens, out_tokens, f"양식에 맞지 않는 주문서가 왔어요: {result['parsing_error']}"

    screen, notes = fix_screen(result["parsed"])
    return screen, in_tokens, out_tokens, " ".join(notes)
```

- `generate_screen`의 안내 글은 주문서가 `None`이면 **못 만든 이유**, 주문서가 있으면 **고친 내용**(고친 것이 없으면 빈 글자)입니다.
- 웹 앱에서는 고친 내용이 있으면 파란 안내 상자(`st.info`)로 보여 주고, 주문서용 모델의 출력 한도를 `2000`으로 따로 둡니다. (실습 6의 최종 코드에 반영되어 있습니다. 앱의 기본 모델은 `max_tokens=1000`이라 긴 표가 중간에 잘릴 수 있기 때문입니다.)

프로젝트 최상위 폴더에 `ui_safety_test.py`를 만듭니다. Claude를 부르지 않고 일부러 이상한 주문서로 시험합니다.

```python
# 주문서 안전장치(fix_screen) 시험: Claude를 부르지 않습니다 (터미널 실습)

from chatbot import BulletList, Metric, Screen, Table, fix_screen

print("[1] 행 길이가 틀린 표, 빈 표, 블록 9개")
screen = Screen(
    title="시험",
    blocks=[
        Table(type="table", columns=["a", "b"], rows=[["1", "2"], ["3"], ["4", "5", "6"]]),
        Table(type="table", columns=[], rows=[]),
        Metric(type="metric", label="l", value="v"),
        BulletList(type="list", title="x1", items=["q"]),
        BulletList(type="list", title="x2", items=["q"]),
        BulletList(type="list", title="x3", items=["q"]),
        BulletList(type="list", title="x4", items=["q"]),
        BulletList(type="list", title="x5", items=["q"]),
        BulletList(type="list", title="x6", items=["q"]),
    ],
)
fixed, notes = fix_screen(screen)
print("남은 블록 수:", len(fixed.blocks))
print("첫 표의 행:", fixed.blocks[0].rows)
for note in notes:
    print(" -", note)

print("\n[2] 블록이 하나도 없는 주문서")
fixed, notes = fix_screen(Screen(title="빈 화면", blocks=[]))
print("결과:", fixed)
print("안내:", notes)

print("\n[3] 문제가 없는 주문서")
fixed, notes = fix_screen(Screen(title="정상", blocks=[Metric(type="metric", label="a", value="b")]))
print("블록 수:", len(fixed.blocks))
print("안내:", notes)
```

```bash
python ui_safety_test.py
```

예상 결과 (Claude를 부르지 않아 항상 같고, 같은 로직을 실행해 확인했습니다):

```text
[1] 행 길이가 틀린 표, 빈 표, 블록 9개
남은 블록 수: 5
첫 표의 행: [['1', '2'], ['3', ''], ['4', '5']]
 - 블록이 9개라서 앞의 6개만 보여 줘요.
 - 표에서 열 개수와 길이가 다른 행 2개를 맞췄어요.
 - 비어 있는 표 하나는 건너뛰었어요.

[2] 블록이 하나도 없는 주문서
결과: None
안내: ['보여 줄 블록이 없어요.']

[3] 문제가 없는 주문서
블록 수: 1
안내: []
```

- [1]에서 블록 9개 중 앞의 6개(표 2, 숫자 칸 1, 목록 3)만 남기고, 그중 빈 표 1개를 건너뛰어서 **5개**가 남습니다.
- `['3']`은 `['3', '']`로, `['4', '5', '6']`은 `['4', '5']`로 맞춰졌습니다.

| 증상                                           | 원인과 해결                                                                                                           |
| ---------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `ImportError: cannot import name 'fix_screen'` | `chatbot.py`에 두 함수를 모두 넣었는지 확인합니다.                                                                    |
| `analyze_review`가 이상해짐                    | `analyze_review`의 마지막 줄을 바꿨을 수 있습니다. `return result["parsed"], in_tokens, out_tokens, ""`로 되돌립니다. |
| 파란 안내 상자가 안 나옴                       | 정상일 수 있습니다. Claude가 문제 없이 썼다는 뜻입니다.                                                               |

### 자주 발생하는 오류

| 증상                                                | 원인과 해결                                                                                                        |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `ImportError: cannot import name 'Screen'`          | `ui_blocks.py`가 같은 폴더에 없거나 클래스가 지워졌습니다.                                                         |
| `ValidationError` (우리가 정하지 않은 `type`)       | 접시 종류는 `metric`, `list`, `table`뿐입니다. 이름표 철자를 확인합니다.                                           |
| 렌더러에서 `AttributeError`                         | 접시마다 칸이 다릅니다. `list`는 `title`, `items`, `table`은 `columns`, `rows`, `metric`은 `label`, `value`입니다. |
| 표가 이상하게 나옴 (열과 행 길이 불일치)            | `fix_screen`을 거치지 않았습니다. `generate_screen`의 마지막 부분을 확인합니다.                                    |
| `양식에 맞지 않는 주문서가 왔어요`                  | 정상 처리된 안내입니다. 답이 중간에 잘렸을 수 있으니 `max_tokens`를 확인합니다.                                    |
| `ImportError: cannot import name 'generate_screen'` | `chatbot.py` 끝에 함수를 추가하지 않았거나 저장하지 않았습니다.                                                    |
| 화면을 바꿔도 변화가 없음                           | `mode` 변수와 `if mode == "화면 구성":` 블록의 `st.stop()`을 확인합니다.                                           |
| `analyze_review`가 갑자기 이상해짐                  | `generate_screen`의 끝을 바꿀 때 같은 모양의 줄을 잘못 바꿨습니다.                                                 |

### 확인 문제

**문제 1.** Generative UI에서 Claude는 무엇을 하고, 우리 프로그램은 무엇을 합니까?

<details>
<summary>정답 보기</summary>

Claude는 **어떤 블록(접시)을 어떤 데이터로 보여 줄지 주문서**를 씁니다. 우리 프로그램은 미리 만들어 둔 부품(`st.metric`, `st.table` 등)으로 그 주문서대로 **화면을 그립니다.** 접시의 종류는 우리가 정하므로 Claude는 새 접시를 만들 수 없습니다.

</details>

**문제 2.** 블록마다 `type: Literal["metric"]` 같은 이름표 칸을 두는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

주문서의 블록이 **어떤 접시인지 구별**하기 위해서입니다. 딕셔너리에서 만들 때 이 이름표를 보고 `Metric`, `BulletList`, `Table` 중 알맞은 객체로 바뀌고, 렌더러도 이 값으로 어떻게 그릴지 정합니다.

</details>

**문제 3.** `blocks: list[Metric | BulletList | Table]`에서 `|`는 무슨 뜻입니까?

<details>
<summary>정답 보기</summary>

"또는"입니다. 블록 목록인데 각 블록은 숫자 칸 **또는** 목록 **또는** 표라는 뜻입니다.

</details>

**문제 4.** 같은 코드인데 질문마다 화면 모양이 달라지는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

화면의 구성(어떤 블록을 몇 개, 어떤 순서로 쓸지)을 **Claude가 요청 내용을 보고 정하기** 때문입니다. 우리 코드는 주문서를 그대로 그릴 뿐이라 주문서가 바뀌면 화면이 바뀝니다.

</details>

**문제 5.** 표의 한 행이 `["3"]`처럼 열 개수(2)보다 짧을 때 `(row + [""] * width)[:width]`는 어떤 결과를 만듭니까?

<details>
<summary>정답 보기</summary>

`["3", ""]`입니다. `row + [""] * 2`는 `["3", "", ""]`이고, 앞의 `width`(2)개만 남기면 `["3", ""]`입니다. 긴 행은 같은 식으로 잘려서, 항상 열 개수와 같은 길이가 됩니다.

</details>

**문제 6.** 화면을 그리는 렌더러를 `chatbot.py`가 아니라 `streamlit_app.py`에 둔 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

`chatbot.py`는 화면과 상관없이 어디서나(터미널, 웹) 쓸 수 있는 "두뇌"로 두고, Streamlit에 의존하는 화면 코드는 화면 파일에 분리하기 위해서입니다. 이렇게 하면 터미널 테스트에서도 `chatbot.py`를 그대로 쓸 수 있습니다.

</details>

### 핵심 정리

- Generative UI는 AI의 출력이 글이 아니라 **화면**이 되는 방식입니다. Claude는 **주문서**를 쓰고, 앱은 **미리 만들어 둔 부품**으로 그립니다. 모델은 앱이 정한 목록에서 고를 뿐이라 예측할 수 있고 안전합니다.
- 블록 종류는 Pydantic 양식 `class`로 만들고, `type` 이름표와 `A | B | C`로 구분합니다. 브랜치 31의 `with_structured_output`으로 Claude가 주문서를 쓰게 합니다.
- 렌더러는 블록의 `type`에 따라 `st.metric`, `st.table` 등으로 그립니다. 주문서가 바뀌면 화면이 바뀝니다.
- 두뇌(`chatbot.py`: 양식, 주문서 함수, `fix_screen`)와 화면(`streamlit_app.py`: 렌더러)을 나눕니다.
- Claude가 쓴 주문서는 **검증하고 고쳐서** 씁니다. 행 길이 맞추기, 블록 수 제한, 빈 표 건너뛰기를 하고 고친 내용은 안내 글로 알려 줍니다.
- 입력 Token에는 양식 설명이 함께 포함되어 한 줄 질문에도 1,100대가 나왔습니다.
- 다음 브랜치(33)는 Tool Calling입니다.
