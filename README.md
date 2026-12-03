## 38. 출처 표시와 검색 실패 처리

**브랜치:** `38`

### 목표

- 답변의 **출처가 실제로 근거로 쓴 조각**만 가리키게 합니다. 출처는 모델이 글로 쓰지 않고 **코드가** 붙입니다.
- 문서에 **답이 없는 질문**을 코드가 알아채서 안전하게 처리합니다.

### 핵심 개념

| 개념               | 쉬운 설명                                                                                                                  |
| ------------------ | -------------------------------------------------------------------------------------------------------------------------- |
| 조각 번호          | 찾은 조각에 `[1]`, `[2]`, `[3]`을 붙여 Claude에게 줍니다. 파일 이름은 주지 않습니다.                                       |
| 구조화 답변        | 답을 `answer`(답변), `found`(자료에 답이 있는가), `used`(근거로 쓴 번호들) 세 칸으로 받습니다. (31단계 방식)               |
| 코드가 출처를 붙임 | 모델이 낸 번호를 코드가 검사해서 파일 이름으로 바꿉니다. 범위 밖 번호와 중복은 버립니다. 모델이 출처를 지어낼 수 없습니다. |
| 고정 문구          | 코드가 정해 둔 안내 글입니다. 모델이 매번 다르게 쓰지 않습니다.                                                            |
| 점수 하한(거름망)  | 1등 점수가 너무 낮으면 Claude를 부르지 않습니다. 정답을 가려내는 판정관이 아니라 비용을 아끼는 싼 검사입니다.              |
| `found` 판정       | 실제로 "답이 있는가"를 판단하는 곳입니다. 점수만으로는 가려낼 수 없기 때문입니다.                                          |
| `status`           | 결과 상태: `ok`, `not_found`, `low_score`, `no_data`, `error`                                                              |

### 문제와 해결 방법

| 문제 (37에서 확인)                                                       | 해결                                                                          |
| ------------------------------------------------------------------------ | ----------------------------------------------------------------------------- |
| 주차장 답에 관계없는 조각의 출처가 붙고 묻지 않은 고객센터 시간을 덧붙임 | 출처를 모델이 글로 쓰지 않게 하고, `found`가 거짓이면 출처를 붙이지 않습니다. |
| 검색은 관련이 없어도 가장 가까운 조각 3개를 항상 가져옴                  | 세 단계 방어선: ① 검색 결과 0개, ② 점수 하한, ③ `found` 판정                  |

### 실습 1. 구조화 답변 받기 (`scripts/doc_structured.py`)

```bash
python -m scripts.doc_structured
```

