## 22. LangChain 시작

> 브랜치: `22` / 학습 시간: 2.5시간

### 목표

- LangChain의 Claude 연결 패키지(`langchain-anthropic`)를 설치하고 `ChatAnthropic`으로 Claude를 호출합니다.
- LangChain의 응답(`AIMessage`)에서 답(`.text`)과 Token 정보(`usage_metadata`)를 꺼냅니다.
- 메시지 종류(`SystemMessage`, `HumanMessage`, `AIMessage`)로 대화 기록을 만들어 보냅니다.
- LangChain 호출의 오류도 기존 `except anthropic....`으로 처리되는 것을 확인합니다.
- `anthropic` 직접 호출과 LangChain 호출이 **같은 호출의 다른 포장**임을 숫자로 비교합니다.

### 핵심 개념

| 개념                                                    | 설명                                                                                                                                                                   |
| ------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| LangChain                                               | 여러 AI 회사의 모델과 도구를 **같은 방식으로** 다루게 해 주는 도구 모음입니다.                                                                                         |
| `langchain-anthropic`                                   | LangChain에서 Claude를 쓰기 위한 연결 패키지입니다. 설치하면 `anthropic`과 `langchain-core`(LangChain의 기본 부품)도 함께 설치됩니다.                                  |
| `ChatAnthropic(model=..., api_key=..., max_tokens=...)` | 모델 이름과 설정을 한 번 정해 두는 객체입니다. 변수 이름은 흔히 `llm`을 씁니다.                                                                                        |
| `llm.invoke(입력)`                                      | Claude를 한 번 호출합니다. 질문 글 하나, 또는 메시지 리스트를 넘깁니다.                                                                                                |
| `AIMessage`                                             | `invoke`가 돌려주는 응답 객체입니다.                                                                                                                                   |
| `response.text`                                         | 응답에서 **글(text) 블록만** 모아 한 글로 돌려줍니다. `content`는 생각 블록이 섞인 리스트일 수 있어 `content[0]`처럼 쓰지 않습니다.                                    |
| `response.usage_metadata`                               | 입력·출력 Token 수가 담긴 딕셔너리입니다. (`input_tokens`, `output_tokens`, `total_tokens` 등)                                                                         |
| `SystemMessage` / `HumanMessage` / `AIMessage`          | 각각 규칙, 사람의 말, AI의 말입니다. `anthropic`의 `system=`, `"user"`, `"assistant"`에 해당합니다.                                                                    |
| `system`의 위치                                         | `anthropic`은 `system=`을 별도 인자로 받지만, LangChain은 메시지 리스트의 **맨 앞**에 `system` 메시지를 넣습니다.                                                      |
| 딕셔너리 메시지                                         | `{"role": "user", "content": "..."}` 리스트도 `invoke`에 그대로 넘길 수 있어 기존 `messages`를 바꾸지 않고 쓸 수 있습니다.                                             |
| LangChain의 오류                                        | `AnthropicAuthenticationError` 같은 이름이지만 `anthropic`의 오류(`AuthenticationError` 등)의 자식 종류라서 `except anthropic.AuthenticationError:`로 그대로 잡힙니다. |
| `max_retries`                                           | 실패했을 때 자동으로 다시 시도하는 횟수입니다. 오류 실험에서는 `0`으로 둡니다.                                                                                         |
| `type(값).__name__`                                     | 값의 종류(클래스) 이름을 글로 알려 줍니다. 예: `int`, `str`, `AIMessage`                                                                                               |
| 끝 쉼표                                                 | 여러 줄로 쓴 인자 목록의 마지막 값 뒤에도 쉼표를 붙이는 습관입니다. 없어도 동작합니다.                                                                                 |
| `리스트 + 리스트`                                       | 두 리스트를 이어 하나의 리스트로 만듭니다.                                                                                                                             |
| `code 파일이름`                                         | VSCode 터미널에서 그 파일을 VSCode 편집 화면에 엽니다.                                                                                                                 |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 22
git branch
```

예상 결과:

```text
On branch 21
nothing to commit, working tree clean
Switched to a new branch '22'
  01
  ...
  21
