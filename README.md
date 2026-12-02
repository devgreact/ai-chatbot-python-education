## 31. Structured Output

> 브랜치: `31` / 학습 시간: 3시간

### 목표

- Claude의 답을 **글이 아니라 정해진 양식(칸)에 채운 값**으로 받는 이유와 방법을 이해합니다.
- 파이썬 `class`와 Pydantic `BaseModel`로 양식을 만듭니다.
- `with_structured_output`으로 Claude가 양식을 채우게 하고, `result.score`처럼 칸을 바로 꺼내 씁니다.
- 칸에 설명(`Field`), 범위(`ge`, `le`), 정해진 값(`Literal`), 목록(`list[str]`)을 붙여 양식을 다듬습니다.
- `include_raw=True`로 Token 수를 확인하고, 양식에 안 맞는 답이 와도 프로그램이 멈추지 않게 만듭니다.
- 양식과 분석 함수를 `chatbot.py`로 정리하고, 웹 앱에 "후기 분석" 화면을 붙입니다.

### 핵심 개념

| 개념                               | 설명                                                                                                                                                                                                              |
| ---------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 자유 글 vs 구조화된 값             | 글은 사람이 읽기에 좋지만 프로그램이 값을 꺼내기 어렵습니다. 칸이 정해진 값은 `result.score`처럼 바로 꺼내 쓰고 계산할 수 있습니다. 편지와 **신청서 양식**의 차이입니다.                                          |
| `class 이름(BaseModel):`           | 양식을 만드는 문장입니다. 이름은 관례상 첫 글자를 대문자로 씁니다.                                                                                                                                                |
| 칸                                 | `칸이름: 종류` 모양입니다. 예: `score: int`                                                                                                                                                                       |
| 객체                               | 양식을 채운 것입니다. `Review(sentiment="긍정", score=4)`                                                                                                                                                         |
| `객체.칸이름`                      | 칸을 꺼냅니다. 딕셔너리의 `객체["칸이름"]`과 같은 일을 합니다.                                                                                                                                                    |
| Pydantic                           | 칸의 종류를 검사하고, 바꿀 수 있는 값은 바꿔 주는 도구입니다. `langchain-anthropic`과 함께 설치됩니다.                                                                                                            |
| `ValidationError`                  | 양식에 맞지 않는 값을 넣었을 때 나는 오류입니다.                                                                                                                                                                  |
| `.model_dump()`                    | 객체를 딕셔너리로 바꿉니다.                                                                                                                                                                                       |
| `.model_validate({...})`           | 딕셔너리를 양식에 맞는지 검사하면서 객체로 만듭니다.                                                                                                                                                              |
| `e.errors()`                       | 틀린 칸마다 위치(`loc`)와 이유(`msg`)를 알려 줍니다.                                                                                                                                                              |
| `Field(description="...")`         | 칸에 설명을 붙입니다. Claude가 이 설명을 보고 무엇을 넣을지 판단합니다.                                                                                                                                           |
| `Field(..., ge=1, le=5)`           | 숫자 범위입니다. `ge`는 이상, `le`는 이하입니다.                                                                                                                                                                  |
| `Literal["긍정", "부정", "중립"]`  | 이 값들 중 하나만 들어갈 수 있는 칸입니다.                                                                                                                                                                        |
| `list[str]`                        | 글자들의 목록 칸입니다. 빈 목록도 됩니다.                                                                                                                                                                         |
| `"""설명"""`                       | `class` 바로 아래에 적으면 양식 전체의 설명이 됩니다.                                                                                                                                                             |
| JSON Schema                        | `class`를 Claude에게 전달하는 형식입니다. 칸 설명, 고를 수 있는 값, 범위가 들어 있습니다.                                                                                                                         |
| `llm.with_structured_output(양식)` | 답을 양식에 맞추도록 시키는 새 모델 객체를 만듭니다. 원래 `llm`은 그대로입니다.                                                                                                                                   |
| `include_raw=True`                 | 결과가 `{"parsed", "raw", "parsing_error"}` 딕셔너리로 돌아옵니다. `parsed`는 양식을 채운 결과(실패하면 `None`), `raw`는 원래 메시지(여기에 Token 수가 있음), `parsing_error`는 양식에 안 맞았을 때의 오류입니다. |
| 오류를 안내 글로                   | `include_raw`를 쓰지 않으면 양식에 안 맞는 답에서 `ValidationError`가 바로 납니다. 쓰면 `parsing_error`에 담겨서 안내 글로 바꿀 수 있습니다.                                                                      |
| `ModelRefusalError`                | 모델이 답을 거절할 때 나는 오류입니다. 이 과정에서는 다루지 않습니다.                                                                                                                                             |
| `st.radio("제목", [선택지...])`    | 여러 개 중 하나만 고르는 버튼입니다. 고른 값이 돌아옵니다.                                                                                                                                                        |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 31
git branch
```

예상 결과:

```text
On branch 30
nothing to commit, working tree clean
Switched to a new branch '31'
  01
  ...
  30