```python
# 문서 기반 답변을 구조화 출력으로 받기 (터미널 실습)

import getpass
import tomllib
import anthropic
from google.genai import errors
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from postgrest.exceptions import APIError
from pydantic import BaseModel, Field
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
    embed_texts,
    search_chunks,
)

QUESTIONS = [
    "교환은 어떤 경우에 되나요?",
    "제주도는 배송비가 얼마인가요?",
    "주차장은 있나요?",
    "택배사는 어디인가요?",
    "우수 등급은 어떻게 유지하나요?",
]

INSTRUCTION = """당신은 초록상점 안내 도우미입니다. 아래 [참고 자료]에 있는 내용만으로 질문에 답합니다.
규칙:
1. 참고 자료에 답이 있으면 found를 true로 하고, 답에 쓴 자료의 번호를 used에 넣습니다.
2. 참고 자료에 답이 없으면 found를 false로 하고, used는 빈 목록으로 두고, answer에는 "자료에 없어서 알 수 없어요."라고만 씁니다.
3. 질문에 묻지 않은 내용은 덧붙이지 않습니다.
4. 짧고 친절하게 답합니다.

[참고 자료]
"""


class DocAnswer(BaseModel):
    """문서를 근거로 한 답변"""

    answer: str = Field(description="사용자에게 보여 줄 답변. 참고 자료에 있는 내용만 사용한다.")
    found: bool = Field(description="참고 자료에 질문의 답이 있으면 true, 없으면 false")
    used: list[int] = Field(description="답에 근거로 쓴 참고 자료 번호들. found가 false이면 빈 목록")


def build_numbered_reference(rows):
    # 찾은 조각에 [1], [2], ... 번호를 붙여 참고 자료 글 하나로 합칩니다.
    parts = []
    for number, row in enumerate(rows, start=1):
        parts.append(f"[{number}]\n{row['content']}")
    return "\n\n".join(parts)


def ask_with_documents(doc_llm, question, rows):
    # 돌려주는 값: (DocAnswer 또는 None, 입력 토큰, 출력 토큰, 안내 글)
    system_prompt = INSTRUCTION + build_numbered_reference(rows)
    result = doc_llm.invoke(
        [SystemMessage(content=system_prompt), HumanMessage(content=question)]
    )

    usage = result["raw"].usage_metadata
    in_tokens = usage["input_tokens"]
    out_tokens = usage["output_tokens"]

    if result["parsing_error"] is not None:
        return None, in_tokens, out_tokens, f"양식에 맞지 않는 답이 왔어요: {result['parsing_error']}"

    return result["parsed"], in_tokens, out_tokens, ""


with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)
doc_llm = llm.with_structured_output(DocAnswer, include_raw=True)

# 1. 질문 전부를 한 번에 임베딩
try:
    question_vectors = embed_texts(gemini, QUESTIONS, "RETRIEVAL_QUERY")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
    raise SystemExit(1)

# 2. 로그인
email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

# 3. 질문마다 검색 -> 구조화 답변
try:
    for question, vector in zip(QUESTIONS, question_vectors):
        rows = search_chunks(supabase, vector)
        doc_answer, in_tokens, out_tokens, message = ask_with_documents(doc_llm, question, rows)

        numbering = ", ".join(
            f"[{number}] {row['source']} #{row['chunk']}"
            for number, row in enumerate(rows, start=1)
        )
        print(f"\n질문: {question}")
        print(f"[번호 붙인 조각] {numbering}")
        if doc_answer is None:
            print("[오류]", message)
        else:
            print(f"found={doc_answer.found}, used={doc_answer.used}")
            print(f"[답변] {doc_answer.answer}")
        print(f"(토큰: 입력 {in_tokens}, 출력 {out_tokens})")
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)
```

실제 결과입니다.

```text
이메일: student1@example.com
비밀번호:

질문: 교환은 어떤 경우에 되나요?
[번호 붙인 조각] [1] docs/shop_guide.txt #3, [2] docs/shop_guide.txt #1, [3] docs/shop_guide.txt #4
found=True, used=[1]
[답변] 상품이 불량이거나 잘못 배송된 경우에는 받은 날부터 30일 안에 교환할 수 있습니다. 이 경우 배송비는 초록상점이 부담합니다. 단순 변심에 의한 교환은 왕복 배송비 6,000원을 고객이 부담합니다.
(토큰: 입력 1278, 출력 185)

질문: 제주도는 배송비가 얼마인가요?
[번호 붙인 조각] [1] docs/shop_guide.txt #2, [2] docs/shop_guide.txt #3, [3] docs/membership.txt #2
found=True, used=[1]
[답변] 제주도는 기본 배송비 3,000원에 추가 배송비 2,000원이 더 붙어 총 5,000원입니다. 다만 30,000원 이상 구매하면 기본 배송비가 무료이므로, 이 경우 추가 배송비 2,000원만 내시면 됩니다.
(토큰: 입력 1222, 출력 182)

질문: 주차장은 있나요?
[번호 붙인 조각] [1] docs/shop_guide.txt #5, [2] docs/shop_guide.txt #2, [3] docs/membership.txt #1
found=False, used=[]
[답변] 자료에 없어서 알 수 없어요.
(토큰: 입력 1202, 출력 91)

질문: 택배사는 어디인가요?
[번호 붙인 조각] [1] docs/shop_guide.txt #2, [2] docs/shop_guide.txt #5, [3] docs/shop_guide.txt #3
found=False, used=[]
[답변] 자료에 없어서 알 수 없어요.
(토큰: 입력 1248, 출력 91)

질문: 우수 등급은 어떻게 유지하나요?
[번호 붙인 조각] [1] docs/membership.txt #3, [2] docs/membership.txt #2, [3] docs/membership.txt #1
found=True, used=[1]
[답변] 우수 등급은 매달 1일에 다시 계산합니다. 조건을 채우지 못하면 다음 달부터 일반 등급으로 돌아갑니다.
(토큰: 입력 1148, 출력 135)
```