* 22
  main
```

### 실습 2. LangChain 설치

가상환경이 켜진 상태(프롬프트에 `(.venv)`)에서 설치합니다. 공식 문서에 따르면 LangChain의 Anthropic 연동은 `langchain-anthropic` 패키지에 들어 있고 `pip install -U langchain-anthropic`으로 설치합니다.

```bash
pip install langchain-anthropic
pip list | grep -iE "langchain|anthropic"
```

실행 결과(직접 설치한 환경, 버전은 시기에 따라 다릅니다):

```text
anthropic                 2.15.0
langchain-anthropic       1.7.13
langchain-core            1.8.5
langchain-protocol        0.0.22
```

`requirements.txt` 전체를 아래 내용으로 바꿉니다. 브랜치 24의 배포(Streamlit Community Cloud)에서 이 파일을 보고 필요한 패키지를 설치합니다.

```text
streamlit
anthropic
langchain-anthropic
```

출처: [LangChain Anthropic 연동 문서](https://python.langchain.com/docs/integrations/chat/anthropic)

### 실습 3. LangChain으로 Claude 첫 호출

프로젝트 최상위 폴더에 `langchain_hello.py`를 만듭니다.

```python
# LangChain으로 Claude 첫 호출 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

response = llm.invoke("안녕! 한 문장으로 인사해 줘.")

print("답변:", response.text)
print("응답 종류:", type(response).__name__)
print("Token 정보:", response.usage_metadata)
```

```bash
python langchain_hello.py
```

예상 결과(답과 숫자는 실행마다 다릅니다):

```text
답변: 안녕하세요! 만나서 반가워요.
응답 종류: AIMessage
Token 정보: {'input_tokens': NN, 'output_tokens': NN, 'total_tokens': NN, ...}
```

| LangChain                                               | `anthropic`                                                                            |
| ------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| `ChatAnthropic(model=..., api_key=..., max_tokens=...)` | `anthropic.Anthropic(api_key=...)` + `create(model=..., max_tokens=...)`에 들어가던 값 |
| `llm.invoke("질문")`                                    | `client.messages.create(...)`                                                          |
| 돌려주는 것: `AIMessage`                                | 돌려주는 것: `Message`                                                                 |

### 질문과 답변

**Q. `type(response).__name__`은 무엇입니까?**

`type(값)`은 값의 종류(클래스)를 알려 주고, `.__name__`은 그 종류의 **이름만** 글로 꺼냅니다.

```python
print(type(3))
print(type(3).__name__)
print(type("글").__name__)
print(type([1, 2]).__name__)
print(type({"a": 1}).__name__)
```

```text
<class 'int'>
int
str
list
dict
```

`response`는 숫자나 글이 아니라 LangChain이 만든 특별한 종류의 값입니다. `type(response)`만 출력하면 `<class 'langchain_core.messages.ai.AIMessage'>`처럼 길게 나오므로, `.__name__`으로 마지막 이름 `AIMessage`만 찍은 것입니다. 앞뒤 밑줄 두 개(`__`)는 파이썬이 자체적으로 정해 둔 특별한 이름이라는 표시이며, 값이 어떤 종류인지 궁금할 때 `type(값).__name__`을 찍어 보면 됩니다.

### 실습 4. 메시지 종류와 대화 기록

프로젝트 최상위 폴더에 `langchain_messages.py`를 만듭니다. 대화 기록은 메시지 종류로 만들고, 규칙(`SystemMessage`)은 리스트 맨 앞에 넣습니다.

```python
# LangChain 메시지 종류와 대화 기록 (터미널 실습)

import tomllib
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

messages = [
    SystemMessage(content="당신은 간결한 도우미입니다. 모든 답은 한 문장으로 합니다."),
    HumanMessage(content="내 이름은 지민이야."),
    AIMessage(content="안녕하세요, 지민 님!"),
    HumanMessage(content="내 이름이 뭐라고 했지?"),
]