* 31
  main
```

### 질문과 답변

**Q. 이 브랜치의 과정이 뭔지 좀 쉽게 얘기해 줄 수 있니?**

A. 지금까지 Claude의 답은 "그냥 글"이었습니다. 사람이 읽기에는 좋지만 프로그램이 거기서 "긍정"이나 "4점" 같은 값을 꺼내 쓰기는 어렵고, 답의 말투가 조금만 바뀌어도 깨집니다. 그래서 **칸이 정해진 신청서 양식**을 먼저 만들어 주고 "여기에 맞춰 채워 줘"라고 시키는 것이 Structured Output입니다. 이번 브랜치에서는 ① 파이썬 `class`로 양식 만들기 ② Claude에게 양식을 주고 채우게 하기 ③ 칸에 설명·범위·정해진 값 붙이기 ④ 양식에 안 맞는 답에 대처하기 ⑤ 웹 앱에 붙이기를 합니다. 다음 브랜치들(32 Generative UI, 33 Tool Calling)도 모두 "정해진 모양으로 받는 것"이 출발점이라 바탕이 됩니다.

### 실습 2. 양식(class) 만들기: `pydantic_basic.py`

API를 부르지 않고 양식만 연습합니다. 프로젝트 최상위 폴더에 `pydantic_basic.py`를 만듭니다.

```python
# Pydantic 양식(class) 기초 (터미널 실습, API 호출 없음)

from pydantic import BaseModel, ValidationError


class Review(BaseModel):
    sentiment: str
    score: int


review = Review(sentiment="긍정", score=4)
print("양식을 채운 결과:", review)
print("감정 칸:", review.sentiment)
print("점수 칸:", review.score)

print("\n[글자 '2'를 숫자 칸에 넣으면]")
review2 = Review(sentiment="부정", score="2")
print(review2.score, type(review2.score))

print("\n[숫자로 바꿀 수 없는 글자를 넣으면]")
try:
    Review(sentiment="중립", score="높음")
except ValidationError as e:
    print("검증 오류가 났어요. 틀린 칸의 수:", e.error_count())

print("\n[딕셔너리로 바꾸기]")
print(review.model_dump())
```

```bash
python pydantic_basic.py
```

예상 결과 (Pydantic 2.13.5 환경에서 실행해 확인한 결과입니다):

```text
양식을 채운 결과: sentiment='긍정' score=4
감정 칸: 긍정
점수 칸: 4

[글자 '2'를 숫자 칸에 넣으면]
2 <class 'int'>

[숫자로 바꿀 수 없는 글자를 넣으면]
검증 오류가 났어요. 틀린 칸의 수: 1

