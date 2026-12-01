## 12. Streamlit 시작

> 브랜치: `12` / 학습 시간: 2.5시간

### 목표

- Streamlit을 설치하고 웹 화면을 처음 띄웁니다.
- 글자, 입력칸, 버튼, 선택 위젯을 화면에 올립니다.
- "화면에서 무언가 할 때마다 코드 전체가 다시 실행된다"는 원리를 이해합니다.
- 브랜치 09~11에서 만든 `chatbot.py`를 **고치지 않고** 웹 화면에 연결합니다.

### 핵심 개념

| 개념                                                                 | 설명                                                                                       |
| -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| Streamlit                                                            | Python 코드만으로 웹 화면을 만드는 도구입니다.                                             |
| `streamlit run 파일명`                                               | 웹 앱을 실행합니다. 주소는 `http://localhost:8501` 입니다.                                 |
| `Ctrl+C`                                                             | 터미널에서 실행 중인 앱을 끕니다.                                                          |
| `import streamlit as st`                                             | Streamlit을 `st`라는 짧은 이름으로 불러옵니다.                                             |
| `st.title` / `st.header` / `st.subheader`                            | 크기가 다른 제목을 보여 줍니다.                                                            |
| `st.write` / `st.markdown` / `st.caption` / `st.code` / `st.divider` | 글자, 서식 글자, 작은 글자, 코드 상자, 구분선을 보여 줍니다.                               |
| `st.text_input`                                                      | 글자 입력칸입니다. 입력한 글자를 돌려주고, 처음에는 `""` 입니다.                           |
| `st.button`                                                          | 버튼입니다. **누른 순간의 실행에서만** `True`, 평소에는 `False` 입니다.                    |
| 전체 재실행                                                          | 화면에서 무언가 할 때마다 코드가 맨 위부터 다시 실행됩니다. 변수는 처음 값으로 돌아갑니다. |
| `st.selectbox` / `st.slider`                                         | 목록에서 고르기 / 슬라이더로 숫자 고르기. 둘 다 값을 돌려줍니다.                           |
| 중첩 `if`                                                            | `if` 안에 `if`를 넣을 수 있습니다. 안쪽은 4칸 더 들여씁니다.                               |
| `requirements.txt`                                                   | 프로젝트에 필요한 패키지 목록 파일입니다.                                                  |

### 실습 1. 브랜치 만들기

```bash
git status
git switch -c 12
git branch
```

예상 결과:

```text
On branch 11
nothing to commit, working tree clean
Switched to a new branch '12'
  01
  ...
  11
* 12
  main
```

### 실습 2. Streamlit 설치

가상환경이 켜져 있는지(`(.venv)` 표시) 확인한 뒤 설치합니다.

```bash
pip install streamlit
pip show streamlit
streamlit --version
```

예상 결과(버전 숫자는 설치 시점에 따라 다를 수 있습니다):

```text
Name: streamlit
Version: 1.67.0
...
Streamlit, version 1.67.0
```

프로젝트 루트에 `requirements.txt` 파일을 만들고 아래 한 줄을 적습니다. (버전 고정은 브랜치 24에서 `pip freeze`로 합니다.)

```text
streamlit
```

### 실습 3. 첫 화면 실행

`streamlit_app.py` 파일을 만들고 제목과 글자를 보여 줍니다.

```python
import streamlit as st

st.title("AI Chat Studio Python")
st.write("Streamlit 첫 화면입니다.")
```

실행:

```bash
streamlit run streamlit_app.py
```

예상 결과(터미널):

```text
  Local URL: http://localhost:8501
  Network URL: http://192.168.0.7:8501
```

브라우저가 자동으로 열리고 제목과 글자가 보입니다. 이메일을 묻는 화면이 나오면 `Enter`를 누릅니다. 끄려면 터미널에서 `Ctrl+C`를 누릅니다.

### 실습 4. 글자 보여 주기

```python
import streamlit as st

st.title("title: 가장 큰 제목")
st.header("header: 큰 제목")
st.subheader("subheader: 중간 제목")
st.write("write: 가장 많이 쓰는 출력")
st.markdown("markdown: **굵게**와 *기울임*")
st.caption("caption: 작은 설명 글자")
st.divider()
st.code("print('hello')", language="python")
```

예상 결과: 크기가 다른 제목들, 굵은 글씨, 작은 글씨, 가로 구분선, 코드 상자가 순서대로 보입니다. 파일을 저장하면 브라우저 오른쪽 위에 **Rerun** 버튼이 나타나고, 누르면 변경 내용이 반영됩니다.