print("보낸 메시지 종류:", [type(message).__name__ for message in messages])

response = llm.invoke(messages)

print("답변:", response.text)
print("입력 Token:", response.usage_metadata["input_tokens"])
print("출력 Token:", response.usage_metadata["output_tokens"])
```

```bash
python langchain_messages.py
```

예상 결과(답과 숫자는 실행마다 다릅니다):

```text
보낸 메시지 종류: ['SystemMessage', 'HumanMessage', 'AIMessage', 'HumanMessage']
답변: 지민이라고 하셨어요.
입력 Token: NN
출력 Token: NN
```

| `anthropic`의 `role` | LangChain 메시지 | 역할        |
| -------------------- | ---------------- | ----------- |
| `system=`(별도 인자) | `SystemMessage`  | 역할과 규칙 |
| `"user"`             | `HumanMessage`   | 사람의 말   |
| `"assistant"`        | `AIMessage`      | AI의 말     |

지난 대화를 함께 보냈으므로 Claude가 이름을 맞힙니다. 기억하는 것은 Claude가 아니라 우리가 보낸 기록입니다. (브랜치 16)

### 질문과 답변 (이어서)

**Q. 터미널에서 `touch langchain_messages.py`로 만든 파일을 VSCode 편집 화면에 띄우는 명령어가 있습니까?**

VSCode 터미널(Git Bash)에서 `code 파일이름`을 씁니다.

```bash
code langchain_messages.py
```

- 파일이 없으면 빈 파일로 새로 열립니다. (저장 전까지는 디스크에 생기지 않을 수 있습니다.)
- 폴더 전체를 열 때는 `code .`입니다. (`.`은 현재 폴더)
- `code: command not found`가 나오면 `code` 명령이 등록되지 않은 것입니다. 이때는 VSCode 왼쪽 탐색기에서 파일 이름을 클릭하거나, `Ctrl+P`를 눌러 파일 이름 일부를 입력해 엽니다.

**Q. `ChatAnthropic(model=..., api_key=..., max_tokens=1000,)`에서 마지막 `1000,` 뒤에 쉼표를 넣는 이유는 무엇입니까?**

쉼표는 인자들을 구분하는 표시이고, 마지막 값 뒤의 쉼표(끝 쉼표, trailing comma)는 **없어도 동작합니다.** 여러 줄로 쓸 때 습관처럼 붙이는 이유는 두 가지입니다.

| 이유                             | 설명                                                                                                         |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| 줄을 추가할 때 실수가 줄어듭니다 | 쉼표가 없으면 새 줄을 추가할 때 앞 줄 끝에 쉼표 붙이는 것을 깜빡하면 `SyntaxError`가 납니다.                 |
| 변경 기록이 깔끔합니다           | Git으로 보면 줄을 추가했을 때 새 줄만 바뀐 것으로 나옵니다. 쉼표가 없으면 앞 줄도 같이 바뀐 것으로 나옵니다. |

한 줄로 쓸 때는 보통 붙이지 않습니다. `ChatAnthropic(model="claude-haiku-5-5", max_tokens=1000)`

**Q. 메시지 리스트에 `AIMessage(content="안녕하세요, 지민 님!")`을 쓴 이유는 무엇입니까?**

`AIMessage`는 Claude(AI)가 **이전에 했던 말**을 대화 기록에 넣는 메시지입니다. Claude는 지난 대화를 기억하지 못하므로(브랜치 16), 지난 질문과 지난 답을 함께 보내야 이어서 답할 수 있습니다.

| 순서 | 메시지                                   | 의미               |
| ---- | ---------------------------------------- | ------------------ |
| 1    | `SystemMessage`                          | 규칙               |
| 2    | `HumanMessage("내 이름은 지민이야.")`    | 사람이 이름을 말함 |
| 3    | `AIMessage("안녕하세요, 지민 님!")`      | AI가 이에 대답함   |
| 4    | `HumanMessage("내 이름이 뭐라고 했지?")` | 사람이 다시 물음   |

3번을 빼면 `HumanMessage`가 연달아 두 번 오게 되어, AI는 한 번도 대답하지 않은 실제 대화와 다른 모양의 기록이 됩니다. 이 실습에서는 연습을 위해 AI의 답을 임의로 적었고, Claude는 그것을 자기가 했던 말로 받아들입니다. 진짜 챗봇에서는 이 자리에 Claude가 실제로 한 답을 저장해서 넣습니다. (`add_message(messages, "assistant", answer)`)

### 실습 5. LangChain 호출의 오류 처리

LangChain이 내보내는 오류는 `AnthropicAuthenticationError`, `AnthropicModelNotFoundError`처럼 LangChain 쪽 이름이 붙어 있지만, 모두 `anthropic`의 오류(`AuthenticationError`, `NotFoundError`, `BadRequestError`, `APIConnectionError` 등)의 **자식 종류**입니다. 그래서 브랜치 15~21의 `except anthropic.AuthenticationError:` 같은 코드를 그대로 쓸 수 있습니다. `max_retries=0`은 이번 실험에서 자동 재시도를 끄는 설정입니다. 프로젝트 최상위 폴더에 `langchain_errors.py`를 만듭니다. (`"wrong-key"`는 일부러 틀리게 쓴 글이며 진짜 키가 아닙니다.)

```python
# LangChain 호출의 오류 처리 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

