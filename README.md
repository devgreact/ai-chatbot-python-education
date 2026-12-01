## 19. Context Engineering

> 브랜치: `19` / 학습 시간: 2.5시간

### 목표

- 컨텍스트(Claude가 한 번 답할 때 눈앞에 놓고 보는 모든 재료)가 무엇으로 이루어지는지 이해합니다.
- Claude가 **스스로 알 수 없는 정보**(현재 시각, 사용자 이름, 우리 자료)를 우리가 컨텍스트에 넣어 주는 방법을 익힙니다.
- "자료에 없으면 모른다고 답하라"는 규칙이 왜 필요한지 실험합니다.
- 컨텍스트에 넣는 자료가 길어질수록 **입력 Token과 비용이 얼마나 늘어나는지** 숫자로 확인합니다.
- 재료들을 하나의 `system` 글로 조립하는 함수를 만들고 웹 챗봇에 연결합니다.

### 핵심 개념

| 개념                             | 설명                                                                                                                             |
| -------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| 컨텍스트(context)                | 한 번의 호출에서 Claude가 보는 전체 재료입니다. `system` 프롬프트, 지난 대화(`messages`), 지금 질문이 모두 포함됩니다.           |
| Context Engineering              | 컨텍스트에 **무엇을 넣고, 무엇을 빼고, 어떻게 배치할지** 설계하는 일입니다.                                                      |
| 스스로 알 수 없는 정보           | Claude에게는 실시간 시계가 없고, 사용자가 누구인지, 우리 회사·학원 자료가 무엇인지도 모릅니다. 우리 프로그램이 넣어 줘야 합니다. |
| 자료 넣기                        | 자료를 `system`에 붙여 넣으면 그것을 보고 답할 수 있습니다. 자료가 짧을 때만 쓰는 방법입니다.                                    |
| "모르면 모른다고" 규칙           | 규칙이 없으면 자료에 없는 내용을 지어낼 위험이 있고 답이 일정하지 않습니다. 규칙을 명시하고 여러 번 확인합니다.                  |
| 입력 Token 비용                  | 자료와 `system`은 질문할 때마다 통째로 다시 전송되어 입력 Token으로 청구됩니다.                                                  |
| `build_system_prompt`            | 성격, 현재 시각, 사용자 이름, 자료를 하나의 `system` 글로 조립하는 함수입니다. 비어 있는 재료는 뺍니다.                          |
| `"\n\n".join(리스트)`            | 리스트의 글들을 빈 줄 하나(`\n\n`)로 이어 붙여 하나의 글로 만듭니다. `\n`은 줄바꿈 기호입니다.                                   |
| `"글" * 횟수`                    | 글에 정수를 곱하면 그만큼 반복됩니다. 예: `"가나" * 3`은 `"가나가나가나"`입니다.                                                 |
| `st.text_input` / `st.text_area` | 한 줄 / 여러 줄 입력칸을 그리고 **입력된 글**을 돌려줍니다. 비어 있으면 `""`입니다.                                              |
| `st.warning`                     | 노란 경고 상자를 그립니다.                                                                                                       |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 19
git branch
```

예상 결과:

```text
On branch 18
nothing to commit, working tree clean
Switched to a new branch '19'
  01
  ...
  18
* 19
  main
```

### 실습 2. Claude가 모르는 정보: 현재 시각 넣어 주기

먼저 `get_now_text()`(브랜치 11)가 돌려주는 모양을 확인합니다.

```bash
python -c "from chatbot import get_now_text; print(get_now_text())"
```

```text
2026-12-01 14:30:05
```

(시각은 지금 시각입니다.) 프로젝트 최상위 폴더에 `context_test.py`를 만듭니다.

```python
# 컨텍스트에 날짜를 넣었을 때 달라지는 답 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude, get_now_text

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

question = "오늘 날짜가 며칠이야? 날짜만 한 줄로 답해 줘."

system_prompts = ["", "현재 시각은 " + get_now_text() + "입니다."]
labels = ["컨텍스트 없음", "시각을 넣어 줌"]

