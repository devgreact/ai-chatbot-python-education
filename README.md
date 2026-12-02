## 23. PromptTemplate / OutputParser / LCEL

> 브랜치: `23` / 학습 시간: 2.5시간

### 목표

- 빈칸이 있는 지시문 틀(`PromptTemplate`, `ChatPromptTemplate`)을 만들고 값을 채워 씁니다.
- 응답에서 글만 꺼내 주는 부품(`StrOutputParser`)이 하는 일을 이해합니다.
- 틀, 모델, 파서를 `|` 기호로 이어 붙여 하나의 **체인**(LCEL)으로 만들고 실행합니다.
- 체인에 대화 기록(`MessagesPlaceholder`)과 규칙(`system`)을 넣어 이어서 대화합니다.
- 파서를 붙이면 Token 정보가 사라지는 것을 확인하고, 비용 계산이 필요한 챗봇은 파서를 빼는 구성을 익힙니다.

### 핵심 개념

| 개념                          | 설명                                                                                                                                                                                   |
| ----------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `PromptTemplate`              | 빈칸 `{이름}`이 있는 글의 틀입니다. `.format(이름=값)`으로 채웁니다.                                                                                                                   |
| 빈칸 이름                     | `from_template("글")`이 글 속의 `{...}`를 찾아 `template.input_variables`에 담습니다.                                                                                                  |
| 빈칸 누락                     | 값을 하나라도 빼먹으면 `KeyError`가 납니다.                                                                                                                                            |
| `{{`, `}}`                    | 틀 안에서 `{`, `}`를 글자 그대로 쓰고 싶을 때 두 번 씁니다.                                                                                                                            |
| `ChatPromptTemplate`          | `SystemMessage`, `HumanMessage` 등이 들어갈 자리를 틀로 만듭니다. `from_messages([("system", "글"), ("human", "글")])`                                                                 |
| `ChatPromptValue`             | `ChatPromptTemplate`을 `.invoke(딕셔너리)`로 채운 결과(메시지 묶음)입니다.                                                                                                             |
| `MessagesPlaceholder("이름")` | 몇 개가 될지 모르는 메시지 묶음(대화 기록)이 들어올 빈칸입니다.                                                                                                                        |
| `StrOutputParser`             | `AIMessage`에서 글(text) 블록만 모아 글(`str`)로 돌려줍니다.                                                                                                                           |
| `.invoke(입력)`               | 틀, 모델, 파서, 체인 모두 같은 방식으로 실행합니다. 틀과 체인에는 **딕셔너리**로 빈칸 값을 넘깁니다.                                                                                   |
| `\|` (LCEL)                   | 앞 부품의 출력을 뒤 부품의 입력으로 넘기며 이어 붙입니다. `chain = prompt \| llm \| parser`. 이렇게 `\|`로 부품을 이어 쓰는 방식을 LCEL(LangChain Expression Language)이라고 부릅니다. |
| `RunnableSequence`            | `\|`로 이어 붙인 결과(체인)의 종류 이름입니다. 차례로 실행되는 부품들의 묶음입니다.                                                                                                    |
| 체인 재사용                   | 체인을 한 번 만들어 두고 입력 딕셔너리만 바꿔 여러 번 실행합니다.                                                                                                                      |
| 파서와 Token                  | 파서를 붙이면 `usage_metadata`가 버려집니다. 비용이 필요하면 `prompt \| llm`으로 두고 `.text`와 `.usage_metadata`를 직접 꺼냅니다.                                                     |
| `isinstance(값, str)`         | 값이 `str`(글) 종류인지 `True`/`False`로 알려 줍니다.                                                                                                                                  |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 23
git branch
```

예상 결과:

```text
On branch 22
nothing to commit, working tree clean
Switched to a new branch '23'
  01
  ...
  22
* 23
  main
```

### 실습 2. PromptTemplate: 빈칸이 있는 지시문 틀

프로젝트 최상위 폴더에 `prompt_template.py`를 만듭니다. Claude를 호출하지 않으므로 비용이 들지 않습니다.

```python
# PromptTemplate 연습 (Claude 호출 없이 틀만 확인)

