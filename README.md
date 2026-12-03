## 35. RAG 개념과 문서 로드·분할

> 브랜치: `35` / 학습 시간: 4시간

### 목표

- **RAG**(검색해서 답하기)가 무엇이고 왜 필요한지 이해합니다. 쉽게 말해 **오픈북 시험**입니다.
- 문서 파일을 파이썬으로 읽고, 글과 출처 꼬리표를 담는 **`Document`** 로 만듭니다.
- 문서를 **조각(chunk)** 으로 나누고, 조각 크기와 **겹침**이 결과에 주는 영향을 확인합니다.
- 로드와 분할을 `chatbot.py`의 함수 3개로 정리합니다. (찾기와 답하기는 브랜치 36~38에서 합니다.)

### 핵심 개념

| 개념                                | 설명                                                                                                                                                                                                                                                                                               |
| ----------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| RAG                                 | 질문을 받으면 ① 문서에서 관련 부분을 **찾고**, ② 그 부분을 질문과 함께 Claude에게 **보여 주고**, ③ Claude가 그것을 보고 **답하게** 하는 방식입니다. 내 문서나 최신 정보를 Claude가 모르는 문제를 해결합니다. ([LangChain 검색 문서](https://docs.langchain.com/oss/python/langchain/retrieval.md)) |
| 오픈북 시험                         | RAG의 비유입니다. 맨손으로 시험(문서 없이 질문)을 보면 모르는 것은 지어내기 쉽고, 교재를 펴 놓고(문서를 붙이고) 보면 정확히 답합니다.                                                                                                                                                              |
| 문서 로더                           | 파일이나 웹의 내용을 읽어 오는 도구입니다. 이번에는 `open()`으로 직접 읽는 함수를 만들었습니다.                                                                                                                                                                                                    |
| `Document`                          | **글**(`page_content`)과 **출처 꼬리표**(`metadata`)를 한 묶음으로 담는 상자입니다. ([Educative 설명](https://www.educative.io/courses/llm-bootcamp/document-loaders-and-text-splitters))                                                                                                          |
| 조각(chunk)                         | 긴 문서를 나눈 작은 단위입니다. 질문과 관련 있는 조각만 골라 쓰기 위해 나눕니다.                                                                                                                                                                                                                   |
| `RecursiveCharacterTextSplitter`    | 문단 → 줄바꿈 → 띄어쓰기 → 글자 순서로 시도하며, 가능하면 문단과 문장을 살려 자르는 분할기입니다. ([LangChain 분할기 문서](https://docs.langchain.com/oss/python/integrations/splitters/index.html))                                                                                               |
| `chunk_size`                        | 조각 하나의 **최대 글자 수**입니다.                                                                                                                                                                                                                                                                |
| `chunk_overlap`                     | 이웃한 조각끼리 **겹치게 두는 글자 수**입니다. 문장이 두 조각으로 갈라져도 문맥이 이어지게 합니다. 반드시 `chunk_size`보다 작아야 합니다. ([LangChain 청킹 문서](https://docs.langchain.com/oss/python/langchain/chunking.md))                                                                     |
| `open(파일, "r", encoding="utf-8")` | 파일을 읽기 모드로 엽니다. 한글 파일은 `encoding="utf-8"`을 꼭 적습니다.                                                                                                                                                                                                                           |
| `.read()`, `.strip()`               | 파일 전체를 글자 하나로 읽고, 앞뒤 빈 줄과 공백을 지웁니다.                                                                                                                                                                                                                                        |
| `.split("\n\n")`                    | 빈 줄 기준으로 잘라 문단 목록을 만듭니다.                                                                                                                                                                                                                                                          |
| `enumerate(목록, start=1)`          | 목록을 돌 때 **번호와 값**을 같이 줍니다.                                                                                                                                                                                                                                                          |
| `os.listdir`, `os.path.join`        | 폴더 안의 파일 이름 목록을 가져오고, 폴더와 파일 이름을 경로로 이어 줍니다.                                                                                                                                                                                                                        |
| `continue`                          | 이번 반복의 나머지를 건너뛰고 다음 반복으로 갑니다.                                                                                                                                                                                                                                                |
| `딕셔너리.get(키, 기본값)`          | 값을 꺼내되 키가 없으면 기본값을 돌려줍니다.                                                                                                                                                                                                                                                       |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 35
git branch
```

예상 결과:

```text
On branch 34
nothing to commit, working tree clean
Switched to a new branch '35'
  01
  ...
  34
* 35
  main
```

### 실습 2. 문서 없이 vs 문서를 붙여서: `scripts/rag_idea.py`

Claude에게 **가상의 가게 규정**을 문서 없이 묻고, 문서를 붙여서 다시 묻습니다. 여러 줄 글자는 `"""..."""`로 만들고, 앞에 `f`를 붙이면 `{변수}`가 값으로 바뀝니다.

```python
# RAG 아이디어: 문서 없이 물을 때 vs 문서를 붙여 물을 때 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import get_message_text

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=500,
)

# 우리 가게의 규정 문서입니다. (가상의 내용)
document = """[초록상점 환불 규정]
1. 상품을 받은 날부터 14일 안에 환불을 신청할 수 있습니다.
2. 포장을 뜯지 않은 상품만 환불됩니다.
3. 환불 신청은 고객센터 채팅으로만 받습니다.
4. 환불 금액은 신청 후 3영업일 안에 돌려드립니다."""

question1 = "초록상점에서 산 물건은 며칠 안에 환불할 수 있어요?"
question2 = "초록상점 배송비는 얼마예요?"


def ask(prompt):
    try:
        reply = llm.invoke(prompt)
    except anthropic.APIError as e:
        return f"Claude 호출 중 오류가 났어요: {e}"
    return get_message_text(reply)


print("[1] 문서 없이 물어보기 (맨손 시험)")
print("질문:", question1)
print("답:", ask(question1))

print("\n[2] 문서를 붙여서 물어보기 (오픈북 시험)")
for question in [question1, question2]:
    prompt = f"""아래 [문서]의 내용만 보고 [질문]에 답해 주세요.
문서에 없는 내용이면 '문서에 없어요'라고만 답해 주세요.

[문서]
{document}

[질문]
{question}"""
    print("질문:", question)
    print("답:", ask(prompt))
```

`chatbot`을 쓰는 파일이라 `-m` 방식으로 실행합니다.

```bash
python -m scripts.rag_idea
```

예상 결과 (Claude의 실제 응답이라 문장은 달라질 수 있습니다. 실제 응답은 확인하지 못해 **예상**입니다.)

```text
[1] 문서 없이 물어보기 (맨손 시험)
질문: 초록상점에서 산 물건은 며칠 안에 환불할 수 있어요?
답: (초록상점의 규정을 알 수 없다는 내용. 일반적인 환불 기간을 설명하며 가게에 확인하라고 안내할 수 있음)

[2] 문서를 붙여서 물어보기 (오픈북 시험)
질문: 초록상점에서 산 물건은 며칠 안에 환불할 수 있어요?
답: 상품을 받은 날부터 14일 안에 환불을 신청할 수 있어요.
질문: 초록상점 배송비는 얼마예요?
답: 문서에 없어요
```

- 문서가 없으면 Claude는 **초록상점을 모르므로** 정확히 답할 수 없습니다.
- 문서를 붙이면 **14일**이라고 답하고, 문서에 없는 질문(배송비)에는 "문서에 없어요"라고 답해야 합니다.
- 문서가 500쪽이라면 질문마다 전부 붙일 수 없습니다. 그래서 **관련 부분만 찾아서** 붙이고, 찾으려면 문서를 **조각으로 나눠야** 합니다.

| 증상                                             | 원인과 해결                                  |
| ------------------------------------------------ | -------------------------------------------- |
| `ModuleNotFoundError: No module named 'chatbot'` | `python -m scripts.rag_idea`로 실행합니다.   |
| `FileNotFoundError: .streamlit/secrets.toml`     | 프로젝트 최상위 폴더에서 실행합니다.         |
| `SyntaxError: unterminated triple-quoted string` | `"""`를 열고 닫지 않았습니다.                |
| 답이 `[{'type': 'text', ...}]`처럼 보임          | `get_message_text(reply)`를 쓰지 않았습니다. |

### 실습 3. 문서 파일 읽기: `docs/shop_guide.txt`, `scripts/rag_load.py`

프로젝트 최상위 폴더에 `docs` 폴더를 만들고, 그 안에 `shop_guide.txt`를 만듭니다. (가상의 가게 안내문입니다. **섹션 사이에 빈 줄**이 한 줄씩 있어야 합니다.)

```text
초록상점 이용 안내

1. 환불 규정
상품을 받은 날부터 14일 안에 환불을 신청할 수 있습니다. 포장을 뜯지 않은 상품만 환불됩니다. 환불 신청은 고객센터 채팅으로만 받습니다. 환불 금액은 신청 후 3영업일 안에 돌려드립니다.

2. 배송 안내
주문 후 평일 기준 2일 안에 출고됩니다. 배송비는 3,000원이며, 30,000원 이상 구매하면 무료입니다. 제주와 도서 산간 지역은 배송비가 2,000원 더 붙습니다.

3. 교환 안내
상품이 불량이거나 잘못 배송된 경우에는 받은 날부터 30일 안에 교환할 수 있습니다. 이 경우 배송비는 초록상점이 부담합니다. 단순 변심으로 인한 교환은 왕복 배송비 6,000원을 고객이 부담합니다.

4. 적립금 안내
구매 금액의 1%가 적립금으로 쌓입니다. 적립금은 1,000원부터 사용할 수 있고, 적립 후 1년이 지나면 사라집니다. 환불하면 그 주문으로 받은 적립금도 함께 회수됩니다.

5. 고객센터 안내
고객센터는 평일 오전 10시부터 오후 5시까지 운영합니다. 점심시간은 낮 12시부터 오후 1시까지입니다. 주말과 공휴일에는 운영하지 않으며, 채팅 문의는 다음 영업일에 답변드립니다.
```

`scripts/rag_load.py`:

```python
# 문서 파일을 파이썬으로 읽어 보기 (터미널 실습)

with open("docs/shop_guide.txt", "r", encoding="utf-8") as file:
    text = file.read().strip()

print("글자 수:", len(text))
print("줄 수:", len(text.split("\n")))

paragraphs = text.split("\n\n")
print("문단 수:", len(paragraphs))

print("\n[앞부분 50글자]")
print(text[:50])

print("\n[문단별 글자 수]")
for number, paragraph in enumerate(paragraphs, start=1):
    first_line = paragraph.split("\n")[0]
    print(f"{number}번 문단: {len(paragraph)}글자 / 첫 줄: {first_line}")
```

`chatbot`을 쓰지 않는 파일이라 `-m` 없이 실행합니다.

```bash
python scripts/rag_load.py
```

예상 결과 (같은 파일과 코드를 실행해 확인했습니다.)

```text
글자 수: 577
줄 수: 16
문단 수: 6

[앞부분 50글자]
초록상점 이용 안내

1. 환불 규정
상품을 받은 날부터 14일 안에 환불을 신청할 수 있

[문단별 글자 수]
1번 문단: 10글자 / 첫 줄: 초록상점 이용 안내
2번 문단: 115글자 / 첫 줄: 1. 환불 규정
3번 문단: 104글자 / 첫 줄: 2. 배송 안내
4번 문단: 120글자 / 첫 줄: 3. 교환 안내
5번 문단: 106글자 / 첫 줄: 4. 적립금 안내
6번 문단: 112글자 / 첫 줄: 5. 고객센터 안내
```

- 문서 전체가 **글자 하나**로 읽혔고, 빈 줄 기준으로 자르니 문단 6개가 되었습니다.

| 증상                                           | 원인과 해결                                                       |
| ---------------------------------------------- | ----------------------------------------------------------------- |
| `FileNotFoundError: ... 'docs/shop_guide.txt'` | 파일 위치나 이름이 다릅니다. 프로젝트 최상위 폴더에서 실행합니다. |
| `UnicodeDecodeError`                           | `encoding="utf-8"`을 빠뜨렸거나 파일이 UTF-8이 아닙니다.          |
| 문단 수가 1                                    | 섹션 사이에 빈 줄이 없습니다.                                     |

### 실습 4. Document 만들기: `scripts/rag_document.py`

글 조각에 **출처 꼬리표**를 붙입니다. `langchain-core`는 이미 설치되어 있어서 새로 설치할 것이 없습니다.

```python
# Document: 글 + 출처 꼬리표 (터미널 실습)

from langchain_core.documents import Document

# 1. Document 하나 만들어 보기
doc = Document(
    page_content="상품을 받은 날부터 14일 안에 환불을 신청할 수 있습니다.",
    metadata={"source": "docs/shop_guide.txt", "section": "환불 규정"},
)
print("[Document 하나]")
print("글:", doc.page_content)
print("꼬리표:", doc.metadata)

# 2. 파일을 읽어서 문단마다 Document 만들기
with open("docs/shop_guide.txt", "r", encoding="utf-8") as file:
    text = file.read().strip()

docs = []
for number, paragraph in enumerate(text.split("\n\n"), start=1):
    docs.append(
        Document(
            page_content=paragraph,
            metadata={"source": "docs/shop_guide.txt", "paragraph": number},
        )
    )

print(f"\n[문단마다 Document: 총 {len(docs)}개]")
for d in docs:
    print(d.metadata, "->", len(d.page_content), "글자")

print("\n[3번 Document의 글]")
print(docs[2].page_content)
```

```bash
python scripts/rag_document.py
```

예상 결과 (같은 코드를 실행해 확인했습니다.)

```text
[Document 하나]
글: 상품을 받은 날부터 14일 안에 환불을 신청할 수 있습니다.
꼬리표: {'source': 'docs/shop_guide.txt', 'section': '환불 규정'}

[문단마다 Document: 총 6개]
{'source': 'docs/shop_guide.txt', 'paragraph': 1} -> 10 글자
{'source': 'docs/shop_guide.txt', 'paragraph': 2} -> 115 글자
{'source': 'docs/shop_guide.txt', 'paragraph': 3} -> 104 글자
{'source': 'docs/shop_guide.txt', 'paragraph': 4} -> 120 글자
{'source': 'docs/shop_guide.txt', 'paragraph': 5} -> 106 글자
{'source': 'docs/shop_guide.txt', 'paragraph': 6} -> 112 글자

[3번 Document의 글]
2. 배송 안내
주문 후 평일 기준 2일 안에 출고됩니다. 배송비는 3,000원이며, 30,000원 이상 구매하면 무료입니다. 제주와 도서 산간 지역은 배송비가 2,000원 더 붙습니다.
```

- 글(`page_content`)과 꼬리표(`metadata`)가 한 묶음입니다. 꼬리표는 나중에 **출처 표시**(브랜치 38)에 씁니다.
- LangChain에는 파일을 `Document`로 읽어 주는 로더(TextLoader, PyPDFLoader 등)가 있지만 별도 패키지(`langchain-community`)가 필요해서, 지금은 직접 읽는 코드로 같은 결과를 만들었습니다.

| 증상                                                    | 원인과 해결                                       |
| ------------------------------------------------------- | ------------------------------------------------- |
| `ModuleNotFoundError: No module named 'langchain_core'` | `.venv`가 켜져 있는지 확인합니다.                 |
| `TypeError: ... unexpected keyword argument`            | `page_content=`, `metadata=`의 철자를 확인합니다. |

### 실습 5. 문서 나누기: `scripts/rag_split.py`

먼저 패키지를 설치하고 `requirements.txt`에 한 줄을 추가합니다. 마지막 줄(`supabase`) 끝에서 `Enter`를 친 뒤 **새 줄**에 적습니다. 이어 붙이면 `supabaselangchain-text-splitters`가 되어 깨집니다.

```bash
pip install langchain-text-splitters
```

```text
langchain-text-splitters
```

```bash
cat requirements.txt
```

5줄(`streamlit`, `anthropic`, `langchain-anthropic`, `supabase`, `langchain-text-splitters`)이 **각각 한 줄**로 나와야 합니다.

`scripts/rag_split.py`:

```python
# 문서 나누기: 단순 자르기 vs RecursiveCharacterTextSplitter (터미널 실습)

from langchain_text_splitters import RecursiveCharacterTextSplitter

with open("docs/shop_guide.txt", "r", encoding="utf-8") as file:
    text = file.read().strip()

# 1. 단순히 100글자씩 자르기
print("[1] 100글자씩 단순하게 자르기")
simple_chunks = []
for start in range(0, len(text), 100):
    simple_chunks.append(text[start:start + 100])

print("조각 수:", len(simple_chunks))
for number, chunk in enumerate(simple_chunks[:3], start=1):
    print(f"--- {number}번 조각 ---")
    print(chunk)

# 2. 문단과 문장을 살려서 자르기
print("\n[2] RecursiveCharacterTextSplitter로 자르기 (최대 150글자)")
splitter = RecursiveCharacterTextSplitter(chunk_size=150, chunk_overlap=0)
chunks = splitter.split_text(text)

print("조각 수:", len(chunks))
for number, chunk in enumerate(chunks, start=1):
    print(f"--- {number}번 조각 ({len(chunk)}글자) ---")
    print(chunk)
```

```bash
python scripts/rag_split.py
```

예상 결과 (같은 문서와 코드를 실행해 확인했습니다.)

```text
[1] 100글자씩 단순하게 자르기
조각 수: 6
--- 1번 조각 ---
초록상점 이용 안내

1. 환불 규정
상품을 받은 날부터 14일 안에 환불을 신청할 수 있습니다. 포장을 뜯지 않은 상품만 환불됩니다. 환불 신청은 고객센터 채팅으로만 받습니다.
--- 2번 조각 ---
환불 금액은 신청 후 3영업일 안에 돌려드립니다.

2. 배송 안내
주문 후 평일 기준 2일 안에 출고됩니다. 배송비는 3,000원이며, 30,000원 이상 구매하면 무료입니다.
--- 3번 조각 ---
제주와 도서 산간 지역은 배송비가 2,000원 더 붙습니다.

3. 교환 안내
상품이 불량이거나 잘못 배송된 경우에는 받은 날부터 30일 안에 교환할 수 있습니다. 이 경우 배송비

[2] RecursiveCharacterTextSplitter로 자르기 (최대 150글자)
조각 수: 5
--- 1번 조각 (127글자) ---
초록상점 이용 안내

1. 환불 규정
상품을 받은 날부터 14일 안에 환불을 신청할 수 있습니다. 포장을 뜯지 않은 상품만 환불됩니다. 환불 신청은 고객센터 채팅으로만 받습니다. 환불 금액은 신청 후 3영업일 안에 돌려드립니다.
--- 2번 조각 (104글자) ---
2. 배송 안내
주문 후 평일 기준 2일 안에 출고됩니다. 배송비는 3,000원이며, 30,000원 이상 구매하면 무료입니다. 제주와 도서 산간 지역은 배송비가 2,000원 더 붙습니다.
--- 3번 조각 (120글자) ---
3. 교환 안내
상품이 불량이거나 잘못 배송된 경우에는 받은 날부터 30일 안에 교환할 수 있습니다. 이 경우 배송비는 초록상점이 부담합니다. 단순 변심으로 인한 교환은 왕복 배송비 6,000원을 고객이 부담합니다.
--- 4번 조각 (106글자) ---
4. 적립금 안내
구매 금액의 1%가 적립금으로 쌓입니다. 적립금은 1,000원부터 사용할 수 있고, 적립 후 1년이 지나면 사라집니다. 환불하면 그 주문으로 받은 적립금도 함께 회수됩니다.
--- 5번 조각 (112글자) ---
5. 고객센터 안내
고객센터는 평일 오전 10시부터 오후 5시까지 운영합니다. 점심시간은 낮 12시부터 오후 1시까지입니다. 주말과 공휴일에는 운영하지 않으며, 채팅 문의는 다음 영업일에 답변드립니다.
```

- 단순 자르기는 문장을 **중간에서 끊습니다.** (환불 금액 문장이 다음 조각으로 넘어가고, "배송비"에서 끊깁니다.)
- 분할기는 섹션(문단) 단위로 **온전하게** 나눕니다. 제목은 첫 문단과 합쳐졌는데, 150글자 안에 들어가서이며 문제는 아닙니다.
- 조각 크기 150글자는 눈으로 확인하려고 작게 잡은 것입니다.

| 증상                                                               | 원인과 해결                                                                     |
| ------------------------------------------------------------------ | ------------------------------------------------------------------------------- |
| `ModuleNotFoundError: No module named 'langchain_text_splitters'`  | `pip install langchain-text-splitters`를 하지 않았거나 `.venv`가 꺼져 있습니다. |
| `cat requirements.txt`에 `supabaselangchain-text-splitters`가 보임 | 줄바꿈 없이 이어 붙였습니다. 두 줄로 나눕니다.                                  |
| 조각 수가 5가 아님                                                 | 문서 내용, 특히 섹션 사이 빈 줄이 다릅니다.                                     |

### 실습 6. 크기와 겹침: `scripts/rag_overlap.py`

`chunk_size`(조각의 최대 글자 수)와 `chunk_overlap`(조각끼리 겹치는 글자 수)을 바꿔 가며 비교합니다.

```python
# 조각 크기와 겹침 비교 (터미널 실습)

from langchain_text_splitters import RecursiveCharacterTextSplitter

with open("docs/shop_guide.txt", "r", encoding="utf-8") as file:
    text = file.read().strip()

# 1. 조각 크기를 바꾸면 조각 수가 어떻게 달라지나
print("[1] 조각 크기별 조각 수")
for size in [60, 100, 150, 300, 600]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=0)
    chunks = splitter.split_text(text)
    longest = max(len(chunk) for chunk in chunks)
    print(f"최대 {size}글자 -> 조각 {len(chunks)}개 (가장 긴 조각 {longest}글자)")

# 2. 겹침 없음 vs 겹침 있음
section = text.split("\n\n")[1]
print("\n[2] 환불 규정 문단만 60글자로 자르기")

for overlap in [0, 20]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=60, chunk_overlap=overlap)
    chunks = splitter.split_text(section)
    print(f"\n겹침 {overlap}글자 -> 조각 {len(chunks)}개")
    for number, chunk in enumerate(chunks, start=1):
        print(f"  {number}번: {chunk!r}")
```

```bash
python scripts/rag_overlap.py
```

예상 결과 (같은 코드를 실행해 확인했습니다.)

```text
[1] 조각 크기별 조각 수
최대 60글자 -> 조각 16개 (가장 긴 조각 59글자)
최대 100글자 -> 조각 14개 (가장 긴 조각 98글자)
최대 150글자 -> 조각 5개 (가장 긴 조각 127글자)
최대 300글자 -> 조각 3개 (가장 긴 조각 233글자)
최대 600글자 -> 조각 1개 (가장 긴 조각 577글자)

[2] 환불 규정 문단만 60글자로 자르기

겹침 0글자 -> 조각 3개
  1번: '1. 환불 규정'
  2번: '상품을 받은 날부터 14일 안에 환불을 신청할 수 있습니다. 포장을 뜯지 않은 상품만 환불됩니다. 환불'
  3번: '신청은 고객센터 채팅으로만 받습니다. 환불 금액은 신청 후 3영업일 안에 돌려드립니다.'

겹침 20글자 -> 조각 4개
  1번: '1. 환불 규정'
  2번: '상품을 받은 날부터 14일 안에 환불을 신청할 수 있습니다. 포장을 뜯지 않은 상품만 환불됩니다. 환불'
  3번: '뜯지 않은 상품만 환불됩니다. 환불 신청은 고객센터 채팅으로만 받습니다. 환불 금액은 신청 후 3영업일'
  4번: '환불 금액은 신청 후 3영업일 안에 돌려드립니다.'
```

- 조각이 작을수록 개수가 늘고, 600글자에서는 문서 전체가 조각 하나라서 **골라 쓰는 의미가 없어집니다.** 너무 작으면 맥락이 부족합니다. 정답은 없고 문서와 질문에 맞게 정합니다.
- 겹침이 0이면 "환불 / 신청은"처럼 **한 구절이 두 조각으로 갈라지고**, 겹침이 20이면 앞 조각의 끝부분이 다음 조각에도 들어가 문맥이 이어집니다. 대신 조각이 늘고 같은 글이 두 번 저장됩니다.
- 조각이 질문에 답할 맥락이 부족하면 크기나 겹침을 늘리고, 관련 없는 내용이 섞이면 크기를 줄입니다.

| 증상                                                                                   | 원인과 해결                                                               |
| -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| `ValueError: Got a larger chunk overlap (80) than chunk size (50), should be smaller.` | `chunk_overlap`이 `chunk_size`보다 큽니다. 겹침은 크기보다 작게 정합니다. |
| `IndexError: list index out of range`                                                  | 문서에 빈 줄 구분이 없어 `split("\n\n")[1]`이 없습니다.                   |
| 조각 수가 예상과 다름                                                                  | 문서 내용이나 빈 줄이 다릅니다.                                           |

### 질문과 답변

**Q. `enumerate(chunks, start=1)`이 정확히 어떤 기능인지 모르겠다.**

A. 목록을 하나씩 꺼낼 때 **번호표를 같이 붙여 주는 기능**입니다. `for chunk in chunks:`는 값만 나오지만, `for number, chunk in enumerate(chunks, start=1):`은 `(번호, 값)` 한 쌍씩 건네주고 `number`와 `chunk`가 각각 받습니다.

```python
chunks = ["사과", "배", "감"]

for number, chunk in enumerate(chunks, start=1):
    print(number, chunk)
```

```text
1 사과
2 배
3 감
```

`start=1`은 번호를 몇부터 셀지 정하는 옵션입니다. 파이썬은 원래 0부터 세므로, `1번, 2번, 3번`으로 보이게 하려고 적었습니다. 빼면 0, 1, 2가 나옵니다. `enumerate`가 없으면 `number = 1`을 만들고 반복마다 `number = number + 1`을 직접 해야 하는데, 이 세 줄을 한 줄로 줄여 주는 편의 기능입니다.

### 실습 7. `chatbot.py`로 정리: `scripts/rag_pipeline_test.py`

지금까지의 "읽기 → Document → 나누기"를 함수 3개로 정리하고, 폴더 안의 문서 여러 개를 한 번에 처리합니다. 먼저 `docs/membership.txt`를 하나 더 만듭니다. (섹션 사이에 빈 줄 한 줄씩)

```text
초록상점 멤버십 안내

1. 가입 방법
회원가입 후 첫 구매를 완료하면 일반 등급이 자동으로 부여됩니다. 별도의 가입비는 없습니다.

2. 등급 혜택
최근 6개월 동안 100,000원 이상 구매하면 우수 등급이 됩니다. 우수 등급은 적립금이 2%로 늘고, 배송비가 항상 무료입니다.

3. 등급 유지
우수 등급은 매달 1일에 다시 계산합니다. 조건을 채우지 못하면 다음 달부터 일반 등급으로 돌아갑니다.
```

`chatbot.py` 위쪽 import에 3줄을 추가합니다. (이미 `import os`가 있으면 그 줄은 다시 넣지 않아도 됩니다.)

```python
import os

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
```

`chatbot.py` 맨 아래에 다음 함수 3개를 붙입니다.

```python
def load_text_file(path):
    # 텍스트 파일 하나를 Document 하나로 읽습니다.
    with open(path, "r", encoding="utf-8") as file:
        text = file.read().strip()
    return Document(page_content=text, metadata={"source": path})


def load_text_folder(folder):
    # 폴더 안의 .txt 파일을 모두 읽습니다. (돌려주는 값: Document 목록)
    docs = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".txt"):
            continue
        doc = load_text_file(os.path.join(folder, name))
        if doc.page_content == "":
            continue
        docs.append(doc)
    return docs


def split_documents(docs, chunk_size=300, chunk_overlap=50):
    # Document 목록을 조각으로 나눕니다. 조각마다 출처와 조각 번호가 꼬리표로 붙습니다.
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks = splitter.split_documents(docs)
    counts = {}
    for chunk in chunks:
        source = chunk.metadata["source"]
        counts[source] = counts.get(source, 0) + 1
        chunk.metadata["chunk"] = counts[source]
    return chunks
```

`split_text`는 글자를 나누고, `split_documents`는 **Document 목록**을 나누면서 꼬리표를 조각마다 복사해 줍니다. 함수는 출처별로 조각 번호(`chunk`)를 세어 꼬리표에 더합니다.

`scripts/rag_pipeline_test.py`:

```python
# 문서 로드와 분할 함수 테스트 (터미널 실습)

from chatbot import load_text_folder, split_documents

docs = load_text_folder("docs")
print(f"[로드] 문서 {len(docs)}개")
for doc in docs:
    print(f" - {doc.metadata['source']}: {len(doc.page_content)}글자")

chunks = split_documents(docs, chunk_size=150, chunk_overlap=30)
print(f"\n[분할] 조각 {len(chunks)}개 (최대 150글자, 겹침 30글자)")
for chunk in chunks:
    print(f" - {chunk.metadata['source']} #{chunk.metadata['chunk']} ({len(chunk.page_content)}글자)")

print("\n[첫 조각의 글과 꼬리표]")
print(chunks[0].page_content)
print(chunks[0].metadata)

print("\n[기본값으로 나누기: 300글자, 겹침 50글자]")
default_chunks = split_documents(docs)
print("조각 수:", len(default_chunks))

print("\n[없는 폴더]")
try:
    load_text_folder("no_such_folder")
except FileNotFoundError:
    print("폴더를 찾을 수 없어요. 폴더 이름을 확인해 주세요.")
```

```bash
python -m scripts.rag_pipeline_test
python -m scripts.tool_limit_test
```

예상 결과 (`rag_pipeline_test`는 같은 함수와 문서로 실행해 확인했습니다. 확인한 환경은 `chatbot.py`의 도구 부분만 있는 사본이라, 전체 파일에서는 직접 확인이 필요합니다. Windows에서는 경로가 `docs\membership.txt`처럼 역슬래시로 보일 수 있습니다.)

```text
[로드] 문서 2개
 - docs/membership.txt: 225글자
 - docs/shop_guide.txt: 577글자

[분할] 조각 8개 (최대 150글자, 겹침 30글자)
 - docs/membership.txt #1 (73글자)
 - docs/membership.txt #2 (82글자)
 - docs/membership.txt #3 (66글자)
 - docs/shop_guide.txt #1 (127글자)
 - docs/shop_guide.txt #2 (104글자)
 - docs/shop_guide.txt #3 (120글자)
 - docs/shop_guide.txt #4 (106글자)
 - docs/shop_guide.txt #5 (112글자)

[첫 조각의 글과 꼬리표]
초록상점 멤버십 안내

1. 가입 방법
회원가입 후 첫 구매를 완료하면 일반 등급이 자동으로 부여됩니다. 별도의 가입비는 없습니다.
{'source': 'docs/membership.txt', 'chunk': 1}

[기본값으로 나누기: 300글자, 겹침 50글자]
조각 수: 4

[없는 폴더]
폴더를 찾을 수 없어요. 폴더 이름을 확인해 주세요.
```

- 문서 2개가 파일 이름 순서로 읽혔고, 조각마다 `source`와 `chunk` 번호가 붙었습니다. 이 꼬리표가 브랜치 38의 **출처 표시** 재료입니다.
- `tool_limit_test`는 브랜치 34 때와 같은 결과여야 합니다.

| 증상                                                 | 원인과 해결                                                               |
| ---------------------------------------------------- | ------------------------------------------------------------------------- |
| `ImportError: cannot import name 'load_text_folder'` | 함수를 붙인 뒤 저장(`Ctrl+S`)하지 않았습니다.                             |
| `NameError: name 'Document' is not defined`          | `chatbot.py` 위쪽 import를 빠뜨렸습니다.                                  |
| `NameError: name 'os' is not defined`                | `import os`를 빠뜨렸습니다.                                               |
| `FileNotFoundError: ... 'docs'`                      | 프로젝트 최상위 폴더에서 실행했는지, `docs` 폴더가 있는지 확인합니다.     |
| 문서가 1개만 나옴                                    | `membership.txt`가 `docs` 안에 없거나 확장자가 `.txt.txt`처럼 겹쳤습니다. |
| `KeyError: 'source'`                                 | `load_text_file`의 `metadata={"source": path}`를 빠뜨렸습니다.            |

### 질문과 답변 (이어서)

**Q. 왜 `python -m scripts.rag_pipeline_test`와 `python -m scripts.tool_limit_test`, 이렇게 2번 테스트하나?**

A. 확인하는 대상이 다릅니다. `rag_pipeline_test`는 **이번에 만든** 문서 로드·분할 함수를, `tool_limit_test`는 **이전에 만든** 도구 사용 기능이 여전히 되는지를 봅니다. 이번에 `chatbot.py`를 고쳤기 때문에, 실수로 기존 코드를 지우거나 이름이 겹치면 **원래 잘 되던 기능이 깨질** 수 있습니다. 집에 방을 증축한 뒤 새 방 전등만이 아니라 원래 거실 전등도 켜 보는 것과 같습니다. `tool_limit_test`는 Claude를 부르지 않아 비용이 들지 않고 결과가 항상 같아서 고른 것이며, 예상과 한 글자라도 다르면 `chatbot.py`를 고치다 문제가 생겼다는 신호입니다. 이런 확인을 **회귀 테스트**라고 부릅니다.

### 자주 발생하는 오류

| 증상                                                              | 원인과 해결                                                                                                                                                                           |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ModuleNotFoundError: No module named 'chatbot'`                  | `chatbot`을 쓰는 파일은 `python -m scripts.이름`으로 실행합니다. `chatbot`을 쓰지 않는 파일(`rag_load`, `rag_document`, `rag_split`, `rag_overlap`)은 `python scripts/이름.py`입니다. |
| `FileNotFoundError: ... 'docs/shop_guide.txt'`                    | `docs` 폴더 위치나 파일 이름이 다릅니다. 프로젝트 최상위 폴더에서 실행합니다.                                                                                                         |
| `UnicodeDecodeError`                                              | `open()`에 `encoding="utf-8"`을 빠뜨렸거나 파일이 UTF-8이 아닙니다.                                                                                                                   |
| `ModuleNotFoundError: No module named 'langchain_text_splitters'` | `pip install langchain-text-splitters`를 하지 않았거나 `.venv`가 꺼져 있습니다.                                                                                                       |
| `ValueError: Got a larger chunk overlap ... should be smaller.`   | `chunk_overlap`이 `chunk_size`보다 큽니다.                                                                                                                                            |
| `cat requirements.txt`에 두 이름이 한 줄에 붙어 있음              | 줄바꿈 없이 이어 붙였습니다. 두 줄로 나눕니다.                                                                                                                                        |
| 문단 수나 조각 수가 예상과 다름                                   | 문서 내용, 특히 섹션 사이 **빈 줄**이 다릅니다.                                                                                                                                       |
| `ImportError: cannot import name 'load_text_folder'`              | `chatbot.py`를 저장하지 않았습니다.                                                                                                                                                   |

### 확인 문제

**문제 1.** RAG를 "오픈북 시험"에 비유하면, 문서를 붙이지 않고 질문하는 것은 무엇에 해당합니까?

<details>
<summary>정답 보기</summary>

**맨손 시험**입니다. Claude는 내 문서나 가게 규정을 모르므로 정확히 답할 수 없고 지어내기 쉽습니다. 문서의 관련 부분을 함께 보여 주면 오픈북 시험처럼 그것을 보고 답합니다.

</details>

**문제 2.** 문서가 아주 길 때 통째로 붙이지 않고 조각으로 나누는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

질문마다 문서 전체를 보내면 비용이 크고 Claude가 한 번에 읽을 수 있는 양에도 한계가 있습니다. 조각으로 나눠 두면 질문과 **관련 있는 조각만** 골라 보낼 수 있습니다.

</details>

**문제 3.** `Document`에는 어떤 두 가지가 들어 있고, 각각 무엇에 쓰입니까?

<details>
<summary>정답 보기</summary>

`page_content`(실제 글)와 `metadata`(출처 같은 꼬리표)입니다. 글은 Claude에게 보여 줄 내용이고, 꼬리표는 어느 문서의 몇 번째 조각인지 나중에 출처를 표시하는 데 씁니다.

</details>

**문제 4.** 100글자씩 단순하게 자르는 것보다 `RecursiveCharacterTextSplitter`가 나은 점은 무엇입니까?

<details>
<summary>정답 보기</summary>

단순 자르기는 문장을 중간에서 끊습니다. 이 분할기는 문단 → 줄바꿈 → 띄어쓰기 → 글자 순서로 시도하여 **가능하면 문단과 문장을 살려** 자르므로, 한 조각이 온전한 의미를 담기 쉽습니다.

</details>

**문제 5.** `chunk_overlap`은 무엇이며, 크게 하면 어떤 장점과 단점이 있습니까?

<details>
<summary>정답 보기</summary>

이웃한 조각끼리 겹치게 두는 글자 수입니다. 장점은 문장이 두 조각으로 갈라져도 문맥이 이어진다는 것이고, 단점은 조각 수가 늘고 같은 글이 여러 번 저장된다는 것입니다. `chunk_size`보다 작아야 하며, 크면 `ValueError`가 납니다.

</details>

**문제 6.** `python -m scripts.tool_limit_test`를 이번 브랜치에서도 실행한 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

`chatbot.py`를 고친 뒤에도 **이전에 만든 기능이 그대로 되는지** 확인하기 위해서입니다. 새 코드를 붙이다 기존 코드가 깨졌는지 알 수 있고, 이런 확인을 회귀 테스트라고 합니다.

</details>

### 핵심 정리

- RAG는 **찾아서 보여 주고 답하게 하는 방식**이며, 오픈북 시험과 같습니다. 이번 브랜치는 그 준비 단계인 **문서 로드와 분할**입니다.
- `Document`는 **글과 출처 꼬리표**를 함께 담아서, 나중에 출처를 표시할 수 있게 합니다.
- 문서는 **조각**으로 나눕니다. 크기가 너무 작으면 맥락이 부족하고 너무 크면 골라 쓰는 의미가 줄어듭니다. 겹침은 문맥이 끊기지 않게 돕습니다.
- 로드와 분할을 `chatbot.py`의 `load_text_file`, `load_text_folder`, `split_documents`로 정리했습니다.
- 코드를 고친 뒤에는 새 기능뿐 아니라 **옛 기능도 다시 확인**합니다.
- 다음 브랜치(36)는 조각을 **숫자(임베딩)** 로 바꾸고 pgvector(Supabase의 숫자 검색 기능)에 저장하는 내용입니다.