- 답이 있는 질문은 `found=True`이고 `used`의 `[1]`이 실제로 답이 든 조각입니다.
- 문서에 없는 주차장과 택배사는 `found=False`, `used=[]`이고 37에서 문제였던 덧붙임과 오해를 부르는 출처가 없습니다.
- 입력 토큰이 37(468~602)의 약 2배(1148~1278)가 됐습니다. 지시문과 구조화 출력의 양식 설명이 함께 전송되기 때문으로 보입니다. 비용은 45단계에서 다시 봅니다.
- 제주도 답변은 문서에 직접 적히지 않은 추론("추가 배송비 2,000원만 내시면 됩니다")을 했습니다. 실습 5에서 다룹니다.

### 실습 2. 번호를 출처로 바꾸기 (`chatbot.py`, `scripts/source_fake_test.py`)

`chatbot.py` 맨 아래에 추가했습니다. 모델이 낸 번호를 그대로 믿지 않고 코드가 검사합니다.

```python
def pick_source_rows(doc_answer, rows):
    # 답이 있다고 한 경우에만, 근거로 쓴 번호(1부터)를 조각 줄로 바꿉니다.
    # 범위 밖의 번호와 중복된 번호는 버립니다. (돌려주는 값: 줄 목록)
    if not doc_answer.found:
        return []

    picked = []
    for number in doc_answer.used:
        if number < 1 or number > len(rows):
            continue
        row = rows[number - 1]
        if row not in picked:
            picked.append(row)
    return picked


def format_sources(picked):
    # 줄 목록을 "출처: 파일 #번호, ..." 한 줄 글로 만듭니다. 없으면 빈 글입니다.
    if not picked:
        return ""

    names = []
    for row in picked:
        names.append(f"{row['source']} #{row['chunk']}")
    return "출처: " + ", ".join(names)
```

```bash
python -m scripts.source_fake_test
```

```python
# 번호를 출처로 바꾸는 함수를 가짜 데이터로 확인하기 (터미널 실습)

from types import SimpleNamespace
from chatbot import format_sources, pick_source_rows

rows = [
    {"source": "docs/shop_guide.txt", "chunk": 3, "content": "교환 안내"},
    {"source": "docs/shop_guide.txt", "chunk": 1, "content": "환불 규정"},
    {"source": "docs/membership.txt", "chunk": 2, "content": "등급 혜택"},
]

cases = [
    ("정상: 1번만 사용", SimpleNamespace(found=True, used=[1])),
    ("순서 유지: 3번, 1번", SimpleNamespace(found=True, used=[3, 1])),
    ("중복 제거: 2번 두 번", SimpleNamespace(found=True, used=[2, 2])),
    ("범위 밖 번호 버림: 0, 4, 2", SimpleNamespace(found=True, used=[0, 4, 2])),
    ("found가 False면 없음", SimpleNamespace(found=False, used=[1])),
    ("번호가 비어 있으면 없음", SimpleNamespace(found=True, used=[])),
]

for title, doc_answer in cases:
    picked = pick_source_rows(doc_answer, rows)
    text = format_sources(picked)
    print(f"{title}: [{text}]")
```

실제 결과입니다.

```text
정상: 1번만 사용: [출처: docs/shop_guide.txt #3]
순서 유지: 3번, 1번: [출처: docs/membership.txt #2, docs/shop_guide.txt #3]
중복 제거: 2번 두 번: [출처: docs/shop_guide.txt #1]
범위 밖 번호 버림: 0, 4, 2: [출처: docs/shop_guide.txt #1]
found가 False면 없음: []
번호가 비어 있으면 없음: []
```

- 번호 3은 `rows` 목록의 세 번째 줄(`membership.txt #2`)입니다. 번호는 1부터, 목록 위치는 0부터라서 `rows[number - 1]`로 꺼냅니다.
- 이 시험은 Gemini와 Claude를 부르지 않아 무료이고 결과가 항상 같습니다.

### 실습 3. 점수 재서 거름망 정하기 (`scripts/score_probe.py`)

질문을 세 종류로 나눠 1등 조각의 점수를 쟀습니다. Claude는 부르지 않습니다.

```bash
python -m scripts.score_probe
```