from langchain_core.prompts import PromptTemplate

template = PromptTemplate.from_template(
    "{topic}에 대해 초등학생도 이해할 수 있게 {count}문장으로 설명해 줘."
)

print("틀의 종류:", type(template).__name__)
print("빈칸 이름:", template.input_variables)

text1 = template.format(topic="파이썬 리스트", count=2)
text2 = template.format(topic="딕셔너리", count=3)

print("\n[채운 결과 1]")
print(text1)
print("\n[채운 결과 2]")
print(text2)
```

```bash
python prompt_template.py
```

실행 결과(같은 코드를 실행해 확인한 출력):

```text
틀의 종류: PromptTemplate
빈칸 이름: ['count', 'topic']

[채운 결과 1]
파이썬 리스트에 대해 초등학생도 이해할 수 있게 2문장으로 설명해 줘.

[채운 결과 2]
딕셔너리에 대해 초등학생도 이해할 수 있게 3문장으로 설명해 줘.
```

- 틀 하나로 값만 바꿔 서로 다른 지시문을 만들었습니다.
- `빈칸 이름`의 순서는 글에 나온 순서와 다를 수 있습니다.
- `.format(...)`에서 빈칸 값을 빼먹으면 `KeyError: 'count'`처럼 빠진 이름이 나옵니다.
- 틀 안에서 `{`, `}`를 글자 그대로 쓰려면 `{{`, `}}`로 씁니다. 예: `'JSON 예: {{"name": "{name}"}}'` → `JSON 예: {"name": "지민"}`

### 실습 3. 틀 → 모델 → 파서, 세 단계를 하나씩

프로젝트 최상위 폴더에 `lc_stages.py`를 만듭니다. 체인(`|`)을 쓰기 전에 세 부품을 직접 하나씩 부르며 각 단계의 입력과 출력을 봅니다.

| 부품                    | 하는 일                            | 받는 것 → 돌려주는 것                 |
| ----------------------- | ---------------------------------- | ------------------------------------- |
| `ChatPromptTemplate`    | 빈칸을 채워 메시지 묶음을 만듭니다 | 딕셔너리(빈칸 값) → `ChatPromptValue` |
| `llm` (`ChatAnthropic`) | Claude를 호출합니다                | 메시지 묶음 → `AIMessage`             |
| `StrOutputParser`       | 응답에서 글만 꺼냅니다             | `AIMessage` → 글(`str`)               |

```python
# 틀 → 모델 → 파서, 세 단계를 하나씩 실행해 보기 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 {role}입니다. 모든 답은 {count}문장으로 합니다."),
    ("human", "{question}"),
])
parser = StrOutputParser()

inputs = {"role": "파이썬 선생님", "count": 2, "question": "리스트가 뭐야?"}

prompt_value = prompt.invoke(inputs)
print("1단계 (틀) 결과 종류:", type(prompt_value).__name__)
for message in prompt_value.to_messages():
    print("  ", type(message).__name__, ":", message.content)

response = llm.invoke(prompt_value)
print("\n2단계 (모델) 결과 종류:", type(response).__name__)

answer = parser.invoke(response)
print("\n3단계 (파서) 결과가 글(str)인가?", isinstance(answer, str))
print("답변:", answer)
```

```bash
python lc_stages.py
```

예상 결과(답은 실행마다 다릅니다):

```text
1단계 (틀) 결과 종류: ChatPromptValue
   SystemMessage : 당신은 파이썬 선생님입니다. 모든 답은 2문장으로 합니다.
   HumanMessage : 리스트가 뭐야?

2단계 (모델) 결과 종류: AIMessage

3단계 (파서) 결과가 글(str)인가? True
답변: (두 문장의 설명)
```

한 단계의 출력이 다음 단계의 입력이 되는 구조입니다. `StrOutputParser`는 브랜치 22의 `response.text`가 하던 일을 하는 부품입니다.

### 실습 4. LCEL: `|`로 이어 붙인 체인

실습 3에서 직접 하던 세 줄을 `|`로 이어 한 번의 호출로 줄입니다. 원래 파이썬에서 `|`는 다른 용도(비트 연산)로 쓰이는 기호인데, LangChain이 이 기호를 부품 연결에 쓰도록 만들어 두었습니다. 프로젝트 최상위 폴더에 `lc_chain.py`를 만듭니다.

```python
# LCEL: 틀 | 모델 | 파서 를 이어 붙인 체인 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 {role}입니다. 모든 답은 {count}문장으로 합니다."),
    ("human", "{question}"),
])
parser = StrOutputParser()