[딕셔너리로 바꾸기]
{'sentiment': '긍정', 'score': 4}
```

- `"2"`(글자)를 숫자 칸에 넣으면 `2`(정수)로 자동으로 바뀝니다. 바꿀 수 있는 값은 바꿔 줍니다.
- `"높음"`은 숫자로 바꿀 수 없어서 오류가 납니다. 양식에 맞지 않는 값을 걸러 주는 것입니다.
- 사용하는 Pydantic 버전에 따라 동작이 다를 수 있습니다.

### 질문과 답변

**Q. `pydantic_basic` 이걸 발음을 어떻게 해야 되?**

A. **"파이단틱 베이식"** 에 가깝게 읽으면 됩니다. pydantic은 파이-댄-틱(`/paɪˈdæntɪk/`), basic은 베이식입니다. 영어 단어 _pedantic_(꼬치꼬치 따지는)에서 따온 이름이라는 설명이 많지만 정확한 유래는 확인하지 못했습니다. "파이던틱", "파이댄틱"으로 읽는 사람도 많아서 한 가지로 정해져 있지는 않습니다. 언더바(`_`)는 보통 읽지 않거나 "언더스코어"라고 합니다.

| 증상                                              | 원인과 해결                                                  |
| ------------------------------------------------- | ------------------------------------------------------------ |
| `ModuleNotFoundError: No module named 'pydantic'` | 가상환경이 꺼져 있습니다. 프롬프트의 `(.venv)`를 확인합니다. |
| `IndentationError`                                | `sentiment`, `score` 줄 앞에 공백 4칸이 있는지 확인합니다.   |

### 실습 3. Claude에게 양식을 주고 채우게 하기: `structured_first.py`

[LangChain 문서](https://docs.langchain.com/oss/python/langchain/models)에 따르면 `with_structured_output`은 모델의 답을 내가 정한 스키마에 맞게 제한하고, 스키마로 Pydantic 모델을 주면 Pydantic 객체가 돌아옵니다. 프로젝트 최상위 폴더에 `structured_first.py`를 만듭니다.

```python
# 구조화된 답 받기: 첫 번째 실습 (터미널 실습)

import tomllib
from pydantic import BaseModel
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)


class Review(BaseModel):
    sentiment: str
    score: int


llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

structured_llm = llm.with_structured_output(Review)

text = "배송이 정말 빨랐고 포장도 꼼꼼했어요. 다만 색이 사진보다 조금 어두웠어요."
result = structured_llm.invoke(f"다음 상품 후기를 분석해 주세요.\n\n후기: {text}")

print("돌아온 것의 종류:", type(result).__name__)
print("전체:", result)
print("감정 칸:", result.sentiment)
print("점수 칸:", result.score)
print("점수에 1을 더하면:", result.score + 1)
```

```bash
python structured_first.py
```

예상 결과 (Claude를 실제로 호출한 결과라 값은 다를 수 있습니다):

```text
돌아온 것의 종류: Review
전체: sentiment='긍정' score=4
감정 칸: 긍정
점수 칸: 4
점수에 1을 더하면: 5
```

- 첫 줄이 `Review`이고, 마지막 줄이 숫자 계산 결과면 성공입니다. 글이었다면 불가능한 계산입니다.
- 이 양식에는 "어떤 값을 넣어야 하는지"를 적지 않았기 때문에 감정 표현이 "긍정", "positive" 등으로 달라지거나 점수 범위(1~5? 1~10?)를 Claude가 마음대로 정할 수 있습니다. 실습 4에서 고칩니다.
- 문법과 `with_structured_output`으로 모델 객체가 만들어지는 것까지만 확인했고, Claude를 실제로 호출한 결과는 예상입니다.

| 증상                                                     | 원인과 해결                                                               |
| -------------------------------------------------------- | ------------------------------------------------------------------------- |
| `FileNotFoundError: .streamlit/secrets.toml`             | 프로젝트 최상위 폴더에서 실행했는지 확인합니다.                           |
| `AuthenticationError`                                    | `secrets.toml`의 `ANTHROPIC_API_KEY`를 확인합니다.                        |
| `NotFoundError`                                          | 모델 이름 `claude-haiku-5-5`의 철자를 확인합니다.                         |
| `AttributeError: 'dict' object has no attribute 'score'` | `with_structured_output`에 `Review`가 아닌 다른 것을 넘겼는지 확인합니다. |

### 실습 4. 양식 다듬기: `structured_fields.py`

프로젝트 최상위 폴더에 `structured_fields.py`를 만듭니다.

```python
# 양식 다듬기: 설명, 목록, 정해진 값 (터미널 실습)

import json
import tomllib
from typing import Literal
from pydantic import BaseModel, Field
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)


class Review(BaseModel):
    """상품 후기 분석 결과"""

    sentiment: Literal["긍정", "부정", "중립"] = Field(description="후기 전체의 감정")
    score: int = Field(description="만족도 점수. 1(매우 불만)부터 5(매우 만족)까지", ge=1, le=5)
    good_points: list[str] = Field(description="후기에서 좋다고 한 점들. 없으면 빈 목록")
    bad_points: list[str] = Field(description="후기에서 아쉽다고 한 점들. 없으면 빈 목록")