```python
# 질문 종류별 검색 점수 비교하기 (터미널 실습, Claude는 부르지 않습니다)

import getpass
import tomllib
from google.genai import errors
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
    embed_texts,
    search_chunks,
)

GROUPS = [
    (
        "답 있음",
        [
            "환불은 며칠 안에 되나요?",
            "배송은 얼마나 걸려요?",
            "멤버십에 어떻게 가입하나요?",
            "등급이 올라가면 어떤 혜택이 있나요?",
            "고객센터는 몇 시까지 운영하나요?",
            "교환은 어떤 경우에 되나요?",
            "제주도는 배송비가 얼마인가요?",
            "우수 등급은 어떻게 유지하나요?",
        ],
    ),
    (
        "없음(가게 관련)",
        [
            "주차장은 있나요?",
            "택배사는 어디인가요?",
            "선물 포장도 해 주나요?",
            "매장 위치가 어디인가요?",
        ],
    ),
    (
        "없음(무관)",
        [
            "오늘 서울 날씨는 어때요?",
            "파이썬에서 리스트를 만드는 방법을 알려 주세요.",
            "점심 메뉴 추천해 주세요.",
        ],
    ),
]

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

# 1. 질문과 종류 이름을 한 줄로 펴기
questions = []
labels = []
for label, items in GROUPS:
    for item in items:
        questions.append(item)
        labels.append(label)

# 2. 질문 전부를 한 번에 임베딩
try:
    vectors = embed_texts(gemini, questions, "RETRIEVAL_QUERY")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
    raise SystemExit(1)

# 3. 로그인
email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

# 4. 질문마다 1등, 2등 점수 재기
scores = {}
try:
    for label, question, vector in zip(labels, questions, vectors):
        rows = search_chunks(supabase, vector, 2)
        top = rows[0]["similarity"]
        gap = top - rows[1]["similarity"]
        if label not in scores:
            scores[label] = []
        scores[label].append(top)
        print(f"{label:<10} 1등 {top:.3f}  격차 {gap:.3f}  {question}")
except APIError as e:
    print("검색하지 못했어요:", e.message)

# 5. 종류별 요약
print()
for label, values in scores.items():
    print(f"{label:<10} 1등 점수 범위: {min(values):.3f} ~ {max(values):.3f}")

auth_sign_out(supabase)
```

실제 결과입니다.

```text
이메일: student1@example.com
비밀번호:
답 있음       1등 0.716  격차 0.044  환불은 며칠 안에 되나요?
답 있음       1등 0.738  격차 0.068  배송은 얼마나 걸려요?
답 있음       1등 0.745  격차 0.095  멤버십에 어떻게 가입하나요?
답 있음       1등 0.771  격차 0.050  등급이 올라가면 어떤 혜택이 있나요?
답 있음       1등 0.795  격차 0.152  고객센터는 몇 시까지 운영하나요?
답 있음       1등 0.753  격차 0.087  교환은 어떤 경우에 되나요?
답 있음       1등 0.749  격차 0.088  제주도는 배송비가 얼마인가요?
답 있음       1등 0.814  격차 0.091  우수 등급은 어떻게 유지하나요?
없음(가게 관련)  1등 0.619  격차 0.002  주차장은 있나요?
없음(가게 관련)  1등 0.682  격차 0.044  택배사는 어디인가요?
없음(가게 관련)  1등 0.650  격차 0.026  선물 포장도 해 주나요?
없음(가게 관련)  1등 0.646  격차 0.001  매장 위치가 어디인가요?
없음(무관)     1등 0.569  격차 0.020  오늘 서울 날씨는 어때요?
없음(무관)     1등 0.569  격차 0.024  파이썬에서 리스트를 만드는 방법을 알려 주세요.
없음(무관)     1등 0.652  격차 0.035  점심 메뉴 추천해 주세요.

답 있음       1등 점수 범위: 0.716 ~ 0.814
없음(가게 관련)  1등 점수 범위: 0.619 ~ 0.682
없음(무관)     1등 점수 범위: 0.569 ~ 0.652
```

| 종류                  | 1등 점수 범위 |
| --------------------- | ------------- |
| 답 있음 (8개)         | 0.716 ~ 0.814 |
| 없음 (가게 관련, 4개) | 0.619 ~ 0.682 |
| 없음 (전혀 무관, 3개) | 0.569 ~ 0.652 |

- 이 15개에서는 0.683~0.715 사이로 선을 그을 수도 있어 보이지만, 표본이 작고(질문 15개, 문서 2개) 최저 점수 0.716에 너무 가깝습니다. 정답이 있는 질문을 거절하는 실패가 더 나쁘므로 **느슨한 하한 0.60**으로 정했습니다. 이 15개 중 날씨와 파이썬 질문(0.569)만 걸러집니다.
- 1등과 2등의 격차는 "답 있음" 0.044~0.152, "없음" 0.001~0.044로 0.044에서 겹쳐서 기준으로 쓰지 않습니다.
- 문서가 늘거나 임베딩 설정이 바뀌면 이 값을 다시 재야 합니다. (45단계에서 점검)