chain = prompt | llm | parser

print("체인 종류:", type(chain).__name__)

inputs_list = [
    {"role": "파이썬 선생님", "count": 2, "question": "리스트가 뭐야?"},
    {"role": "영어 선생님", "count": 1, "question": "library는 무슨 뜻이야?"},
]

for inputs in inputs_list:
    answer = chain.invoke(inputs)

    print("\n----------------------------------------")
    print("입력:", inputs)
    print("답변:", answer)
```

```bash
python lc_chain.py
```

예상 결과(답은 실행마다 다릅니다):

```text
체인 종류: RunnableSequence

----------------------------------------
입력: {'role': '파이썬 선생님', 'count': 2, 'question': '리스트가 뭐야?'}
답변: (두 문장의 설명)

----------------------------------------
입력: {'role': '영어 선생님', 'count': 1, 'question': 'library는 무슨 뜻이야?'}
답변: (한 문장의 답)
```

- `chain`은 하나의 새 부품이 되어 부품과 똑같이 `.invoke(입력)`으로 실행합니다. 입력은 맨 앞 부품(틀)이 받는 빈칸 값 딕셔너리입니다.
- 같은 체인에 입력만 바꿔 여러 번 재사용할 수 있습니다.

### 실습 5. 체인에 대화 기록 넣기

대화 기록은 몇 개가 될지 모르므로 틀에 `MessagesPlaceholder`(메시지 묶음이 들어올 자리)를 둡니다. 규칙(`system`)도 `("system", "{system_prompt}")`처럼 빈칸으로 두면 성격이 바뀌어도 같은 체인을 쓸 수 있습니다. `history`에는 지금까지 쓰던 `{"role": ..., "content": ...}` 딕셔너리 리스트를 그대로 넘깁니다. (딕셔너리 리스트가 메시지로 바뀌어 들어가고, 값 안에 `{`, `}`가 있어도 틀의 빈칸으로 오해하지 않고 글 그대로 들어가는 것을 확인했습니다.) 프로젝트 최상위 폴더에 `lc_history.py`를 만듭니다.

```python
# 체인에 대화 기록 넣기 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from chatbot import add_message

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "{system_prompt}"),
    MessagesPlaceholder("history"),
])

chain = prompt | llm | StrOutputParser()

system_prompt = "당신은 간결한 도우미입니다. 모든 답은 두 문장 이내로 합니다."
messages = []

print("체인 챗봇입니다. 끝내려면 '종료'를 입력하세요.")

while True:
    question = input("\n나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    add_message(messages, "user", question)

    try:
        answer = chain.invoke({"system_prompt": system_prompt, "history": messages})
    except anthropic.APIError as e:
        messages.pop()
        print("오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    add_message(messages, "assistant", answer)
    print("Claude:", answer)

print(f"\n대화를 마칩니다. 쌓인 메시지 개수: {len(messages)}")
```

```bash
python lc_history.py
```

`안녕, 내 이름은 지민이야.` → `내 이름이 뭐라고 했지?` → `종료` 순서로 입력합니다.

예상 결과(답은 실행마다 다릅니다):

```text
체인 챗봇입니다. 끝내려면 '종료'를 입력하세요.

나: 안녕, 내 이름은 지민이야.
Claude: (두 문장 이내의 인사)

나: 내 이름이 뭐라고 했지?
Claude: (지민이라는 답)

나: 종료

대화를 마칩니다. 쌓인 메시지 개수: 4
```

이 체인은 끝이 `StrOutputParser`라서 글만 돌려주고 입력·출력 Token 정보는 사라집니다. (실습 6)

### 실습 6. 파서를 붙이면 Token 정보가 사라진다

프로젝트 최상위 폴더에 `lc_usage.py`를 만듭니다.

```python
# 파서를 붙이면 Token 정보가 사라지는 것 확인 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from chatbot import calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 간결한 도우미입니다. 모든 답은 한 문장으로 합니다."),
    ("human", "{question}"),
])