for index in range(len(system_prompts)):
    messages = []
    add_message(messages, "user", question)

    answer, in_tokens, out_tokens = ask_claude(client, messages, system_prompts[index])

    print("\n----------------------------------------")
    print(f"[{labels[index]}] 질문: {question}")
    print("답변:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
```

```bash
python context_test.py
```

예상 결과(답은 실행마다 다릅니다):

```text
----------------------------------------
[컨텍스트 없음] 질문: 오늘 날짜가 며칠이야? 날짜만 한 줄로 답해 줘.
답변: (날짜를 알 수 없다고 하거나, 맞지 않을 수 있는 날짜)
입력 NN Token, 출력 NN Token

----------------------------------------
[시각을 넣어 줌] 질문: 오늘 날짜가 며칠이야? 날짜만 한 줄로 답해 줘.
답변: (system에 넣어 준 날짜)
입력 NN Token, 출력 NN Token
```

Claude는 실시간 시계가 없으므로 오늘 날짜는 우리가 `system`에 넣어 줘야 정확합니다.

### 실습 3. 자료를 컨텍스트에 넣고 답하게 하기

프로젝트 최상위 폴더에 `context_docs.py`를 만듭니다. (자료는 실습용으로 지어낸 가상의 학원 안내입니다.)

```python
# 자료를 컨텍스트에 넣고 답하게 하기 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

document = """그린 코딩 학원 안내
- 수업 시간: 평일 저녁 7시부터 9시 30분까지
- 휴무일: 일요일과 공휴일
- 수강료: 한 달에 20만 원
- 주차: 건물 주차장은 없고, 근처 공영주차장을 이용합니다."""

system_prompt = """당신은 그린 코딩 학원의 안내 도우미입니다.
규칙:
1. 아래 [자료]에 있는 내용만 근거로 답합니다.
2. 자료에 없는 내용은 추측하지 말고 "자료에 없어서 알 수 없어요."라고 답합니다.
3. 답은 한두 문장으로 합니다.

[자료]
""" + document

questions = [
    "일요일에도 수업해요?",
    "수강료가 얼마예요?",
    "환불 규정이 어떻게 돼요?",
]

for question in questions:
    messages = []
    add_message(messages, "user", question)

    answer, in_tokens, out_tokens = ask_claude(client, messages, system_prompt)

    print("\n----------------------------------------")
    print("질문:", question)
    print("답변:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
```

```bash
python context_docs.py
```

예상 결과(답은 실행마다 다릅니다):

```text
----------------------------------------
질문: 일요일에도 수업해요?
답변: (일요일은 휴무라는 내용)
입력 NNN Token, 출력 NN Token

----------------------------------------
질문: 수강료가 얼마예요?
답변: (한 달에 20만 원이라는 내용)
입력 NNN Token, 출력 NN Token

----------------------------------------
질문: 환불 규정이 어떻게 돼요?
답변: 자료에 없어서 알 수 없어요.
입력 NNN Token, 출력 NN Token
```

- 1·2번은 자료대로 답하고, 3번은 자료에 없으므로 지어내지 않고 모른다고 답해야 합니다.
- 글과 글은 `+`로 이어 붙일 수 있습니다. 자료는 질문마다 입력으로 청구되므로, 이 방식은 자료가 짧을 때만 씁니다. 자료가 많을 때의 방법(RAG)은 브랜치 35 이후에 배웁니다.

### 실습 4. 규칙이 있을 때와 없을 때

프로젝트 최상위 폴더에 `context_rules.py`를 만듭니다. 자료에 없는 질문 두 개를 규칙 없는 `system`과 규칙 있는 `system`에 각각 보냅니다.

```python
# 규칙이 있을 때와 없을 때 비교 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

document = """그린 코딩 학원 안내
- 수업 시간: 평일 저녁 7시부터 9시 30분까지
- 휴무일: 일요일과 공휴일
- 수강료: 한 달에 20만 원
- 주차: 건물 주차장은 없고, 근처 공영주차장을 이용합니다."""

without_rule = """당신은 그린 코딩 학원의 안내 도우미입니다.
아래 [자료]를 보고 학원 질문에 답합니다. 답은 한두 문장으로 합니다.

[자료]
""" + document

with_rule = """당신은 그린 코딩 학원의 안내 도우미입니다.
규칙:
1. 아래 [자료]에 있는 내용만 근거로 답합니다.
2. 자료에 없는 내용은 추측하지 말고 "자료에 없어서 알 수 없어요."라고 답합니다.
3. 답은 한두 문장으로 합니다.

[자료]
""" + document

system_prompts = [without_rule, with_rule]
labels = ["규칙 없음", "규칙 있음"]
questions = ["환불 규정이 어떻게 돼요?", "원장님 성함이 뭐예요?"]

for index in range(len(system_prompts)):
    for question in questions:
        messages = []
        add_message(messages, "user", question)

        answer, in_tokens, out_tokens = ask_claude(client, messages, system_prompts[index])

        print("\n----------------------------------------")
        print(f"[{labels[index]}] 질문: {question}")
        print("답변:", answer)
        print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
```

```bash
python context_rules.py
```

예상 결과(답은 실행마다 다릅니다):

```text
----------------------------------------
[규칙 없음] 질문: 환불 규정이 어떻게 돼요?
답변: (?)
...

----------------------------------------
[규칙 있음] 질문: 환불 규정이 어떻게 돼요?
답변: 자료에 없어서 알 수 없어요.
...
```

- `규칙 있음`은 두 질문 모두 `자료에 없어서 알 수 없어요.`로 일정하게 답해야 합니다.
- `규칙 없음`은 모른다고 하더라도 표현이 제각각이거나, 자료에 없는 내용을 지어낼 수 있습니다. 지어낼 수도, 안 지어낼 수도 있어서 **한 번의 결과로 안전하다고 단정할 수 없습니다.** 규칙을 명시하고 질문을 바꿔 가며 여러 번 확인합니다.

### 실습 5. 재료를 조립하는 `build_system_prompt`

`chatbot.py`의 맨 끝에 아래 함수를 추가합니다. 기존 코드는 건드리지 않습니다.

```python
def build_system_prompt(base_prompt, user_name="", reference=""):
    parts = []

    if base_prompt != "":
        parts.append(base_prompt)

    parts.append("현재 시각: " + get_now_text())

    if user_name != "":
        parts.append("사용자 이름: " + user_name)

    if reference != "":
        parts.append(
            "[자료]\n"
            + reference
            + '\n(자료에 없는 내용은 추측하지 말고 "자료에 없어서 알 수 없어요."라고 답합니다.)'
        )

    return "\n\n".join(parts)
```

```bash
python -c "from chatbot import build_system_prompt; print(build_system_prompt('당신은 도우미입니다.', '지민', '수강료는 20만 원입니다.'))"
```

예상 결과(시각은 지금 시각입니다):

```text
당신은 도우미입니다.

현재 시각: 2026-12-01 14:30:05

사용자 이름: 지민

[자료]
수강료는 20만 원입니다.
(자료에 없는 내용은 추측하지 말고 "자료에 없어서 알 수 없어요."라고 답합니다.)
```

- 성격, 이름, 자료가 비어 있으면 그 조각은 `system`에 넣지 않습니다. 현재 시각은 항상 넣습니다.
- 자료가 있을 때만 "자료에 없으면 모른다고 답하라"는 규칙을 함께 붙입니다.

### 실습 6. 웹 화면에 이름·자료 입력칸 연결

사이드바 위쪽 블록(`if prompt:`보다 위)에 `st.text_input`, `st.text_area`를 만들고, 처리할 때 `build_system_prompt`로 조립합니다. 입력칸이 `if prompt:` 블록보다 위에 있어야 처리할 때 값을 쓸 수 있습니다. 이 단계의 변경은 실습 7의 최종 코드에 모두 들어 있습니다.

```bash
streamlit run streamlit_app.py
```

확인 순서:

1. `내 이름`에 `지민`을 입력하고 채팅창에 `내 이름이 뭐야?`를 입력합니다.
2. `참고 자료`에 학원 안내 4줄을 붙여넣고 칸 밖을 클릭한 뒤 `수강료가 얼마예요?`, `환불 규정은요?`를 차례로 입력합니다.

예상 결과(답은 실행마다 다릅니다): 1번은 `지민`, 2번의 수강료는 자료대로 `20만 원`, 환불 규정은 `자료에 없어서 알 수 없어요.` 계열로 답합니다.

### 실습 7. 자료가 길어지면 비용이 얼마나 늘어나는가

프로젝트 최상위 폴더에 `context_size.py`를 만듭니다. 짧은 학원 안내를 1번, 20번, 100번 반복해 자료가 길어진 상황을 흉내 냅니다.

```python
# 자료가 길어질수록 입력 Token과 비용이 늘어나는 것 확인 (터미널 실습)

import tomllib
import anthropic
from chatbot import add_message, ask_claude, build_system_prompt, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

document = """그린 코딩 학원 안내
- 수업 시간: 평일 저녁 7시부터 9시 30분까지
- 휴무일: 일요일과 공휴일
- 수강료: 한 달에 20만 원
- 주차: 건물 주차장은 없고, 근처 공영주차장을 이용합니다.
"""

question = "수강료가 얼마예요? 숫자만 답해 줘."
repeat_counts = [1, 20, 100]

for count in repeat_counts:
    reference = document * count
    system_prompt = build_system_prompt("당신은 학원 안내 도우미입니다.", "", reference)

    messages = []
    add_message(messages, "user", question)

    answer, in_tokens, out_tokens = ask_claude(client, messages, system_prompt)
    cost = calculate_cost(in_tokens, out_tokens)

    print(f"\n자료 {count}번 반복 (글자 수 {len(reference)})")
    print("답변:", answer)
    print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")
    print(f"1번 호출 비용 ${cost:.8f} / 1000번 호출 비용 ${cost * 1000:.4f}")
```

```bash
python context_size.py
```

실행 결과:

```text
자료 1번 반복 (글자 수 110)
답변: 200000
입력 231 Token, 출력 4 Token
1번 호출 비용 $0.00002510 / 1000번 호출 비용 $0.0251

자료 20번 반복 (글자 수 2200)
답변: 200000
입력 2359 Token, 출력 4 Token
1번 호출 비용 $0.00023790 / 1000번 호출 비용 $0.2379

자료 100번 반복 (글자 수 11000)
답변: 200000
입력 11319 Token, 출력 4 Token
1번 호출 비용 $0.00113390 / 1000번 호출 비용 $1.1339
```

| 자료 반복 | 글자 수 | 입력 Token | 1번 호출 비용 | 1000번 호출 비용 |
| --------- | ------- | ---------- | ------------- | ---------------- |
| 1번       | 110     | 231        | `$0.00002510` | `$0.0251`        |
| 20번      | 2,200   | 2,359      | `$0.00023790` | `$0.2379`        |
| 100번     | 11,000  | 11,319     | `$0.00113390` | `$1.1339`        |

- 답은 세 번 모두 `200000`(20만 원)으로 같습니다. **정보는 그대로인데 비용만 약 45배** 커졌습니다. (`0.0011339 ÷ 0.0000251 ≈ 45`)
- 20번과 100번의 차이로 계산하면 자료 한 벌이 약 112 Token(`(11319 − 2359) ÷ 80`)이고, 나머지 약 119 Token은 성격·시각·질문 등 고정 부분입니다. `119 + 112 × 100 = 11319`
- 이번 한글 자료에서는 글자 수와 Token 수가 거의 비슷했습니다(110글자 ≈ 112 Token). 모든 글이 그렇다는 뜻은 아니므로 정확한 값은 `usage`로 확인합니다.
- 컨텍스트에는 **필요한 것만** 넣어야 합니다.

### 실습 8. 자료가 길면 경고하기 (streamlit_app.py 최종 코드)

자료 글자 수를 `st.caption`으로 보여 주고, `3000`글자를 넘으면 `st.warning`을 띄웁니다. 비용을 막는 것이 아니라 **사용자가 비용을 알고 쓰게** 알려 주는 장치입니다. 아래가 **`streamlit_app.py` 최종 전체 코드**입니다.

```python
import anthropic
import streamlit as st
from chatbot import add_message, calculate_cost, ask_claude, personas, build_system_prompt

st.set_page_config(page_title="AI Chat Studio", page_icon="💬")

client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

st.title("AI Chat Studio Python")
st.caption("Claude와 대화하는 챗봇입니다.")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "total_cost" not in st.session_state:
    st.session_state["total_cost"] = 0

if "total_input" not in st.session_state:
    st.session_state["total_input"] = 0

if "total_output" not in st.session_state:
    st.session_state["total_output"] = 0

with st.sidebar:
    st.header("챗봇 성격")
    persona_name = st.selectbox("성격을 고르세요", list(personas))

    st.header("내 정보와 자료")
    user_name = st.text_input("내 이름 (선택)")
    reference = st.text_area("참고 자료 (선택)", height=150)
    st.caption(f"자료 글자 수: {len(reference)}")

    if len(reference) > 3000:
        st.warning("자료가 길면 질문할 때마다 비용이 커져요. 꼭 필요한 내용만 남겨 주세요.")

prompt = st.chat_input("메시지를 입력하세요")

if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        add_message(st.session_state["messages"], "user", question)

        system_prompt = build_system_prompt(
            personas[persona_name], user_name.strip(), reference.strip()
        )
        error_message = ""

        try:
            with st.spinner("Claude가 생각하는 중..."):
                answer, in_tokens, out_tokens = ask_claude(
                    client, st.session_state["messages"], system_prompt
                )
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
        else:
            add_message(st.session_state["messages"], "assistant", answer)
            cost = calculate_cost(in_tokens, out_tokens)
            st.session_state["total_cost"] = st.session_state["total_cost"] + cost
            st.session_state["total_input"] = st.session_state["total_input"] + in_tokens
            st.session_state["total_output"] = st.session_state["total_output"] + out_tokens

with st.sidebar:
    st.header("대화 정보")

    if st.button("대화 기록 지우기"):
        st.session_state["messages"] = []
        st.session_state["total_cost"] = 0
        st.session_state["total_input"] = 0
        st.session_state["total_output"] = 0

    st.write(f"누적 입력 Token: {st.session_state['total_input']}")
    st.write(f"누적 출력 Token: {st.session_state['total_output']}")
    st.caption("새로고침(F5)하면 대화가 사라집니다.")

col1, col2 = st.columns(2)
col1.metric("메시지 개수", len(st.session_state["messages"]))
col2.metric("누적 비용", f"${st.session_state['total_cost']:.8f}")

if len(st.session_state["messages"]) == 0:
    st.info("아래 입력창에 메시지를 입력해 대화를 시작해 보세요.")

for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])
```

경고 확인용 긴 글은 터미널에서 만듭니다.

```bash
python -c "print('그린 코딩 학원 안내 ' * 330)"
```

출력된 3,300글자를 `참고 자료` 칸에 붙여넣고 칸 밖을 클릭하면 `자료 글자 수: 3300`과 노란 경고 상자가 나타납니다. 글을 줄이면 경고가 사라집니다.

### 자주 발생하는 오류

| 증상                                                     | 원인과 해결                                                                                                                              |
| -------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `ImportError: cannot import name 'build_system_prompt'`  | `chatbot.py` 끝에 함수를 추가하지 않았거나 저장하지 않았습니다.                                                                          |
| `NameError: name 'get_now_text' is not defined`          | `chatbot.py`의 `get_now_text` 함수가 지워졌거나 철자가 다릅니다. `context_test.py`는 import 줄에 `get_now_text`를 포함했는지 확인합니다. |
| `NameError: name 'user_name' is not defined`             | 입력칸(`st.text_input`)이 `if prompt:` 블록보다 아래에 있습니다. 위쪽 사이드바 블록으로 올립니다.                                        |
| `TypeError: can only concatenate str (not "int") to str` | 글과 숫자를 `+`로 이었습니다. 숫자는 `str(숫자)`로 바꾸거나 f-string을 씁니다.                                                           |
| 자료 칸에 쓴 내용이 답에 반영되지 않음                   | 입력 후 칸 밖을 클릭하거나 `Ctrl+Enter`로 입력을 확정했는지 확인합니다.                                                                  |
| 자료에 없는 내용을 지어냄                                | "자료에 없으면 모른다고 답하라"는 규칙이 빠졌거나 모호합니다. 규칙을 번호로 명확히 쓰고 여러 질문으로 다시 확인합니다.                   |
| 입력 Token이 갑자기 큼                                   | 자료를 길게 붙였거나 `* 횟수`를 크게 썼습니다. `usage`의 입력 Token을 확인합니다.                                                        |
| `chatbot.py`를 고쳤는데 반영되지 않음                    | 서버가 옛 코드를 쓰고 있을 수 있습니다. `Ctrl+C`로 끄고 `streamlit run`을 다시 시작합니다.                                               |
| 인증·모델·한도 오류                                      | 브랜치 15 오류표를 확인합니다.                                                                                                           |

### 확인 문제

**문제 1.** 컨텍스트에는 무엇이 포함됩니까?

<details>
<summary>정답 보기</summary>

`system` 프롬프트, 지난 대화(`messages`), 지금 질문, 그리고 그 안에 넣은 자료나 사용자 정보 등 Claude가 한 번 답할 때 보는 모든 재료가 포함됩니다.

</details>

**문제 2.** Claude에게 오늘 날짜를 알려 주려면 어떻게 해야 합니까?

<details>
<summary>정답 보기</summary>

Claude는 실시간 시계가 없으므로 프로그램이 현재 시각을 구해(`get_now_text()`) `system`에 글로 넣어 줘야 합니다.

</details>

**문제 3.** 자료를 넣을 때 "자료에 없으면 모른다고 답하라"는 규칙을 함께 쓰는 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

규칙이 없으면 자료에 없는 내용을 지어내거나 답이 제각각일 수 있기 때문입니다. 한 번의 결과로 안전하다고 단정할 수 없으므로 규칙을 명시하고 질문을 바꿔 가며 여러 번 확인합니다.

</details>

**문제 4.** 같은 질문인데 자료를 1번에서 100번 반복으로 늘렸더니 답은 같고 비용만 약 45배 늘었습니다. 이유는 무엇입니까?

<details>
<summary>정답 보기</summary>

자료가 질문할 때마다 통째로 `system`으로 전송되어 입력 Token으로 청구되기 때문입니다. 필요한 정보는 같아도 자료가 길어진 만큼 입력 Token이 늘어납니다.

</details>

**문제 5.** `"\n\n".join(["가", "나", "다"])`의 결과는 무엇입니까?

<details>
<summary>정답 보기</summary>

`"가\n\n나\n\n다"`입니다. 리스트의 글들 사이에 `\n\n`(빈 줄 하나)을 넣어 하나의 글로 이어 붙입니다. 출력하면 가, 빈 줄, 나, 빈 줄, 다 순서로 보입니다.

</details>

**문제 6.** 입력 Token이 `2359`이고 출력 Token이 `4`일 때 Haiku 5.5(입력 $0.10, 출력 $0.50, 100만 Token당)의 1번 호출 비용은 얼마입니까?

<details>
<summary>정답 보기</summary>

`(2359 × 0.10 + 4 × 0.50) ÷ 1,000,000 = (235.9 + 2) ÷ 1,000,000 = 0.0002379` 달러입니다. `$0.00023790`으로 표시합니다.

</details>

### 핵심 정리

- 컨텍스트는 Claude가 한 번 답할 때 보는 모든 재료이고, Context Engineering은 거기에 무엇을 넣고 뺄지 설계하는 일입니다.
- 현재 시각, 사용자 이름, 우리 자료처럼 Claude가 스스로 알 수 없는 정보는 프로그램이 `system`에 넣어 줍니다.
- 자료를 넣을 때는 "자료에 없으면 모른다고 답하라"는 규칙을 함께 쓰고, 질문을 바꿔 가며 여러 번 확인합니다.
- 자료와 `system`은 질문할 때마다 통째로 전송되어 입력 Token으로 청구됩니다. 이번 실험에서 자료를 100배로 늘리자 비용이 약 45배가 되었습니다.
- `build_system_prompt`로 성격, 시각, 이름, 자료를 한 글로 조립하고, 비어 있는 재료는 뺍니다.
- 입력칸은 `if prompt:` 블록보다 위에 두어야 처리할 때 값을 쓸 수 있습니다.
- 자료가 길면 글자 수를 보여 주고 경고해 사용자가 비용을 알고 쓰게 합니다.
- 자료를 통째로 붙여 넣는 방법은 자료가 짧을 때만 씁니다. 자료가 많을 때의 방법(RAG)은 브랜치 35 이후에 배우고, 대화 기록이 길어지는 문제는 브랜치 25~26에서 다룹니다.
- 다음 브랜치(20)에서는 답을 한 번에 받지 않고 조금씩 받는 Generator와 `yield`를 배웁니다.