### 실습 4. 함수로 합치기 (`chatbot.py`, `scripts/doc_func_test.py`)

`chatbot.py` 맨 위의 `from langchain_core.messages import ...` 줄에 `SystemMessage`를 추가하고, 맨 아래에 아래를 추가했습니다. 37의 `answer_with_documents`는 그대로 두고, 새 함수는 `answer_with_sources`입니다.

```python
MIN_TOP_SIMILARITY = 0.60
MSG_NO_DATA = "검색할 수 있는 문서가 없어요. 문서를 먼저 저장해 주세요."
MSG_LOW_SCORE = "문서에서 관련 내용을 찾지 못했어요."
MSG_ERROR = "답변을 만들지 못했어요. 다시 시도해 주세요."

DOC_INSTRUCTION = """당신은 초록상점 안내 도우미입니다. 아래 [참고 자료]에 있는 내용만으로 질문에 답합니다.
규칙:
1. 참고 자료에 답이 있으면 found를 true로 하고, 답에 쓴 자료의 번호를 used에 넣습니다.
2. 참고 자료에 답이 없으면 found를 false로 하고, used는 빈 목록으로 두고, answer에는 "자료에 없어서 알 수 없어요."라고만 씁니다.
3. 자료에 직접 적힌 내용만 씁니다. 계산이나 추측으로 자료에 없는 규정을 만들지 않습니다. 예를 들어 자료에 "A이면 무료"와 "B이면 2,000원 추가"가 따로 적혀 있고, A와 B가 함께 해당될 때의 규정이 없으면 함께 해당되는 경우는 "자료에 없어서 알 수 없어요."라고 말합니다. 자료에 없는 내용을 "자료에 나와 있다"고 말하지 않습니다.
4. 질문에 묻지 않은 내용은 덧붙이지 않습니다.
5. 짧고 친절하게 답합니다.

[참고 자료]
"""


class DocAnswer(BaseModel):
    """문서를 근거로 한 답변"""

    answer: str = Field(description="사용자에게 보여 줄 답변. 참고 자료에 있는 내용만 사용한다.")
    found: bool = Field(description="참고 자료에 질문의 답이 있으면 true, 없으면 false")
    used: list[int] = Field(description="답에 근거로 쓴 참고 자료 번호들. found가 false이면 빈 목록")


def make_doc_llm(llm):
    return llm.with_structured_output(DocAnswer, include_raw=True)


def build_numbered_reference(rows):
    # 찾은 조각에 [1], [2], ... 번호를 붙여 참고 자료 글 하나로 합칩니다.
    parts = []
    for number, row in enumerate(rows, start=1):
        parts.append(f"[{number}]\n{row['content']}")
    return "\n\n".join(parts)


def ask_with_documents(doc_llm, question, rows):
    # 돌려주는 값: (DocAnswer 또는 None, 입력 토큰, 출력 토큰, 안내 글)
    system_prompt = DOC_INSTRUCTION + build_numbered_reference(rows)
    result = doc_llm.invoke(
        [SystemMessage(content=system_prompt), HumanMessage(content=question)]
    )

    usage = result["raw"].usage_metadata
    in_tokens = usage["input_tokens"]
    out_tokens = usage["output_tokens"]

    if result["parsing_error"] is not None:
        return None, in_tokens, out_tokens, f"양식에 맞지 않는 답이 왔어요: {result['parsing_error']}"

    return result["parsed"], in_tokens, out_tokens, ""


def make_rag_result(answer, sources, status, input_tokens=0, output_tokens=0):
    return {
        "answer": answer,
        "sources": sources,
        "status": status,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
    }


def answer_with_sources(gemini, supabase, doc_llm, question, top_k=RAG_TOP_K):
    # 문서를 찾아 답하고, 근거 출처를 코드로 붙입니다. (돌려주는 값: make_rag_result의 딕셔너리)
    # status: ok(답 있음), not_found(자료에 답 없음), low_score(점수 낮아 Claude 안 부름),
    #         no_data(검색 결과 없음, Claude 안 부름), error(양식 오류)
    query_vector = embed_texts(gemini, [question], "RETRIEVAL_QUERY")[0]
    rows = search_chunks(supabase, query_vector, top_k)

    if not rows:
        return make_rag_result(MSG_NO_DATA, [], "no_data")

    if rows[0]["similarity"] < MIN_TOP_SIMILARITY:
        return make_rag_result(MSG_LOW_SCORE, [], "low_score")

    doc_answer, in_tokens, out_tokens, message = ask_with_documents(doc_llm, question, rows)

    if doc_answer is None:
        return make_rag_result(MSG_ERROR, [], "error", in_tokens, out_tokens)

    if not doc_answer.found:
        return make_rag_result(doc_answer.answer, [], "not_found", in_tokens, out_tokens)

    picked = pick_source_rows(doc_answer, rows)
    return make_rag_result(doc_answer.answer, picked, "ok", in_tokens, out_tokens)
```