### 실습 5. 입력과 버튼

```python
import streamlit as st

name = st.text_input("이름을 입력하세요")
st.write("입력한 이름:", name)

if st.button("인사하기"):
    st.write(name, "님, 안녕하세요!")
```

예상 결과:

```text
처음:                입력한 이름:            (빈칸)
이름 입력 후 Enter:  입력한 이름: 홍길동
인사하기 클릭:       입력한 이름: 홍길동
                     홍길동 님, 안녕하세요!
```

`st.button`은 누른 순간의 실행에서만 `True`입니다. 그래서 인사 메시지는 버튼을 누른 순간에만 보이고, 다시 `Enter`를 치면 사라집니다.

### 실습 6. 화면이 바뀔 때마다 코드가 다시 실행되는 원리

```python
import streamlit as st
from datetime import datetime

st.title("재실행 원리")

st.write("코드가 실행된 시각:", datetime.now().strftime("%H:%M:%S"))

count = 0
st.write("count 값:", count)

if st.button("1 늘리기"):
    count = count + 1
    st.write("버튼을 눌렀어요. count가 지금", count, "입니다.")
```

버튼을 3번 누른 뒤의 화면:

```text
코드가 실행된 시각: 14:30:26      ← 누를 때마다 바뀜
count 값: 0                       ← 항상 0
버튼을 눌렀어요. count가 지금 1 입니다.   ← 3이 아니라 항상 1
```

이유: 버튼을 누르면 코드 전체가 맨 위부터 다시 실행되고, `count = 0`도 다시 실행됩니다. 맨 위 `count 값:` 줄은 `count + 1`보다 먼저 실행되므로 항상 0입니다. 이 문제를 해결하는 도구가 브랜치 13의 `st.session_state`입니다.

### 실습 7. chatbot.py 연결 (질문 → 답변)

`chatbot.py`는 한 줄도 고치지 않고 `streamlit_app.py`에서 불러옵니다. 반드시 **프로젝트 폴더에서** 실행해야 합니다.

```python
import streamlit as st
from chatbot import get_answer, calculate_cost

st.title("AI Chat Studio Python")

question = st.text_input("AI에게 물어볼 말을 입력하세요")

if st.button("보내기"):
    question = question.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)
        cost = calculate_cost(len(question), len(answer))

        st.write("사용자:", question)
        st.write("AI:", answer)
        st.write(f"이번 비용: ${cost:.8f}")
```

예상 결과:

```text
입력 "안녕" → 보내기:
사용자: 안녕
AI: 안녕하세요! 무엇을 도와드릴까요?
이번 비용: $0.00000870

입력 "토큰이 뭐야?" → 보내기:
사용자: 토큰이 뭐야?
AI: Token은 AI가 글을 나누는 작은 조각이에요.

입력을 비운 채 보내기:
질문이 비어 있어요. 다시 입력해 주세요.
```

중첩 `if`: 바깥 `if st.button(...)`은 버튼을 누른 실행에서만 안쪽을 실행하고, 안쪽 `if question == ""`는 빈 질문을 걸러 냅니다. 빈 질문 문장은 `if` 쪽에서, 정상 답변은 `else` 쪽에서 나옵니다.

### 실습 8. 선택 위젯과 예상 비용 표시

실습 7 코드 **맨 아래**에 이어서 추가합니다. 아래가 이 브랜치의 **최종 `streamlit_app.py` 전체 코드**입니다.

```python
import streamlit as st
from chatbot import get_answer, calculate_cost

st.title("AI Chat Studio Python")

question = st.text_input("AI에게 물어볼 말을 입력하세요")

if st.button("보내기"):
    question = question.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)
        cost = calculate_cost(len(question), len(answer))

        st.write("사용자:", question)
        st.write("AI:", answer)
        st.write(f"이번 비용: ${cost:.8f}")

st.divider()
st.subheader("예상 비용 계산기")

prices = {
    "예시 모델 A": {"input": 0.10, "output": 0.50},
    "예시 모델 B": {"input": 1.00, "output": 5.00},
}

model_name = st.selectbox("모델을 고르세요", list(prices.keys()))
in_tokens = st.slider("입력 Token 수", 0, 10000, 1000)
out_tokens = st.slider("출력 Token 수", 0, 10000, 1000)

price = prices[model_name]
calc_cost = calculate_cost(in_tokens, out_tokens, price["input"], price["output"])

st.write("선택한 모델:", model_name)
st.write(f"예상 비용: ${calc_cost:.8f}")
```