chain_with_parser = prompt | llm | StrOutputParser()
chain_without_parser = prompt | llm

inputs = {"question": "파이썬 리스트가 뭔지 설명해 줘."}

result1 = chain_with_parser.invoke(inputs)
print("[파서가 있는 체인]")
print("돌려준 값이 글(str)인가?", isinstance(result1, str))
print("답변:", result1)

result2 = chain_without_parser.invoke(inputs)
print("\n[파서가 없는 체인]")
print("돌려준 값의 종류:", type(result2).__name__)
print("답변:", result2.text)

usage = result2.usage_metadata
in_tokens = usage["input_tokens"]
out_tokens = usage["output_tokens"]
print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token, 비용 ${calculate_cost(in_tokens, out_tokens):.8f}")
```

```bash
python lc_usage.py
```

예상 결과(답과 숫자는 실행마다 다릅니다):

```text
[파서가 있는 체인]
돌려준 값이 글(str)인가? True
답변: (한 문장의 설명)

[파서가 없는 체인]
돌려준 값의 종류: AIMessage
답변: (한 문장의 설명)
입력 NN Token, 출력 NN Token, 비용 $0.0000NNNN
```

| 체인                                 | 마지막에 돌려주는 값 | 답      | Token 정보               |
| ------------------------------------ | -------------------- | ------- | ------------------------ |
| `prompt \| llm \| StrOutputParser()` | 글(`str`)            | 바로 글 | 없음                     |
| `prompt \| llm`                      | `AIMessage`          | `.text` | `.usage_metadata`에 있음 |

챗봇은 비용을 보여 주어야 하므로 파서를 빼고 `.text`와 `.usage_metadata`를 직접 꺼내 씁니다. 파서는 글만 필요할 때 쓰는 부품이고, 부품을 붙이고 떼는 것이 체인의 장점입니다.

### 실습 7. 두뇌 파일에 `ask_chain` 추가

`chatbot.py` **맨 위 import 줄들이 있는 곳**에 아래 한 줄을 추가합니다. 기존 줄은 지우지 않습니다.

```python
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
```

`chatbot.py`의 **맨 끝**에 아래 코드를 추가합니다. 기존 코드는 건드리지 않습니다. 틀(`chat_prompt`)은 함수 밖에 한 번만 만들어 두고, `ask_chain`은 브랜치 22의 `ask_langchain`과 같은 모양으로 **(답, 입력 Token, 출력 Token)** 세 값을 돌려줍니다. `system_prompt`가 비어 있으면 빈 `system`을 보내지 않으려고 짧은 기본 문구를 넣습니다.

```python
chat_prompt = ChatPromptTemplate.from_messages([
    ("system", "{system_prompt}"),
    MessagesPlaceholder("history"),
])


def ask_chain(llm, messages, system_prompt=""):
    if system_prompt == "":
        system_prompt = "당신은 도움이 되는 도우미입니다."

    chain = chat_prompt | llm
    response = chain.invoke({"system_prompt": system_prompt, "history": messages})

    usage = response.usage_metadata
    return response.text, usage["input_tokens"], usage["output_tokens"]
```

프로젝트 최상위 폴더에 `lc_chat.py`를 만듭니다.

```python
# 체인으로 Claude와 이어서 대화하기 + 비용 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import add_message, ask_chain, calculate_cost, personas, build_system_prompt

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

system_prompt = build_system_prompt(personas["간결한 도우미"])

messages = []
total_cost = 0

print("체인 챗봇입니다. 끝내려면 '종료'를 입력하세요.")