real_key = secrets["ANTHROPIC_API_KEY"]


def try_call(label, model, api_key):
    llm = ChatAnthropic(
        model=model,
        api_key=api_key,
        max_tokens=100,
        max_retries=0,
    )

    try:
        response = llm.invoke("안녕! 한 문장으로 인사해 줘.")
        print(f"[{label}] 성공: {response.text}")
    except anthropic.AuthenticationError:
        print(f"[{label}] 키가 올바르지 않아요.")
    except anthropic.NotFoundError:
        print(f"[{label}] 모델 이름을 찾을 수 없어요.")
    except anthropic.BadRequestError as e:
        print(f"[{label}] 요청이 잘못되었거나 사용 한도에 도달했어요. ({e.message})")
    except anthropic.APIConnectionError:
        print(f"[{label}] 서버에 연결하지 못했어요.")
    except anthropic.APIStatusError as e:
        print(f"[{label}] API 오류가 발생했어요. 상태 코드: {e.status_code}")


try_call("정상", "claude-haiku-5-5", real_key)
try_call("모델 이름 오류", "claude-haiku-5-5-x", real_key)
try_call("키 오류", "claude-haiku-5-5", "wrong-key")
```

```bash
python langchain_errors.py
```

예상 결과(정상 답은 실행마다 다릅니다):

```text
[정상] 성공: 안녕하세요! 만나서 반가워요.
[모델 이름 오류] 모델 이름을 찾을 수 없어요.
[키 오류] 키가 올바르지 않아요.
```

세 번 중 두 번이 오류인데도 프로그램이 죽지 않고, 오류 종류마다 다른 안내 문구가 나옵니다.

### 실습 6. 두뇌 파일에 `ask_langchain` 추가

`chatbot.py`의 맨 끝에 아래 함수를 추가합니다. 기존 코드는 건드리지 않습니다. 브랜치 15~17의 `ask_claude`와 같은 모양으로 **(답, 입력 Token, 출력 Token)** 세 값을 돌려줍니다. LangChain은 `system`을 별도 인자로 받지 않으므로 `system_prompt`가 있으면 메시지 리스트 맨 앞에 `system` 메시지를 붙입니다.

```python
def ask_langchain(llm, messages, system_prompt=""):
    if system_prompt == "":
        full_messages = messages
    else:
        full_messages = [{"role": "system", "content": system_prompt}] + messages

    response = llm.invoke(full_messages)

    usage = response.usage_metadata
    return response.text, usage["input_tokens"], usage["output_tokens"]