| 순서 | 상황                 | 처리                                                                  | Claude 호출 |
| ---- | -------------------- | --------------------------------------------------------------------- | ----------- |
| ①    | 검색 결과 0개        | `no_data`: "검색할 수 있는 문서가 없어요. 문서를 먼저 저장해 주세요." | 안 함       |
| ②    | 1등 점수가 0.60 미만 | `low_score`: "문서에서 관련 내용을 찾지 못했어요."                    | 안 함       |
| ③    | `found=False`        | `not_found`: "자료에 없어서 알 수 없어요." 출처 없음                  | 함          |
| ④    | `found=True`         | `ok`: 답변 + 출처 (코드가 번호를 변환)                                | 함          |
| ⑤    | 양식 오류            | `error`: "답변을 만들지 못했어요. 다시 시도해 주세요."                | 함          |

```bash
python -m scripts.doc_func_test
```

```python
# 출처와 검색 실패 처리를 합친 함수를 확인하기 (터미널 실습)

import getpass
import tomllib
import anthropic
from google.genai import errors
from langchain_anthropic import ChatAnthropic
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    answer_with_sources,
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
    format_sources,
    make_doc_llm,
)

QUESTIONS = [
    "교환은 어떤 경우에 되나요?",
    "제주도는 배송비가 얼마인가요?",
    "주차장은 있나요?",
    "오늘 서울 날씨는 어때요?",
]


def show(question, result):
    print(f"\n질문: {question}")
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

try:
    # 1. 로그인 전: 검색 결과가 없어야 하고, Claude는 불리지 않습니다.
    result = answer_with_sources(gemini, supabase, doc_llm, "환불은 며칠 안에 되나요?")
    print("[로그인 전]", result["status"], "-", result["answer"])

    # 2. 로그인
    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    # 3. 질문마다 답변
    for question in QUESTIONS:
        show(question, answer_with_sources(gemini, supabase, doc_llm, question))
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)
```

실제 결과입니다.

```text
[로그인 전] no_data - 검색할 수 있는 문서가 없어요. 문서를 먼저 저장해 주세요.
이메일: student1@example.com
비밀번호:

질문: 교환은 어떤 경우에 되나요?
[상태] ok
[답변] 상품이 불량이거나 잘못 배송된 경우에는 받은 날부터 30일 안에 교환할 수 있습니다. 이 경우 배송비는 초록상점이 부담합니다. 단순 변심으로 인한 교환은 왕복 배송비 6,000원을 고객이 부담합니다.
출처: docs/shop_guide.txt #3
(토큰: 입력 1333, 출력 186)

질문: 제주도는 배송비가 얼마인가요?
[상태] ok
[답변] 제주도는 기본 배송비 3,000원에 추가로 2,000원이 더 붙어 총 5,000원입니다. 다만 30,000원 이상 구매하면 기본 배송비가 무료이므로, 이 경우 제주 추가 배송비 2,000원만 붙는 것으로 자료에 나와 있습니다.
출처: docs/shop_guide.txt #2
(토큰: 입력 1277, 출력 193)

질문: 주차장은 있나요?
[상태] not_found
[답변] 자료에 없어서 알 수 없어요.
(토큰: 입력 1257, 출력 91)

질문: 오늘 서울 날씨는 어때요?
[상태] low_score
[답변] 문서에서 관련 내용을 찾지 못했어요.
(토큰: 입력 0, 출력 0)
```