while True:
    question = input("\n나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    add_message(messages, "user", question)

    try:
        answer, in_tokens, out_tokens = ask_chain(llm, messages, system_prompt)
    except anthropic.APIError as e:
        messages.pop()
        print("오류가 발생했어요. 방금 질문은 취소됩니다.")
        print("자세한 내용:", e)
        continue

    add_message(messages, "assistant", answer)

    cost = calculate_cost(in_tokens, out_tokens)
    total_cost = total_cost + cost

    print("Claude:", answer)
    print(f"이번 호출: 입력 {in_tokens} Token, 출력 {out_tokens} Token, 비용 ${cost:.8f}")
    print(f"누적 비용: ${total_cost:.8f}")

print(f"\n대화를 마칩니다. 쌓인 메시지 개수: {len(messages)}")
```

```bash
python lc_chat.py
```

`안녕, 내 이름은 지민이야.` → `내 이름이 뭐라고 했지?` → `종료` 순서로 입력합니다.

예상 결과(답과 숫자는 실행마다 다릅니다):

```text
체인 챗봇입니다. 끝내려면 '종료'를 입력하세요.

나: 안녕, 내 이름은 지민이야.
Claude: (두 문장 이내의 인사)
이번 호출: 입력 NNN Token, 출력 NN Token, 비용 $0.0000NNNN
누적 비용: $0.0000NNNN

나: 내 이름이 뭐라고 했지?
Claude: (지민이라는 답)
이번 호출: 입력 NNN Token, 출력 NN Token, 비용 $0.0000NNNN
누적 비용: $0.0000NNNN

나: 종료

대화를 마칩니다. 쌓인 메시지 개수: 4
```

- 두 번째 질문에서 이름을 맞히고 입력 Token이 더 커집니다.
- `build_system_prompt`로 만든 규칙(현재 시각 포함)이 들어가 있어 입력 Token이 이전 실습보다 조금 큽니다.
- `ask_chain`은 웹 화면에 아직 연결하지 않았습니다. 지금 웹 챗봇은 스트리밍으로 동작하고 이 함수는 답을 한 번에 받는 방식이라, 웹 연결은 **브랜치 24(LangChain stream)** 에서 스트리밍과 함께 합니다.

### 자주 발생하는 오류

| 증상                                                    | 원인과 해결                                                                                               |
| ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `KeyError: 'count'` (또는 다른 빈칸 이름)               | 틀의 빈칸 값을 빼먹었습니다. 틀의 `{...}`에 쓴 이름이 모두 입력 딕셔너리에 있어야 합니다.                 |
| `KeyError`인데 이름이 엉뚱함(예: `'"name"'`)            | 틀 글 안의 `{`, `}`가 빈칸으로 해석되었습니다. 글자 그대로 쓰려면 `{{`, `}}`로 씁니다.                    |
| `ImportError: cannot import name 'MessagesPlaceholder'` | import 줄의 철자가 다르거나 `langchain_core.prompts`가 아닌 곳에서 가져왔습니다.                          |
| `NameError: name 'ChatPromptTemplate' is not defined`   | `chatbot.py` 위쪽에 import 줄을 추가하지 않았습니다.                                                      |
| `TypeError: unsupported operand type(s) for \|`         | `\|`로 이은 부품 중 하나가 부품이 아닌 값(글 등)입니다. 이어 붙이는 대상이 틀, 모델, 파서인지 확인합니다. |
| `invoke`에 글만 넘겼더니 오류                           | 틀과 체인에는 **딕셔너리**로 빈칸 값을 넘겨야 합니다. 예: `chain.invoke({"question": "..."})`             |
| 체인 결과에서 `usage_metadata`가 없음                   | 체인 끝에 `StrOutputParser`가 있습니다. 비용이 필요하면 파서를 뺍니다.                                    |
| 답이 중간에서 끊기거나 비어 있음                        | `max_tokens`가 작습니다. 생각에 쓰인 Token도 `max_tokens`에 포함됩니다.                                   |
| `ModuleNotFoundError: No module named 'langchain_core'` | 가상환경이 꺼져 있습니다. 프롬프트에 `(.venv)`가 있는지 확인합니다.                                       |
| 인증·모델·한도 오류                                     | 브랜치 15 오류표를 확인합니다.                                                                            |

### 확인 문제

**문제 1.** `PromptTemplate`을 쓰면 글을 `+`로 이어 붙일 때보다 무엇이 좋아집니까?

<details>
<summary>정답 보기</summary>

빈칸 `{이름}`이 있는 틀을 한 번 만들어 두고 값만 바꿔 여러 번 쓸 수 있습니다. 어떤 빈칸이 있는지 `input_variables`로 확인할 수 있고, 값을 빼먹으면 `KeyError`로 바로 알 수 있습니다.

</details>

**문제 2.** `chain = prompt | llm | parser`에서 `|`는 무엇을 뜻하며, `chain.invoke(...)`에는 무엇을 넘깁니까?

<details>
<summary>정답 보기</summary>

`|`는 앞 부품의 출력을 뒤 부품의 입력으로 넘기며 이어 붙인다는 뜻입니다. `chain.invoke(...)`에는 맨 앞 부품(틀)이 받는 입력, 즉 빈칸 값 딕셔너리를 넘깁니다.

</details>

**문제 3.** `MessagesPlaceholder("history")`는 어떤 역할을 합니까?

<details>
<summary>정답 보기</summary>

몇 개가 될지 모르는 대화 기록(메시지 묶음)이 들어올 빈칸입니다. 체인을 실행할 때 `{"history": messages}`로 넘기면 그 메시지들이 그 자리에 펼쳐져 들어갑니다.

</details>

**문제 4.** `StrOutputParser`를 체인 끝에 붙이면 `usage_metadata`(Token 정보)는 어떻게 됩니까?

<details>
<summary>정답 보기</summary>

파서가 응답에서 글만 꺼내 돌려주므로 Token 정보는 버려집니다. 비용이 필요하면 파서를 빼고 `prompt | llm`으로 두고, 결과의 `.text`와 `.usage_metadata`를 직접 꺼냅니다.

</details>

**문제 5.** 틀 글 안에 JSON 예시 `{"name": "지민"}`을 글자 그대로 넣으려면 어떻게 써야 합니까?

<details>
<summary>정답 보기</summary>

중괄호를 두 번씩 써서 `{{"name": "지민"}}`으로 씁니다. 그러면 `{`, `}`가 빈칸이 아니라 글자로 취급되어 결과에 `{"name": "지민"}`이 나옵니다.

</details>

**문제 6.** `isinstance(answer, str)`은 무엇을 알려 줍니까?

<details>
<summary>정답 보기</summary>

`answer`가 `str`(글) 종류의 값인지를 `True` 또는 `False`로 알려 줍니다. 파서가 돌려준 값이 정말 글인지 확인할 때 썼습니다.

</details>

### 핵심 정리

- `PromptTemplate`, `ChatPromptTemplate`은 빈칸이 있는 지시문 틀이고, 값은 `.format(...)` 또는 `.invoke({...})`로 채웁니다.
- `StrOutputParser`는 응답에서 글만 꺼내는 부품입니다. 틀, 모델, 파서는 모두 `.invoke(입력)`으로 실행합니다.
- `chain = prompt | llm | parser`처럼 `|`로 이어 붙이면 하나의 체인이 되고, 체인은 입력 딕셔너리만 바꿔 재사용합니다. 이 방식을 LCEL이라고 부릅니다.
- 대화 기록은 `MessagesPlaceholder`로, 규칙은 `("system", "{system_prompt}")` 빈칸으로 틀에 넣습니다. 기존 `{"role": ..., "content": ...}` 리스트를 그대로 넘길 수 있습니다.
- 파서를 붙이면 Token 정보가 사라집니다. 비용을 보여 주는 챗봇은 `prompt | llm`으로 두고 `.text`와 `.usage_metadata`를 직접 꺼냅니다.
- `ask_chain`은 `ask_claude`, `ask_langchain`과 같은 모양(답, 입력 Token, 출력 Token)이라 서로 바꿔 끼우기 쉽습니다. 웹 연결은 스트리밍과 함께 브랜치 24에서 합니다.
- 다음 브랜치(24)에서는 LangChain으로 스트리밍(stream)을 하고, 배포 리허설(Streamlit Community Cloud)을 합니다.