```

프로젝트 최상위 폴더에 `langchain_chat.py`를 만듭니다.

```python
# LangChain으로 Claude와 이어서 대화하기 + 비용 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import add_message, ask_langchain, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

system_prompt = "당신은 간결한 도우미입니다. 모든 답은 두 문장 이내로 합니다."

messages = []
total_cost = 0

print("LangChain 챗봇입니다. 끝내려면 '종료'를 입력하세요.")

while True:
    question = input("\n나: ").strip()

    if question == "종료":
        break

    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    add_message(messages, "user", question)

    try:
        answer, in_tokens, out_tokens = ask_langchain(llm, messages, system_prompt)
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
python langchain_chat.py
```

`안녕, 내 이름은 지민이야.` → `내 이름이 뭐라고 했지?` → `종료` 순서로 입력합니다.

예상 결과(답과 숫자는 실행마다 다릅니다):

```text
LangChain 챗봇입니다. 끝내려면 '종료'를 입력하세요.

나: 안녕, 내 이름은 지민이야.
Claude: (두 문장 이내의 인사)
이번 호출: 입력 NN Token, 출력 NN Token, 비용 $0.0000NNNN
누적 비용: $0.0000NNNN

나: 내 이름이 뭐라고 했지?
Claude: (지민이라는 답)
이번 호출: 입력 NNN Token, 출력 NN Token, 비용 $0.0000NNNN
누적 비용: $0.0000NNNN

나: 종료

대화를 마칩니다. 쌓인 메시지 개수: 4
```

`messages`는 지금까지 쓰던 `{"role": ..., "content": ...}` 딕셔너리 리스트를 그대로 씁니다. `ask_langchain`은 웹 화면에 아직 연결하지 않았습니다. 지금 웹 챗봇은 스트리밍(글자가 흘러나옴)으로 동작하고 이 함수는 답을 한 번에 받는 방식이라, 웹 연결은 **브랜치 24(LangChain stream)** 에서 스트리밍과 함께 합니다.

### 실습 7. anthropic 직접 호출과 LangChain 호출 비교

프로젝트 최상위 폴더에 `langchain_compare.py`를 만듭니다. 같은 모델, 같은 규칙, 같은 질문으로 `ask_claude`(`anthropic`)와 `ask_langchain`(LangChain)을 한 번씩 부릅니다.

```python
# anthropic 호출과 LangChain 호출 비교 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import add_message, ask_claude, ask_langchain, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

api_key = secrets["ANTHROPIC_API_KEY"]

client = anthropic.Anthropic(api_key=api_key)
llm = ChatAnthropic(model="claude-haiku-5-5", api_key=api_key, max_tokens=1000)

system_prompt = "당신은 간결한 도우미입니다. 모든 답은 한 문장으로 합니다."
question = "파이썬 리스트가 뭔지 설명해 줘."

messages = []
add_message(messages, "user", question)

answer1, in1, out1 = ask_claude(client, messages, system_prompt)
answer2, in2, out2 = ask_langchain(llm, messages, system_prompt)

print("질문:", question)

print("\n[anthropic 직접 호출]")
print("답변:", answer1)
print(f"입력 {in1} Token, 출력 {out1} Token, 비용 ${calculate_cost(in1, out1):.8f}")