- 로그인 전에는 `no_data`이고 Claude를 부르지 않았습니다. (RLS)
- 주차장은 `not_found`이고 출처가 없습니다. 같은 질문을 37의 `answer_with_documents`로 돌리면 이번에도 묻지 않은 고객센터 시간을 덧붙이고 무관한 `#5`를 출처로 달았습니다. 38의 코드가 그 문제를 막는다는 것이 나란히 확인됐습니다.
- 날씨는 점수 0.569가 0.60 미만이라 `low_score`이고 토큰이 0, 0입니다. 거름망이 Claude 호출을 막았습니다.
- 제주도 답변은 첫 번째 지시문(3번 규칙)으로도 "자료에 나와 있습니다"라는 문서에 없는 단정을 했습니다. 실습 5에서 고칩니다.

### 실습 5. 같은 질문 반복해서 안정성 확인 (`scripts/doc_jeju_repeat.py`)

지시문 3번에 **구체적인 예**("A이면 무료"와 "B이면 추가"가 함께 해당될 때)와 "자료에 나와 있다고 말하지 않는다"를 추가한 뒤(실습 4의 `DOC_INSTRUCTION`이 수정된 최종 모습) 같은 질문을 3번 반복했습니다.

```bash
python -m scripts.doc_jeju_repeat
```

```python
# 같은 질문을 3번 반복해서 답이 안정적인지 확인하기 (터미널 실습)

import getpass
import tomllib
import anthropic
from google.genai import errors
from langchain_anthropic import ChatAnthropic
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    answer_with_sources,
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
    format_sources,
    make_doc_llm,
)

QUESTION = "제주도는 배송비가 얼마인가요?"
REPEAT = 3

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)
doc_llm = make_doc_llm(llm)

email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

try:
    for turn in range(1, REPEAT + 1):
        result = answer_with_sources(gemini, supabase, doc_llm, QUESTION)
        print(f"\n[{turn}번째] 상태: {result['status']}")
        print(result["answer"])
        print(format_sources(result["sources"]))
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)
```

실제 결과입니다.

```text
이메일: student1@example.com
비밀번호:

[1번째] 상태: ok
제주도는 기본 배송비 3,000원에 2,000원이 추가되어 총 5,000원입니다. 다만 30,000원 이상 구매하면 배송비가 무료입니다. 이때 제주 추가 배송비 2,000원이 적용되는지는 자료에 없어서 알 수 없어요.
출처: docs/shop_guide.txt #2

[2번째] 상태: ok
제주도는 기본 배송비 3,000원에 추가 배송비 2,000원이 더 붙어 총 5,000원입니다. 다만 30,000원 이상 구매하면 기본 배송비가 무료이며, 제주 추가 배송비 2,000원이 무료가 되는지는 자료에 없어서 알 수 없어요.
출처: docs/shop_guide.txt #2

[3번째] 상태: ok
제주도는 기본 배송비 3,000원에 2,000원이 추가되어 총 5,000원입니다. 다만 30,000원 이상 구매하면 배송비가 무료입니다. 이 경우 추가 2,000원이 무료 배송에도 붙는지는 자료에 없어서 알 수 없어요.
출처: docs/shop_guide.txt #2
```

- 3번 모두 문서에 직접 적힌 5,000원까지만 말하고, **함께 해당될 때의 규정은 "자료에 없다"**고 구분했습니다.
- **알려진 한계:** 표본이 3번뿐이라 항상 그렇다는 보장은 아닙니다. 이 판단은 모델이 하므로 프롬프트로 줄일 수는 있어도 완전히 없앨 수는 없습니다. 질문을 늘려 측정하고 막는 방법은 45단계(평가·가드레일)에서 다룹니다.

### 질문과 답변

이번 브랜치에서는 별도 질문이 없었습니다. 실습 중 확인한 점은 위 각 실습의 설명에 적었습니다.

### 자주 발생하는 오류

| 증상                                                | 원인과 해결                                                                                                  |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `ImportError: cannot import name 'make_doc_llm'`    | `chatbot.py` 맨 아래 붙여넣기를 저장했는지 확인합니다.                                                       |
| `NameError: name 'SystemMessage' is not defined`    | `chatbot.py` 맨 위의 `from langchain_core.messages import ...` 줄에 `SystemMessage`를 추가했는지 확인합니다. |
| `NameError: name 'pick_source_rows' is not defined` | 실습 2의 함수가 `chatbot.py`에 있는지 확인합니다.                                                            |
| `SyntaxError` (`chatbot.py`)                        | `DOC_INSTRUCTION` 안에서 따옴표 `"`가 3개 연속으로 붙지 않았는지 확인합니다.                                 |
| 로그인 전에도 `ok`가 나옴                           | RLS 정책과 `security invoker` 설정을 확인합니다.                                                             |
| 정답이 있는 질문이 `low_score`로 거절됨             | 점수 하한(0.60)이 너무 높거나 문서가 바뀐 경우입니다. `score_probe`로 점수를 다시 잽니다.                    |
| 답이 없는 질문이 `not_found`가 아니라 `ok`로 나옴   | 모델의 판단 오류입니다. 지시문과 `found` 판정을 점검하고, 같은 질문을 반복해서 안정성을 확인합니다. (45단계) |
| `IndexError` (`score_probe`)                        | 검색 결과가 비었습니다. 로그인과 저장된 조각을 확인합니다.                                                   |