예상 결과:

```text
처음 (모델 A, 1000 / 1000):
선택한 모델: 예시 모델 A
예상 비용: $0.00060000

모델을 예시 모델 B로 변경:
선택한 모델: 예시 모델 B
예상 비용: $0.00600000        ← 모델 A의 10배
```

- `list(prices.keys())`: 딕셔너리의 키를 리스트로 만들어 선택 목록으로 씁니다.
- `price = prices[model_name]`: 고른 모델의 단가 딕셔너리를 꺼냅니다.
- 위젯을 움직이면 코드가 다시 실행되므로 비용이 바로 바뀝니다. 단가는 **예시용**이며 실제 단가는 브랜치 15에서 확인합니다.
- 슬라이더를 움직이면 위쪽 채팅 답변이 사라집니다. 브랜치 13에서 해결합니다.

### 자주 발생하는 오류

| 증상                                             | 원인과 해결                                                                    |
| ------------------------------------------------ | ------------------------------------------------------------------------------ |
| `streamlit: command not found`                   | 가상환경이 꺼져 있습니다. `source .venv/Scripts/activate` 후 다시 실행합니다.  |
| `ModuleNotFoundError: No module named 'chatbot'` | 프로젝트 폴더가 아닌 곳에서 실행했습니다. 프로젝트 폴더로 `cd` 후 실행합니다.  |
| 수정했는데 화면이 그대로                         | 저장(`Ctrl+S`)을 안 했거나 **Rerun**을 누르지 않았습니다.                      |
| 인사·답변이 갑자기 사라짐                        | 오류가 아닙니다. 코드 전체가 다시 실행되고 버튼이 `False`가 되었기 때문입니다. |
| `IndentationError`                               | 중첩 `if` 안쪽 줄의 들여쓰기가 4칸씩인지 확인합니다.                           |
| `KeyError`                                       | 딕셔너리 키 철자(`"input"`, `"output"`)를 확인합니다.                          |
| 접속 주소가 안 열림                              | 터미널에서 앱이 켜져 있는지, 주소가 `http://localhost:8501`인지 확인합니다.    |

### 확인 문제

**문제 1.** 버튼을 누르지 않은 평소에 `st.button("보내기")`가 돌려주는 값은 무엇입니까?

<details>
<summary>정답 보기</summary>

`False` 입니다. 버튼을 누른 순간의 실행에서만 `True`가 됩니다.

</details>

**문제 2.** 아래 코드에서 버튼을 3번 누르면 마지막에 화면에 나오는 `count` 값은 무엇이고, 그 이유는 무엇입니까?

```python
count = 0
if st.button("1 늘리기"):
    count = count + 1
    st.write(count)
```

<details>
<summary>정답 보기</summary>

`1` 입니다. 버튼을 누를 때마다 코드 전체가 처음부터 다시 실행되어 `count = 0`도 다시 실행되기 때문입니다.

</details>

**문제 3.** `from chatbot import get_answer` 를 쓰려면 어느 위치에서 `streamlit run`을 실행해야 합니까?

<details>
<summary>정답 보기</summary>

`chatbot.py`가 있는 프로젝트 폴더에서 실행해야 합니다.

</details>

**문제 4.** 모델 단가가 입력·출력 모두 10배인 모델은 같은 Token 수에서 비용이 몇 배입니까?

<details>
<summary>정답 보기</summary>

10배입니다. 비용은 `(입력 Token × 입력 단가 + 출력 Token × 출력 단가) ÷ 1,000,000` 이므로 단가가 10배면 비용도 10배입니다.

</details>

### 핵심 정리

- Streamlit은 Python 코드만으로 웹 화면을 만듭니다. 실행은 `streamlit run streamlit_app.py` 입니다.
- 화면에서 무언가 할 때마다 **코드 전체가 맨 위부터 다시 실행**되고, 변수는 처음 값으로 돌아갑니다.
- `st.button`은 누른 순간의 실행에서만 `True` 입니다.
- 위젯(`text_input`, `selectbox`, `slider`)은 모두 값을 돌려주는 함수입니다.
- `chatbot.py`(두뇌)는 터미널 화면과 웹 화면이 함께 쓸 수 있습니다.
- 대화 기록을 유지하는 방법은 다음 브랜치의 `st.session_state` 입니다.