print("\n[LangChain 호출]")
print("답변:", answer2)
print(f"입력 {in2} Token, 출력 {out2} Token, 비용 ${calculate_cost(in2, out2):.8f}")
```

```bash
python langchain_compare.py
```

실행 결과(Token과 비용 줄만 옮겼습니다. 답 문장은 실행마다 다릅니다):

```text
입력 64 Token, 출력 90 Token, 비용 $0.00005140
입력 64 Token, 출력 95 Token, 비용 $0.00005390
```

|            | anthropic 직접 호출 | LangChain 호출 |
| ---------- | ------------------- | -------------- |
| 입력 Token | 64                  | 64             |
| 출력 Token | 90                  | 95             |
| 비용       | `$0.00005140`       | `$0.00005390`  |

- **입력 Token이 `64`로 정확히 같습니다.** LangChain이 보낸 `system`과 질문을 그대로 전달했다는 뜻입니다.
- 출력이 `90`과 `95`로 다른 것은 두 방식의 차이가 아니라 Claude가 매번 새로 쓰는 답의 길이 차이입니다. 비용 차이(`$0.0000025`)도 그 5 Token 때문입니다. (`(64 × 0.10 + 90 × 0.50) ÷ 1,000,000 = $0.0000514`, `(64 × 0.10 + 95 × 0.50) ÷ 1,000,000 = $0.0000539`)
- 한 문장 답인데 출력이 90 안팎인 것은 답을 쓰기 전에 생각하는 데 쓴 Token도 출력으로 청구되기 때문일 가능성이 큽니다. (브랜치 16)
- LangChain은 `anthropic` 위에 얹은 **같은 호출의 다른 포장**입니다. LangChain의 진짜 장점은 브랜치 23(PromptTemplate, OutputParser, LCEL)에서 드러납니다.

### 실습 8. 점검

```bash
grep -n "model=" chatbot.py langchain_chat.py langchain_compare.py langchain_hello.py langchain_messages.py
cat requirements.txt
python app.py
streamlit run streamlit_app.py
```

- `model=` 줄이 모두 `model="claude-haiku-5-5",`로 끝나고 `modle`이나 `-x`가 없어야 합니다. (`langchain_errors.py`는 일부러 `-x`를 쓰므로 뺍니다.)
- `requirements.txt`는 `streamlit`, `anthropic`, `langchain-anthropic` 세 줄입니다.
- 터미널 챗봇(`app.py`)은 규칙표로 답하고, 웹 챗봇은 이번 브랜치에서 바뀌지 않았고 스트리밍으로 정상 동작해야 합니다.

### 자주 발생하는 오류

| 증상                                                                                             | 원인과 해결                                                                                                                                                                    |
| ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `UserWarning: modle is not default parameter` 와 `ValidationError ... model_name Field required` | `model=`을 `modle=`처럼 **오타**로 썼습니다. LangChain이 `modle`을 모르는 설정으로 보고 따로 보관한 뒤 필요한 `model`이 없다고 알립니다. 오류 맨 위의 경고 줄을 먼저 읽습니다. |
| `ModuleNotFoundError: No module named 'langchain_anthropic'`                                     | 가상환경이 꺼져 있거나 설치하지 않았습니다. 프롬프트에 `(.venv)`가 있는지 확인하고 `pip install langchain-anthropic`을 실행합니다.                                             |
| `ImportError: cannot import name 'ask_langchain'`                                                | `chatbot.py`에 함수를 추가하지 않았거나 저장하지 않았습니다.                                                                                                                   |
| 답이 중간에서 끊기거나 비어 있음                                                                 | `max_tokens`가 작습니다. 생각에 쓰인 Token도 `max_tokens`에 포함됩니다. 값을 키웁니다.                                                                                         |
| `TypeError: 'NoneType' object is not subscriptable` (`usage["..."]`)                             | `usage_metadata`가 비어 있습니다. 호출 방식을 확인합니다.                                                                                                                      |
| 오류 실험이 오래 걸림                                                                            | 자동 재시도 때문입니다. `max_retries=0`을 넣습니다.                                                                                                                            |
| `anthropic.APIError`에 안 잡히는 오류                                                            | 코드의 오타 같은 다른 종류의 오류일 수 있습니다. 오류 메시지의 종류 이름을 읽습니다.                                                                                           |
| 인증·모델·한도 오류                                                                              | 브랜치 15 오류표를 확인합니다.                                                                                                                                                 |

### 확인 문제

**문제 1.** `anthropic` 직접 호출의 `client.messages.create(...)`에 해당하는 LangChain 호출은 무엇입니까?

<details>
<summary>정답 보기</summary>

`llm.invoke(...)`입니다. `llm`은 `ChatAnthropic(model=..., api_key=..., max_tokens=...)`으로 만든 객체입니다.

</details>

**문제 2.** LangChain 응답에서 답을 `response.content[0]` 대신 `response.text`로 꺼내는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

`content`는 생각 블록이 섞인 리스트일 수 있어서 첫 칸이 답이라고 가정하면 안 되기 때문입니다. `response.text`는 글(text) 블록만 모아 한 글로 돌려줍니다.

</details>

**문제 3.** `anthropic`의 `"user"`, `"assistant"`, `system=`은 LangChain에서 각각 무엇에 해당합니까?

<details>
<summary>정답 보기</summary>

`"user"`는 `HumanMessage`, `"assistant"`는 `AIMessage`, `system=`은 `SystemMessage`입니다. LangChain에서는 `SystemMessage`를 별도 인자가 아니라 메시지 리스트의 맨 앞에 넣습니다.

</details>

**문제 4.** LangChain 호출에서 난 오류를 `except anthropic.AuthenticationError:`로 잡을 수 있는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

LangChain의 오류(`AnthropicAuthenticationError` 등)가 `anthropic`의 오류(`AuthenticationError` 등)의 자식 종류이기 때문입니다. 자식 종류의 오류는 부모 종류의 `except`에 잡힙니다.

</details>

**문제 5.** 같은 질문을 `anthropic`과 LangChain으로 호출했을 때 입력 Token이 같게 나온 것은 무엇을 뜻합니까?

<details>
<summary>정답 보기</summary>

LangChain이 보낸 `system`과 질문을 그대로 전달했다는 뜻입니다. LangChain은 `anthropic` 위에 얹은 같은 호출의 다른 포장입니다. (출력 Token은 Claude가 매번 새로 쓰는 답의 길이에 따라 다릅니다.)

</details>

**문제 6.** `model=`을 `modle=`로 잘못 쓰면 어떤 오류가 나며, 어디를 먼저 읽어야 합니까?

<details>
<summary>정답 보기</summary>

`ValidationError ... model_name Field required`가 나지만, 오류 맨 위의 `UserWarning: modle is not default parameter` 경고 줄에 `modle`이라는 잘못된 이름이 그대로 적혀 있으므로 그 줄을 먼저 읽으면 오타를 찾을 수 있습니다.

</details>

### 핵심 정리

- LangChain은 여러 AI의 모델과 도구를 같은 방식으로 다루게 해 주는 도구 모음이고, Claude는 `langchain-anthropic`의 `ChatAnthropic`으로 호출합니다.
- `llm.invoke(입력)`이 `create`에 해당하며, 답은 `response.text`, Token은 `response.usage_metadata`로 꺼냅니다.
- 메시지는 `SystemMessage`(규칙), `HumanMessage`(사람), `AIMessage`(AI)로 구분하고, `system`은 리스트 맨 앞에 넣습니다. 기존 `{"role": ..., "content": ...}` 딕셔너리 리스트도 그대로 넘길 수 있습니다.
- LangChain의 오류는 `anthropic` 오류의 자식 종류라서 기존 `except anthropic....`이 그대로 통합니다.
- `ask_langchain`은 `ask_claude`와 같은 모양(답, 입력 Token, 출력 Token)으로 만들어 서로 바꿔 끼우기 쉽습니다. 웹 연결은 스트리밍과 함께 브랜치 24에서 합니다.
- LangChain은 `anthropic` 위에 얹은 같은 호출의 다른 포장이라 입력 Token과 비용 계산이 같습니다. 진짜 장점은 브랜치 23의 PromptTemplate, OutputParser, LCEL에서 드러납니다.
- 오류를 만났을 때는 오류 메시지의 맨 위 경고 줄과 오타부터 확인합니다.
- 다음 브랜치(23)에서는 PromptTemplate, OutputParser, LCEL(체인으로 연결하는 문법)을 배웁니다.