### 확인 문제

1. 출처를 모델이 글로 쓰게 하지 않고 코드가 붙이게 한 이유는 무엇인가요?
<details><summary>정답</summary>모델은 출처를 틀리게 쓰거나 지어낼 수 있기 때문입니다. 조각에 번호를 붙여 번호만 받고, 코드가 번호를 검사해서 파일 이름으로 바꾸면 범위 밖 번호나 지어낸 이름이 화면에 나가지 않습니다.</details>

2. `found=False`일 때 출처를 붙이지 않는 이유는 무엇인가요?
<details><summary>정답</summary>자료에 답이 없는데 출처를 붙이면 읽는 사람이 그 조각이 근거라고 오해하기 때문입니다. 검색은 관련이 없어도 가장 가까운 조각을 항상 가져오므로 검색된 조각이 곧 근거는 아닙니다.</details>

3. 점수 하한을 0.60으로 느슨하게 정한 이유는 무엇인가요?
<details><summary>정답</summary>표본이 작고 정답이 있는 질문의 최저 점수(0.716)에 가깝게 정하면 정답이 있는 질문을 거절할 위험이 있기 때문입니다. 하한은 분명히 무관한 질문에서 Claude 호출을 아끼는 거름망이고, 실제 판단은 `found`가 합니다.</details>

4. 1등과 2등의 점수 격차를 기준으로 쓰지 않은 이유는 무엇인가요?
<details><summary>정답</summary>"답 있음"(0.044~0.152)과 "없음"(0.001~0.044)의 범위가 0.044에서 겹쳐서 가려낼 수 없었기 때문입니다.</details>

5. `status`가 `low_score`일 때 토큰이 0, 0인 이유는 무엇인가요?
<details><summary>정답</summary>점수 하한 검사에서 걸러져 Claude를 부르지 않았기 때문입니다. 답을 만들기 전에 싼 검사로 막아 비용을 아끼는 것이 거름망의 목적입니다.</details>

6. 지시문에서 규칙만 말하는 것보다 구체적인 예를 넣었을 때 달라진 점은 무엇인가요?
<details><summary>정답</summary>규칙만 있을 때는 "자료에 나와 있다"는 문서에 없는 단정을 했지만, "A이면 무료"와 "B이면 추가"가 함께 해당될 때의 예를 넣자 3번 반복에서 모두 "자료에 없다"고 구분했습니다. 다만 프롬프트로 줄일 뿐 완전히 막지는 못하므로 평가로 확인해야 합니다.</details>

### 핵심 정리

- 출처는 모델이 쓰지 않습니다. 조각에 번호를 붙여 번호만 받고, **코드가** 범위·중복을 검사해서 파일 이름으로 바꿉니다.
- 답을 `answer`, `found`, `used` 세 칸으로 받고, `found`가 거짓이면 출처를 붙이지 않습니다.
- 검색은 관련이 없어도 조각을 항상 가져오므로, ① 결과 없음 ② 점수 하한 ③ `found` 판정의 세 방어선으로 막습니다.
- 점수는 정답을 가려내지 못합니다. 하한(0.60)은 비용을 아끼는 거름망이고 판단은 `found`가 합니다.
- 코드로 처리한 상태(`no_data`, `low_score`)는 Claude를 부르지 않아 토큰이 0입니다.
- 프롬프트로 모델의 단정을 줄일 수는 있지만 보장할 수 없습니다. 측정과 방어는 45단계에서 다룹니다.
- 흐름은 `answer_with_sources` 함수 하나로 정리했습니다.

참고: [Supabase: Vector columns](https://supabase.com/docs/guides/ai/vector-columns), [pgvector](https://github.com/pgvector/pgvector), [Gemini API 임베딩 문서](https://ai.google.dev/gemini-api/docs/embeddings)