print("[Claude가 받는 양식]")
print(json.dumps(Review.model_json_schema(), ensure_ascii=False, indent=2))

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
structured_llm = llm.with_structured_output(Review)

texts = [
    "배송이 정말 빨랐고 포장도 꼼꼼했어요. 다만 색이 사진보다 조금 어두웠어요.",
    "일주일 만에 고장 났어요. 고객센터도 연결이 안 됩니다.",
    "그냥 평범해요.",
]

for text in texts:
    result = structured_llm.invoke(f"다음 상품 후기를 분석해 주세요.\n\n후기: {text}")
    print("\n후기:", text)
    print("감정:", result.sentiment, "/ 점수:", result.score)
    print("좋은 점:", result.good_points)
    print("아쉬운 점:", result.bad_points)
    print("좋은 점 개수:", len(result.good_points))
```

```bash
python structured_fields.py
```

**첫 부분(양식 출력)** 은 Claude를 부르지 않으며, `description`, `enum`(고를 수 있는 값), `minimum`/`maximum`, `array`(목록)가 들어 있는 JSON Schema가 나옵니다. 이 부분은 실행해서 확인했습니다.

```text
[Claude가 받는 양식]
{
  "description": "상품 후기 분석 결과",
  "properties": {
    "sentiment": {
      "description": "후기 전체의 감정",
      "enum": [ "긍정", "부정", "중립" ],
      ...
    },
    "score": {
      "description": "만족도 점수. 1(매우 불만)부터 5(매우 만족)까지",
      "maximum": 5,
      "minimum": 1,
      ...
```

(실제 출력은 줄이 더 많고 `enum`이 세로로 펼쳐집니다.)

**이어서 세 후기의 결과** (Claude를 실제로 호출한 결과라 예상이고 값은 조금씩 다를 수 있습니다):

```text
후기: 배송이 정말 빨랐고 포장도 꼼꼼했어요. 다만 색이 사진보다 조금 어두웠어요.
감정: 긍정 / 점수: 4
좋은 점: ['배송이 빠름', '포장이 꼼꼼함']
아쉬운 점: ['색이 사진보다 어두움']
좋은 점 개수: 2

후기: 일주일 만에 고장 났어요. 고객센터도 연결이 안 됩니다.
감정: 부정 / 점수: 1
좋은 점: []
아쉬운 점: ['일주일 만에 고장', '고객센터 연결 불가']
좋은 점 개수: 0

후기: 그냥 평범해요.
감정: 중립 / 점수: 3
좋은 점: []
아쉬운 점: []
좋은 점 개수: 0
```

- 감정은 세 값 중 하나, 점수는 1~5, 좋은 점과 아쉬운 점은 `len(...)`으로 셀 수 있는 목록입니다.
- 범위 제한(`ge`, `le`)이 Claude에게 어떻게 전달되는지는 확인하지 못했습니다. 양식에 `minimum`/`maximum`이 들어가는 것까지만 확인했습니다. Claude가 범위를 벗어난 값을 주면 Pydantic이 `ValidationError`로 걸러 주는 것은 작은 예제로 확인했습니다. (감정에 `"좋음"`, 점수에 `9`를 넣으면 각각 1개 칸 오류)

| 증상                                       | 원인과 해결                                                                             |
| ------------------------------------------ | --------------------------------------------------------------------------------------- |
| `NameError: name 'Literal' is not defined` | `from typing import Literal`이 빠졌습니다.                                              |
| `NameError: name 'Field' is not defined`   | `from pydantic import BaseModel, Field`를 확인합니다.                                   |
| 양식 출력의 한글이 깨짐                    | `ensure_ascii=False`가 빠졌습니다.                                                      |
| `ValidationError`                          | Claude의 값이 양식을 벗어났습니다. 한 번 더 실행해 보고, 실습 5에서 대처 방법을 봅니다. |

### 실습 5. Token 확인과 양식에 안 맞는 답 다루기: `structured_raw.py`

`include_raw=True`를 쓰면 결과가 `{"parsed", "raw", "parsing_error"}` 딕셔너리로 돌아옵니다. `include_raw`를 쓰지 않으면 양식에 안 맞는 답이 올 때 `ValidationError`가 바로 터지는 것을 가짜 응답으로 확인했습니다. 프로젝트 최상위 폴더에 `structured_raw.py`를 만듭니다.

```python
# Token 확인과 양식에 안 맞는 답 다루기 (터미널 실습)

import tomllib
from typing import Literal
import anthropic
from pydantic import BaseModel, Field, ValidationError
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)


class Review(BaseModel):
    """상품 후기 분석 결과"""

    sentiment: Literal["긍정", "부정", "중립"] = Field(description="후기 전체의 감정")
    score: int = Field(description="만족도 점수. 1(매우 불만)부터 5(매우 만족)까지", ge=1, le=5)
    good_points: list[str] = Field(description="후기에서 좋다고 한 점들. 없으면 빈 목록")
    bad_points: list[str] = Field(description="후기에서 아쉽다고 한 점들. 없으면 빈 목록")


llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
raw_llm = llm.with_structured_output(Review, include_raw=True)


def analyze_review(text):
    # 돌려주는 값: (분석 결과 또는 None, 입력 Token, 출력 Token, 안내 글)
    if text.strip() == "":
        return None, 0, 0, "후기가 비어 있어요."

    try:
        result = raw_llm.invoke(f"다음 상품 후기를 분석해 주세요.\n\n후기: {text}")
    except anthropic.APIError as e:
        return None, 0, 0, f"Claude 호출 중 오류가 났어요: {e}"

    usage = result["raw"].usage_metadata
    in_tokens = usage["input_tokens"]
    out_tokens = usage["output_tokens"]

    if result["parsing_error"] is not None:
        return None, in_tokens, out_tokens, f"양식에 맞지 않는 답이 왔어요: {result['parsing_error']}"

    return result["parsed"], in_tokens, out_tokens, ""


print("[1] 정상 분석")
review, in_tokens, out_tokens, message = analyze_review("배송이 빠르고 포장이 좋아요. 가격이 조금 비싸요.")
print("결과:", review)
print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
print("안내 글:", repr(message))

print("\n[2] 빈 후기")
review, in_tokens, out_tokens, message = analyze_review("   ")
print("결과:", review)
print("안내 글:", message)

print("\n[3] 양식에 안 맞는 값이 들어오면 (직접 만든 값으로 시험)")
try:
    Review.model_validate({"sentiment": "좋음", "score": 9, "good_points": [], "bad_points": []})
except ValidationError as e:
    print("틀린 칸의 수:", e.error_count())
    for error in e.errors():
        print(" -", error["loc"], ":", error["msg"])
```

```bash
python structured_raw.py
```

예상 결과: **[2]와 [3]은 Claude를 부르지 않아서 항상 같은 결과**이고 실행해 확인했습니다. [1]은 Claude를 호출한 결과라 예상이며 숫자와 내용은 다를 수 있습니다.

```text
[1] 정상 분석
결과: sentiment='긍정' score=4 good_points=['배송이 빠름', '포장이 좋음'] bad_points=['가격이 비쌈']
입력 NNN Token, 출력 NN Token
안내 글: ''

[2] 빈 후기
결과: None
안내 글: 후기가 비어 있어요.

[3] 양식에 안 맞는 값이 들어오면 (직접 만든 값으로 시험)
틀린 칸의 수: 2
 - ('sentiment',) : Input should be '긍정', '부정' or '중립'
 - ('score',) : Input should be less than or equal to 5
```

- [1]의 입력 Token에는 후기 글뿐 아니라 양식 설명도 포함될 수 있습니다. 정확히 어떻게 전달되는지는 확인하지 못했습니다.
- 양식에 안 맞는 실제 Claude 답은 마음대로 일으킬 수 없어서 [3]은 직접 만든 값으로 시험했습니다.
- 모델이 답을 거절하면 `ModelRefusalError`가 난다고 공식 문서에 나옵니다. 이름이 `langchain_core.exceptions`에 있는 것은 확인했지만 거절을 일으켜 보지는 못했고, 이 코드에서는 다루지 않습니다.

| 증상                                                       | 원인과 해결                                               |
| ---------------------------------------------------------- | --------------------------------------------------------- |
| `KeyError: 'raw'` / `'Review' object is not subscriptable` | `include_raw=True`를 빠뜨렸습니다.                        |
| 안내 글에 `양식에 맞지 않는 답이 왔어요`                   | 정상 처리된 것입니다. 계속되면 안내 글 전체를 확인합니다. |

### 실습 6. `chatbot.py`로 정리: `structured_func_test.py`

양식과 분석 함수를 `chatbot.py`로 옮깁니다. Claude 호출 오류(`anthropic.APIError`)는 함수 안에서 잡지 않고 부르는 쪽이 잡습니다. (브랜치 22의 `ask_chain`과 같은 방식입니다.)

**① `chatbot.py` 맨 위에 두 줄을 추가합니다.**

```python
from typing import Literal
from pydantic import BaseModel, Field
```

**② `chatbot.py` 맨 끝에 추가합니다.**

```python
class Review(BaseModel):
    """상품 후기 분석 결과"""

    sentiment: Literal["긍정", "부정", "중립"] = Field(description="후기 전체의 감정")
    score: int = Field(description="만족도 점수. 1(매우 불만)부터 5(매우 만족)까지", ge=1, le=5)
    good_points: list[str] = Field(description="후기에서 좋다고 한 점들. 없으면 빈 목록")
    bad_points: list[str] = Field(description="후기에서 아쉽다고 한 점들. 없으면 빈 목록")


def make_review_llm(llm):
    return llm.with_structured_output(Review, include_raw=True)


def analyze_review(review_llm, text):
    # 돌려주는 값: (분석 결과 또는 None, 입력 Token, 출력 Token, 안내 글)
    if text.strip() == "":
        return None, 0, 0, "후기가 비어 있어요."

    result = review_llm.invoke(f"다음 상품 후기를 분석해 주세요.\n\n후기: {text}")

    usage = result["raw"].usage_metadata
    in_tokens = usage["input_tokens"]
    out_tokens = usage["output_tokens"]

    if result["parsing_error"] is not None:
        return None, in_tokens, out_tokens, f"양식에 맞지 않는 답이 왔어요: {result['parsing_error']}"

    return result["parsed"], in_tokens, out_tokens, ""
```

프로젝트 최상위 폴더에 `structured_func_test.py`를 만듭니다.

```python
# chatbot.py의 후기 분석 함수 테스트 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import analyze_review, make_review_llm

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
review_llm = make_review_llm(llm)

texts = [
    "배송이 정말 빨랐고 포장도 꼼꼼했어요. 다만 색이 사진보다 조금 어두웠어요.",
    "일주일 만에 고장 났어요. 고객센터도 연결이 안 됩니다.",
    "",
]

total_in = 0
total_out = 0

for text in texts:
    try:
        review, in_tokens, out_tokens, message = analyze_review(review_llm, text)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    total_in = total_in + in_tokens
    total_out = total_out + out_tokens

    print("\n후기:", repr(text))
    if review is None:
        print("분석하지 못했어요:", message)
    else:
        print(f"{review.sentiment} / {review.score}점 / 좋은 점 {len(review.good_points)}개, 아쉬운 점 {len(review.bad_points)}개")

print(f"\n합계: 입력 {total_in} Token, 출력 {total_out} Token")
```

```bash
python structured_func_test.py
```

예상 결과 (Claude를 호출하는 부분은 예상이고 값은 다를 수 있습니다. 가짜 응답으로 코드가 정상 동작하는 것은 확인했습니다):

```text
후기: '배송이 정말 빨랐고 포장도 꼼꼼했어요. 다만 색이 사진보다 조금 어두웠어요.'
긍정 / 4점 / 좋은 점 2개, 아쉬운 점 1개

후기: '일주일 만에 고장 났어요. 고객센터도 연결이 안 됩니다.'
부정 / 1점 / 좋은 점 0개, 아쉬운 점 2개

후기: ''
분석하지 못했어요: 후기가 비어 있어요.

합계: 입력 NNN Token, 출력 NN Token
```

세 번째(빈 후기)는 Claude를 부르지 않으므로 항상 위와 같고, 합계에도 Token이 더해지지 않습니다.

| 증상                                                                      | 원인과 해결                                              |
| ------------------------------------------------------------------------- | -------------------------------------------------------- |
| `ImportError: cannot import name 'analyze_review'`                        | ②를 추가하지 않았거나 저장하지 않았습니다.               |
| `NameError: name 'BaseModel' is not defined` / `'Literal' is not defined` | ①의 import 두 줄이 빠졌습니다.                           |
| `KeyError: 'raw'`                                                         | `make_review_llm`을 거치지 않고 일반 `llm`을 넘겼습니다. |

### 실습 7. 웹 앱에 "후기 분석" 화면

사이드바에 `st.radio("화면", ["대화", "후기 분석"])`을 두고, "후기 분석"을 고르면 분석 화면을 그린 뒤 `st.stop()`으로 멈춥니다. 결과는 `st.metric`과 목록으로 칸마다 보여 줍니다. `streamlit_app.py`의 최종 전체 코드입니다.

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
    limit_messages,
    make_review_llm,
    personas,
)

st.set_page_config(page_title="AI Chat Studio", page_icon="💬")

ROOM = "web"

client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=st.secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
review_llm = make_review_llm(llm)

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

    mode = st.radio("화면", ["대화", "후기 분석"])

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

1. 로그인하면 사이드바에 **화면: 대화 / 후기 분석** 선택이 보이고, 처음에는 **대화**입니다.
2. **후기 분석**을 고르면 대화 입력창이 사라지고 `상품 후기 분석` 화면이 나옵니다.
3. 후기를 붙여 넣고 **분석하기**를 누르면 감정·점수·좋은 점·아쉬운 점이 칸으로 보입니다. (값은 Claude의 답에 따라 달라지는 예상입니다.)
4. 후기를 비우고 누르면 `후기가 비어 있어요.` 안내가 나옵니다.
5. **대화**를 고르면 대화 화면으로 돌아옵니다.

가짜 분석 함수로 화면 전환, 결과 칸 표시, 빈 입력 안내, 대화로 복귀를 시험해 확인했습니다. 실제 Claude 호출 결과는 예상입니다. 분석 화면에서도 사이드바의 챗봇 성격·엔진 설정이 보이지만 분석에는 쓰이지 않습니다. `분석하기` 결과는 누른 그 순간에만 보이고 다른 곳을 누르면 사라집니다.

| 증상                                                | 원인과 해결                                        |
| --------------------------------------------------- | -------------------------------------------------- |
| `ImportError: cannot import name 'make_review_llm'` | 실습 6 ②를 확인합니다.                             |
| `NameError: name 'mode' is not defined`             | 사이드바의 `mode = st.radio(...)` 줄이 빠졌습니다. |
| 화면을 바꿔도 대화 입력창이 그대로                  | `st.stop()` 줄이나 들여쓰기를 확인합니다.          |
| `Claude 호출 중 오류가 났어요: ...`                 | 오류 문구를 읽고 키와 모델 이름을 확인합니다.      |

### 자주 발생하는 오류

| 증상                                                                        | 원인과 해결                                                                                       |
| --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| `ModuleNotFoundError: No module named 'pydantic'`                           | 가상환경이 꺼져 있습니다. 프롬프트의 `(.venv)`를 확인합니다.                                      |
| `ValidationError`                                                           | 양식에 맞지 않는 값입니다. 칸 이름과 종류, 범위(`ge`, `le`), 정해진 값(`Literal`)을 확인합니다.   |
| `KeyError: 'raw'` / `'Review' object is not subscriptable`                  | `include_raw=True`를 빠뜨렸거나 `make_review_llm`을 거치지 않았습니다.                            |
| `NameError: name 'Literal'`(또는 `'Field'`, `'BaseModel'`) `is not defined` | 해당 import가 빠졌습니다. (`from typing import Literal`, `from pydantic import BaseModel, Field`) |
| `ImportError: cannot import name 'analyze_review'`                          | `chatbot.py` 끝에 함수를 추가하지 않았거나 저장하지 않았습니다.                                   |
| 감정이 "긍정"/"positive"처럼 제멋대로                                       | `Literal`로 고를 값을 제한하지 않았습니다.                                                        |
| 점수 범위가 제멋대로                                                        | 칸 설명에 범위를 적고 `ge`, `le`를 붙입니다.                                                      |
| 양식 출력의 한글이 깨짐                                                     | `json.dumps(..., ensure_ascii=False)`가 빠졌습니다.                                               |
| 웹 앱에서 화면을 바꿔도 변화가 없음                                         | `mode` 변수와 `if mode == "후기 분석":` 블록의 `st.stop()`을 확인합니다.                          |

### 확인 문제

**문제 1.** 자유로운 글 대신 양식에 맞춘 값으로 답을 받으면 무엇이 좋습니까?

<details>
<summary>정답 보기</summary>

프로그램이 `result.score`처럼 칸을 **바로 꺼내 쓰고 계산**할 수 있고, 답의 말투가 바뀌어도 칸의 위치가 변하지 않습니다. 글이라면 필요한 값을 글에서 잘라 내야 합니다.

</details>

**문제 2.** 다음 양식에서 `result.sentiment`에 들어갈 수 있는 값은 무엇입니까?

```python
sentiment: Literal["긍정", "부정", "중립"]
```

<details>
<summary>정답 보기</summary>

`"긍정"`, `"부정"`, `"중립"` 세 값 중 하나뿐입니다. 다른 값(`"좋음"` 등)은 `ValidationError`가 납니다.

</details>

**문제 3.** `score: int = Field(description="...", ge=1, le=5)`에서 `ge=1, le=5`와 `description`은 각각 무엇을 위한 것입니까?

<details>
<summary>정답 보기</summary>

`description`은 Claude가 무엇을 넣을지 판단하도록 **설명**을 주는 것이고, `ge=1, le=5`는 값이 1 이상 5 이하여야 한다는 **범위**입니다. 범위를 벗어나면 Pydantic이 `ValidationError`로 걸러 줍니다.

</details>

**문제 4.** `with_structured_output(Review)`와 `with_structured_output(Review, include_raw=True)`의 결과는 어떻게 다릅니까?

<details>
<summary>정답 보기</summary>

앞의 것은 `Review` 객체 하나가 돌아오고, 양식에 안 맞는 답이면 `ValidationError`가 바로 납니다. 뒤의 것은 `{"parsed", "raw", "parsing_error"}` 딕셔너리가 돌아와서 `raw`에서 Token 수를 읽을 수 있고, 양식에 안 맞는 답도 `parsing_error`에 담겨서 안내 글로 바꿔 보여 줄 수 있습니다.

</details>

**문제 5.** `analyze_review` 함수가 `anthropic.APIError`를 함수 안에서 잡지 않고 부르는 쪽이 잡게 한 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

브랜치 22의 `ask_chain`과 같은 방식으로, 함수는 분석에만 집중하고 오류를 어떻게 보여 줄지는 부르는 쪽(터미널은 `print`, 웹은 `st.error`)이 정하게 하려는 것입니다. 또 `chatbot.py`에 `import anthropic`이 없어도 되게 합니다.

</details>

**문제 6.** 웹 앱의 "후기 분석" 화면 블록 끝에 `st.stop()`을 둔 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

그 줄에서 화면 그리기를 멈춰서 아래의 대화 화면(지난 대화, 입력창)이 같이 나타나지 않게 하기 위해서입니다. "대화"를 고르면 이 블록이 건너뛰어져 대화 화면이 나옵니다.

</details>

### 핵심 정리

- 구조화된 답은 글이 아니라 **양식을 채운 값**이라서 칸을 바로 꺼내 쓰고 계산할 수 있습니다.
- 양식은 `class 이름(BaseModel):`로 만들고, `Field(description=...)`, `ge`/`le`, `Literal`, `list[str]`로 설명·범위·정해진 값·목록을 붙입니다.
- `llm.with_structured_output(양식)`으로 Claude가 양식을 채우게 합니다. 이 양식은 JSON Schema로 바뀌어 Claude에게 전달됩니다.
- `include_raw=True`를 쓰면 Token 수를 읽을 수 있고, 양식에 안 맞는 답을 `parsing_error`로 받아 프로그램이 멈추지 않게 처리할 수 있습니다.
- Claude 호출 오류는 부르는 쪽에서, 양식 오류와 빈 입력은 함수 안에서 안내 글로 처리합니다.
- 웹 앱은 `st.radio`로 화면을 고르고, 분석 결과를 `st.metric`과 목록으로 칸마다 보여 줍니다.
- 다음 브랜치(32)는 Generative UI입니다.
