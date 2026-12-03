## 39. Multimodal: 이미지 질문 (선택)

**브랜치:** `39`

### 목표

- 글만이 아니라 **이미지도** Claude에게 보내 답을 받습니다.
- 이미지 보내기를 `chatbot.py` 함수로 정리하고, Streamlit 화면에서 이미지를 올려 질문합니다.
- 보내기 **전에** 장수·크기·형식을 검사하고, API 오류를 읽기 쉬운 문구로 보여 줍니다.

### 핵심 개념

| 개념                  | 쉬운 설명                                                                                                                                            |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| 바이트(bytes)         | 파일의 실제 내용입니다. 이미지는 글자가 아니라 바이트 덩어리입니다.                                                                                  |
| base64                | 바이트를 알파벳과 숫자로 된 글자로 바꾸는 방식입니다. 요청은 글자(JSON)로만 보낼 수 있어서 이미지를 글자로 바꿔 보냅니다. 크기는 약 1.33배가 됩니다. |
| `media_type`          | 이미지 종류 이름입니다(`image/png`, `image/jpeg`, `image/gif`, `image/webp`). 실제 파일 형식과 같아야 합니다.                                        |
| 이미지 블록과 글 블록 | 메시지의 `content`를 글 하나가 아니라 **블록 목록**으로 만듭니다. 문서는 이미지를 글보다 앞에 두는 구조를 권장합니다.                                |
| 이미지 토큰           | 이미지는 28×28 픽셀 조각 하나가 토큰 하나입니다. 가로÷28(올림) × 세로÷28(올림)입니다. 400×300이면 15 × 11 = 165토큰입니다.                           |
| 내용으로 형식 판별    | 확장자는 이름일 뿐이라, 파일 내용을 Pillow로 열어 형식(PNG, JPEG 등)을 알아냅니다.                                                                   |
| 보내기 전 검사        | 비용이 들기 전에 걸러 냅니다. 문제가 하나라도 있으면 Claude를 부르지 않습니다.                                                                       |

### 문서의 한도와 우리 앱의 제한

Claude API(문서 기준)의 한도는 이렇습니다. 이미지 한 장은 base64로 바꾼 뒤 10MB 이하, 가로세로 각각 8000px 이하, 한 요청에 최대 100장(200k 컨텍스트 모델 기준)입니다. 형식은 JPEG, PNG, GIF, WebP이고, GIF 애니메이션은 첫 장면만 쓰입니다.

| 검사      | 우리 앱의 기준     | 이유                                                        |
| --------- | ------------------ | ----------------------------------------------------------- |
| 장수      | 한 번에 5장까지    | 장수가 늘면 토큰(비용)과 요청 크기가 함께 늘어납니다.       |
| 파일 크기 | 한 장 5MB 이하     | base64로 바꾸면 약 6.7MB가 되어 API의 10MB에 여유를 둡니다. |
| 가로세로  | 각각 8000px 이하   | API 한도                                                    |
| 형식      | 파일 내용으로 판별 | 이름만 `.png`인 글 파일이나 이름이 틀린 파일을 걸러 냅니다. |

### 정리: 중복 정의된 `run_tool_call`

`chatbot.py`에 같은 이름의 `def run_tool_call`이 441줄과 454줄에 두 번 있었습니다. 파이썬은 같은 이름의 함수가 두 번 나오면 뒤의 것으로 덮어쓰므로 앞의 것은 실행되지 않는 죽은 코드였습니다. 두 정의가 주석과 코드까지 완전히 같음을 확인하고 앞의 것을 지웠습니다. 지운 뒤 `grep -n "def run_tool_call" chatbot.py`는 한 줄(441번째 줄)만 보였고 `tool_safety_test`와 `tool_limit_test`는 이전과 같은 결과였습니다.

### 실습 1. 연습용 그림 만들기 (`scripts/make_sample_image.py`)

사진 대신 코드로 막대그림을 만듭니다. 파일 권리나 개인정보 걱정이 없고, 정답(빨강 낮음, 파랑 가장 높음, 초록 중간)을 알고 있어 결과를 확인할 수 있습니다. `PIL`(Pillow)은 Streamlit을 설치할 때 함께 설치됩니다.

```bash
python scripts/make_sample_image.py
```

```python
# 연습용 막대 그림을 만들어 images/sample_bars.png로 저장하기 (터미널 실습)

import os
from PIL import Image, ImageDraw

WIDTH = 400
HEIGHT = 300
BASE_Y = 260

os.makedirs("images", exist_ok=True)

image = Image.new("RGB", (WIDTH, HEIGHT), "white")
draw = ImageDraw.Draw(image)

# 막대 세 개: (왼쪽 x, 높이, 색)
bars = [(60, 80, "red"), (160, 200, "blue"), (260, 140, "green")]
for left, height, color in bars:
    draw.rectangle([left, BASE_Y - height, left + 80, BASE_Y], fill=color)

# 바닥선
draw.line([30, BASE_Y, 370, BASE_Y], fill="black", width=3)

image.save("images/sample_bars.png")
print("저장했어요: images/sample_bars.png", image.size)
```

```text
저장했어요: images/sample_bars.png (400, 300)
```

### 실습 2. 이미지 한 장 보내기 (`scripts/image_basic.py`)

새 함수 없이 기존 `add_message`와 `ask_claude`를 그대로 씁니다. `ask_claude`는 `messages`를 그대로 API에 넘기므로 `content`가 블록 목록이어도 동작합니다.

```bash
python -m scripts.image_basic
```

```python
# 이미지 한 장을 Claude에게 보내서 설명 받기 (터미널 실습)

import base64
import tomllib
import anthropic
from chatbot import add_message, ask_claude

IMAGE_PATH = "images/sample_bars.png"
MEDIA_TYPE = "image/png"
QUESTION = "막대가 몇 개 있고, 가장 높은 막대는 무슨 색인가요? 짧게 답해 주세요."

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

claude = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

# 1. 이미지 파일을 바이트로 읽고, 글자(base64)로 바꾸기
with open(IMAGE_PATH, "rb") as file:
    image_bytes = file.read()
image_text = base64.b64encode(image_bytes).decode("utf-8")
print(f"이미지 파일 {len(image_bytes)}바이트 -> base64 글자 {len(image_text)}개")

# 2. 이미지 블록과 글 블록을 한 메시지에 담기 (이미지가 먼저)
content = [
    {
        "type": "image",
        "source": {"type": "base64", "media_type": MEDIA_TYPE, "data": image_text},
    },
    {"type": "text", "text": QUESTION},
]
messages = []
add_message(messages, "user", content)

# 3. 기존 ask_claude 그대로 사용
try:
    text, input_tokens, output_tokens = ask_claude(claude, messages)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
    raise SystemExit(1)

print("[답변]", text)
print(f"(토큰: 입력 {input_tokens}, 출력 {output_tokens})")
```

실제 결과입니다.

```text
이미지 파일 1114바이트 -> base64 글자 1488개
[답변] 막대는 3개이고, 가장 높은 막대는 파란색입니다.
(토큰: 입력 220, 출력 29)
```

- 1114바이트가 base64 글자 1488개가 됩니다. `⌈1114 ÷ 3⌉ × 4 = 1488`입니다.
- 입력 토큰 220 중 이미지는 계산식으로 165토큰이고, 나머지 약 55토큰은 질문 글입니다. (이미지와 글을 따로 잰 값이 아니라 계산식에서 짐작한 값입니다.)

### 실습 3. 함수로 정리하기 (`chatbot.py`, `scripts/image_func_test.py`)

`chatbot.py` 맨 위에 `import base64`를 추가하고, 맨 아래에 아래를 추가했습니다. 이미지는 `(이미지 바이트, 이미지 종류)` 쌍의 목록으로 받아 한 장도 여러 장도 같은 방식으로 보냅니다.

```python
IMAGE_MEDIA_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
}


def guess_media_type(filename):
    # 파일 이름의 끝(확장자)으로 이미지 종류를 짐작합니다. 모르면 빈 글을 돌려줍니다.
    extension = os.path.splitext(filename)[1].lower()
    return IMAGE_MEDIA_TYPES.get(extension, "")


def make_image_block(image_bytes, media_type):
    # 이미지 바이트를 Claude에게 보낼 이미지 블록 하나로 만듭니다.
    image_text = base64.b64encode(image_bytes).decode("utf-8")
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": media_type, "data": image_text},
    }


def make_image_content(images, question):
    # images: (이미지 바이트, 이미지 종류) 쌍의 목록. 이미지 블록들을 먼저, 글 블록을 마지막에 둡니다.
    content = []
    for image_bytes, media_type in images:
        content.append(make_image_block(image_bytes, media_type))
    content.append({"type": "text", "text": question})
    return content


def ask_about_images(client, images, question, system_prompt=""):
    # 이미지에 대해 묻습니다. (돌려주는 값: ask_claude와 같은 (글, 입력 토큰, 출력 토큰))
    messages = []
    add_message(messages, "user", make_image_content(images, question))
    return ask_claude(client, messages, system_prompt)
```

```bash
python -m scripts.image_func_test
```

```python
# 이미지 함수를 확인하기 (터미널 실습)

import tomllib
import anthropic
from chatbot import ask_about_images, guess_media_type, make_image_content

print("[1] 파일 이름으로 이미지 종류 짐작하기")
for name in ["a.png", "B.PNG", "photo.jpg", "photo.jpeg", "x.webp", "memo.txt", "noext"]:
    print(f" {name} -> [{guess_media_type(name)}]")

with open("images/sample_bars.png", "rb") as file:
    image_bytes = file.read()

print("\n[2] 이미지 두 장 + 질문의 블록 순서")
content = make_image_content(
    [(image_bytes, "image/png"), (image_bytes, "image/png")], "비교해 주세요."
)
for block in content:
    print(" ", block["type"])
first = content[0]["source"]
print(f"첫 이미지: 종류 {first['media_type']}, 글자 {len(first['data'])}개")
print("마지막 블록 글:", content[-1]["text"])

print("\n[3] 실제로 Claude에게 묻기")
with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

claude = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

try:
    text, input_tokens, output_tokens = ask_about_images(
        claude,
        [(image_bytes, guess_media_type("sample_bars.png"))],
        "막대가 몇 개 있고, 가장 높은 막대는 무슨 색인가요? 짧게 답해 주세요.",
    )
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
    raise SystemExit(1)

print("[답변]", text)
print(f"(토큰: 입력 {input_tokens}, 출력 {output_tokens})")
```

실제 결과입니다.

```text
[1] 파일 이름으로 이미지 종류 짐작하기
 a.png -> [image/png]
 B.PNG -> [image/png]
 photo.jpg -> [image/jpeg]
 photo.jpeg -> [image/jpeg]
 x.webp -> [image/webp]
 memo.txt -> []
 noext -> []

[2] 이미지 두 장 + 질문의 블록 순서
  image
  image
  text
첫 이미지: 종류 image/png, 글자 1488개
마지막 블록 글: 비교해 주세요.

[3] 실제로 Claude에게 묻기
[답변] 막대는 3개이고, 가장 높은 막대는 파란색입니다.
(토큰: 입력 220, 출력 29)
```

- 대문자 확장자도 인식되고, 모르는 확장자는 빈 글입니다.
- 블록 순서는 이미지, 이미지, 글입니다.
- 함수로 정리해도 답과 토큰이 실습 2와 같습니다.

### 실습 4. Streamlit 화면에서 이미지 올리기 (`streamlit_app.py`)

기존 화면은 건드리지 않고, 다른 모드처럼 `if mode == "...":` 블록이 `st.stop()`으로 끝나는 패턴으로 새 모드를 추가했습니다. 이미지는 개인정보가 있을 수 있고 DB 설계(글 저장)와 맞지 않아서 대화 기록에 **저장하지 않고** 그 화면에서 한 번 쓰고 끝냅니다.

1. `from chatbot import (...)` 목록에 `ask_about_images,`(`analyze_review,` 아래)와 `guess_media_type,`(`generate_screen,` 아래)를 추가했습니다.
2. 화면 목록을 `mode = st.radio("화면", ["대화", "후기 분석", "화면 구성", "도구 사용", "이미지 질문"])`로 바꿨습니다.
3. "도구 사용" 블록 아래, `# 지난 대화를 먼저 그립니다.` 위에 아래 블록을 추가했습니다. (이 첫 버전은 실습 5에서 검사 기능이 들어간 버전으로 교체됩니다.)

```python
# 이미지 질문: 올린 이미지를 Claude가 보고 질문에 답합니다. (이미지는 저장하지 않습니다.)
if mode == "이미지 질문":
    st.subheader("이미지 질문")
    st.caption("그림이나 사진을 올리고 질문하면 Claude가 이미지를 보고 답합니다. 올린 이미지는 저장하지 않아요.")

    uploaded_files = st.file_uploader(
        "이미지를 올리세요 (여러 장 가능)",
        type=["png", "jpg", "jpeg", "gif", "webp"],
        accept_multiple_files=True,
    )

    for uploaded in uploaded_files:
        st.image(uploaded, caption=uploaded.name, width=200)

    image_question = st.text_area("이미지에 대해 무엇이 궁금하세요?", height=100)

    if st.button("이미지에 대해 물어보기"):
        if len(uploaded_files) == 0:
            st.warning("이미지를 먼저 올려 주세요.")
        elif image_question.strip() == "":
            st.warning("질문이 비어 있어요.")
        else:
            images = []
            for uploaded in uploaded_files:
                images.append((uploaded.getvalue(), guess_media_type(uploaded.name)))

            try:
                with st.spinner("이미지를 보는 중이에요..."):
                    text, in_tokens, out_tokens = ask_about_images(
                        client, images, image_question.strip()
                    )
            except anthropic.APIError as e:
                st.error(f"Claude 호출 중 오류가 났어요: {e}")
            else:
                st.write("**답**")
                st.write(text)
                st.caption(f"이미지 {len(images)}장, 입력 {in_tokens} Token, 출력 {out_tokens} Token")

    st.stop()
```

```bash
streamlit run streamlit_app.py
```

확인 항목입니다. (화면 결과는 이 README에 기록하지 않았습니다.)

| 해 볼 것                                             | 기대                                                    |
| ---------------------------------------------------- | ------------------------------------------------------- |
| 아무것도 올리지 않고 [이미지에 대해 물어보기]        | "이미지를 먼저 올려 주세요." 경고                       |
| `images/sample_bars.png`를 올림                      | 미리보기와 파일 이름 표시                               |
| 이미지는 올렸지만 질문이 비어 있음                   | "질문이 비어 있어요." 경고                              |
| `막대가 몇 개 있고, 가장 높은 막대는 무슨 색인가요?` | 3개, 파란색 취지의 답과 `이미지 1장, 입력 약 220 Token` |
| 같은 이미지를 두 장 올리고 질문                      | `이미지 2장` 표시, 입력 토큰이 한 장일 때보다 늘어남    |
| 다른 모드(`대화` 등)                                 | 이전과 같이 동작                                        |

### 실습 5. 보내기 전 검사와 오류 안내 (`chatbot.py`, `streamlit_app.py`, `scripts/image_check_test.py`)

`chatbot.py` 맨 위에 `import io`와 `from PIL import Image`를 추가하고, 맨 아래에 아래를 추가했습니다. 이미지 종류는 확장자가 아니라 파일 내용으로 알아냅니다. `PIL`은 `requirements.txt`에 직접 적혀 있지 않지만 Streamlit이 필요로 하는 라이브러리(`pip show streamlit`의 `Requires`에 `pillow`)라서 Streamlit과 함께 설치됩니다.

```python
MAX_IMAGES = 5
MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_IMAGE_SIDE = 8000
PIL_MEDIA_TYPES = {
    "PNG": "image/png",
    "JPEG": "image/jpeg",
    "GIF": "image/gif",
    "WEBP": "image/webp",
}


def check_images(files, max_count=MAX_IMAGES, max_bytes=MAX_IMAGE_BYTES):
    # files: (파일 이름, 바이트) 쌍의 목록.
    # 돌려주는 값: (보낼 이미지 목록, 문제 안내 목록). 이미지 종류는 확장자가 아니라 파일 내용으로 알아냅니다.
    images = []
    problems = []

    if len(files) > max_count:
        problems.append(f"이미지는 한 번에 {max_count}장까지만 보낼 수 있어요. (지금 {len(files)}장)")
        return images, problems

    for name, image_bytes in files:
        if len(image_bytes) > max_bytes:
            size_mb = len(image_bytes) / (1024 * 1024)
            limit_mb = max_bytes / (1024 * 1024)
            problems.append(f"{name}: 파일이 너무 커요. ({size_mb:.1f}MB, 최대 {limit_mb:.0f}MB)")
            continue

        try:
            with Image.open(io.BytesIO(image_bytes)) as picture:
                image_format = picture.format
                width, height = picture.size
                picture.verify()
        except (OSError, Image.DecompressionBombError):
            problems.append(f"{name}: 이미지 파일로 읽을 수 없어요.")
            continue

        media_type = PIL_MEDIA_TYPES.get(image_format, "")
        if media_type == "":
            problems.append(f"{name}: 지원하지 않는 형식이에요. ({image_format})")
            continue

        if width > MAX_IMAGE_SIDE or height > MAX_IMAGE_SIDE:
            problems.append(f"{name}: 이미지가 너무 커요. ({width}x{height}, 가로세로 각각 {MAX_IMAGE_SIDE}px 이하)")
            continue

        images.append((image_bytes, media_type))

    return images, problems


def describe_api_error(error):
    # Claude API 오류를 사용자에게 보여 줄 안내 글로 바꿉니다.
    if isinstance(error, anthropic.AuthenticationError):
        return "키가 올바르지 않아요. secrets.toml의 키를 확인해 주세요."
    if isinstance(error, anthropic.NotFoundError):
        return "모델 이름을 찾을 수 없어요. 모델 이름을 확인해 주세요."
    if isinstance(error, anthropic.BadRequestError):
        return f"요청이 잘못되었거나 사용 한도에 도달했어요. ({error.message})"
    if isinstance(error, anthropic.APIConnectionError):
        return "서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요."
    if isinstance(error, anthropic.APIStatusError):
        return f"API 오류가 발생했어요. 상태 코드: {error.status_code}"
    return f"알 수 없는 오류가 났어요: {error}"
```

```bash
python -m scripts.image_check_test
```

```python
# 이미지 검사 함수를 확인하기 (터미널 실습, Claude는 부르지 않습니다)

import io
import anthropic
import httpx
from PIL import Image
from chatbot import MAX_IMAGE_BYTES, check_images, describe_api_error


def make_bytes(image_format, size=(40, 30)):
    # 연습용 이미지를 메모리에서 만들어 바이트로 돌려줍니다.
    buffer = io.BytesIO()
    Image.new("RGB", size, "blue").save(buffer, format=image_format)
    return buffer.getvalue()


print("[1] 정상 이미지")
files = [("a.png", make_bytes("PNG")), ("b.jpg", make_bytes("JPEG"))]
images, problems = check_images(files)
print(f" 보낼 이미지 {len(images)}장:", [t for _, t in images], "/ 문제", problems)

print("\n[2] 확장자는 .png인데 실제로는 JPEG")
images, problems = check_images([("fake.png", make_bytes("JPEG"))])
print(" 종류:", [t for _, t in images], "/ 문제", problems)

print("\n[3] 이미지가 아닌 파일")
images, problems = check_images([("memo.png", b"hello")])
print(f" 이미지 {len(images)}장 / 문제", problems)

print("\n[4] 지원하지 않는 형식 (BMP)")
images, problems = check_images([("c.bmp", make_bytes("BMP"))])
print(f" 이미지 {len(images)}장 / 문제", problems)

print("\n[5] 파일이 너무 큼")
images, problems = check_images([("big.png", b"x" * (MAX_IMAGE_BYTES + 1))])
print(f" 이미지 {len(images)}장 / 문제", problems)

print("\n[6] 가로가 너무 긺 (8001x1)")
images, problems = check_images([("wide.png", make_bytes("PNG", (8001, 1)))])
print(f" 이미지 {len(images)}장 / 문제", problems)

print("\n[7] 너무 많은 장수 (6장)")
images, problems = check_images([(f"{n}.png", make_bytes("PNG")) for n in range(6)])
print(f" 이미지 {len(images)}장 / 문제", problems)

print("\n[8] 정상 1장 + 문제 1장 섞임")
images, problems = check_images([("ok.png", make_bytes("PNG")), ("bad.png", b"hello")])
print(f" 이미지 {len(images)}장 / 문제", problems)

print("\n[9] 오류 안내")
conn = anthropic.APIConnectionError(request=httpx.Request("GET", "http://x"))
print(" 연결:", describe_api_error(conn))
print(" 기타:", describe_api_error(ValueError("테스트")))

print("\n[10] 실제 연습용 그림 파일")
with open("images/sample_bars.png", "rb") as file:
    real_bytes = file.read()
images, problems = check_images([("sample_bars.png", real_bytes)])
print(f" 이미지 {len(images)}장:", [t for _, t in images], "/ 문제", problems)
```

실제 결과입니다.

```text
[1] 정상 이미지
 보낼 이미지 2장: ['image/png', 'image/jpeg'] / 문제 []

[2] 확장자는 .png인데 실제로는 JPEG
 종류: ['image/jpeg'] / 문제 []

[3] 이미지가 아닌 파일
 이미지 0장 / 문제 ['memo.png: 이미지 파일로 읽을 수 없어요.']

[4] 지원하지 않는 형식 (BMP)
 이미지 0장 / 문제 ['c.bmp: 지원하지 않는 형식이에요. (BMP)']

[5] 파일이 너무 큼
 이미지 0장 / 문제 ['big.png: 파일이 너무 커요. (5.0MB, 최대 5MB)']

[6] 가로가 너무 긺 (8001x1)
 이미지 0장 / 문제 ['wide.png: 이미지가 너무 커요. (8001x1, 가로세로 각각 8000px 이하)']

[7] 너무 많은 장수 (6장)
 이미지 0장 / 문제 ['이미지는 한 번에 5장까지만 보낼 수 있어요. (지금 6장)']

[8] 정상 1장 + 문제 1장 섞임
 이미지 1장 / 문제 ['bad.png: 이미지 파일로 읽을 수 없어요.']

[9] 오류 안내
 연결: 서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요.
 기타: 알 수 없는 오류가 났어요: 테스트

[10] 실제 연습용 그림 파일
 이미지 1장: ['image/png'] / 문제 []
```

- [2]처럼 이름과 실제 형식이 달라도 내용 기준으로 올바른 종류가 나옵니다.
- [5]의 "5.0MB, 최대 5MB"는 5MB를 바이트 하나 넘긴 경우라 같아 보입니다.
- [8]에서 정상 파일은 남고 문제 파일만 안내됩니다. 화면은 문제가 하나라도 있으면 Claude를 부르지 않습니다.

`streamlit_app.py`는 이렇게 고쳤습니다.

1. `from chatbot import (...)`에서 `guess_media_type,`를 지우고, `check_images,`(`calculate_cost,` 아래), `describe_api_error,`(`db_save_message,` 아래), `MAX_IMAGE_BYTES,`와 `MAX_IMAGES,`(`personas,` 위)를 추가했습니다.
2. 이미지 질문 블록을 아래로 교체했습니다.

```python
# 이미지 질문: 올린 이미지를 Claude가 보고 질문에 답합니다. (이미지는 저장하지 않습니다.)
if mode == "이미지 질문":
    st.subheader("이미지 질문")
    st.caption("그림이나 사진을 올리고 질문하면 Claude가 이미지를 보고 답합니다. 올린 이미지는 저장하지 않아요.")
    st.caption(
        f"한 번에 {MAX_IMAGES}장까지, 한 장에 {MAX_IMAGE_BYTES // (1024 * 1024)}MB까지 올릴 수 있어요. "
        "(PNG, JPEG, GIF, WebP)"
    )

    uploaded_files = st.file_uploader(
        "이미지를 올리세요 (여러 장 가능)",
        type=["png", "jpg", "jpeg", "gif", "webp"],
        accept_multiple_files=True,
    )

    for uploaded in uploaded_files:
        st.image(uploaded, caption=uploaded.name, width=200)

    image_question = st.text_area("이미지에 대해 무엇이 궁금하세요?", height=100)

    if st.button("이미지에 대해 물어보기"):
        if len(uploaded_files) == 0:
            st.warning("이미지를 먼저 올려 주세요.")
        elif image_question.strip() == "":
            st.warning("질문이 비어 있어요.")
        else:
            files = []
            for uploaded in uploaded_files:
                files.append((uploaded.name, uploaded.getvalue()))

            images, problems = check_images(files)

            if len(problems) > 0:
                for problem in problems:
                    st.warning(problem)
                st.info("문제를 해결하고 다시 시도해 주세요. 방금 질문은 보내지 않았어요.")
            else:
                try:
                    with st.spinner("이미지를 보는 중이에요..."):
                        text, in_tokens, out_tokens = ask_about_images(
                            client, images, image_question.strip()
                        )
                except anthropic.APIError as e:
                    st.error(describe_api_error(e))
                else:
                    st.write("**답**")
                    st.write(text)
                    st.caption(f"이미지 {len(images)}장, 입력 {in_tokens} Token, 출력 {out_tokens} Token")

    st.stop()
```

화면 확인 항목입니다. (화면 결과는 이 README에 기록하지 않았습니다.) 시험용 파일(`images/fake.jpg`는 이름만 `.jpg`인 PNG, `images/memo.png`는 글 파일, `images/big.png`는 6MB 가짜 파일)은 시험 후 지웠습니다.

| 해 볼 것                                   | 기대                                                    |
| ------------------------------------------ | ------------------------------------------------------- |
| `fake.jpg` 올리고 질문                     | 정상 동작. 이름이 아니라 내용으로 PNG임을 알아냄        |
| `memo.png` 올리고 질문                     | "이미지 파일로 읽을 수 없어요." 경고. 토큰 표시 없음    |
| `big.png` 올리고 질문                      | "파일이 너무 커요. (6.0MB, 최대 5MB)" 경고              |
| `sample_bars.png`와 `memo.png`를 함께 올림 | `memo.png` 경고만 나오고 Claude는 부르지 않음           |
| 이미지 6장을 한꺼번에 올림                 | "이미지는 한 번에 5장까지만 보낼 수 있어요. (지금 6장)" |

### 질문과 답변

이번 브랜치에서는 별도 질문이 없었습니다. 선택 과목인 39를 진행할지(진행함)와 `run_tool_call` 중복 정의를 지금 정리할지(정리함)를 정한 것이 이번 브랜치의 결정이었습니다.

### 자주 발생하는 오류

| 증상                                                                  | 원인과 해결                                                                                                                 |
| --------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `FileNotFoundError: ... images/sample_bars.png`                       | 그림 만들기(`scripts/make_sample_image.py`)를 먼저 실행하고 프로젝트 최상위 폴더에서 실행합니다.                            |
| `Claude 호출 중 오류 ... media type ...`                              | `media_type`이 실제 파일 형식과 다릅니다. 이름이 아니라 내용으로 판별하는 `check_images`를 쓰면 막을 수 있습니다.           |
| `NameError: name 'base64' is not defined`                             | `chatbot.py` 맨 위에 `import base64`를 추가하지 않았습니다.                                                                 |
| `NameError: name 'io' is not defined` / `name 'Image' is not defined` | `chatbot.py` 맨 위에 `import io`와 `from PIL import Image`를 추가하지 않았습니다.                                           |
| `ModuleNotFoundError: No module named 'PIL'`                          | Pillow가 없습니다. `pip install pillow`를 실행합니다. (Streamlit과 함께 설치되는 것이 보통입니다.)                          |
| `ImportError: cannot import name 'check_images'`                      | `chatbot.py` 맨 아래 붙여넣기를 저장했는지, `streamlit_app.py`의 import 수정을 했는지 확인합니다.                           |
| 화면 목록에 `이미지 질문`이 없음                                      | `streamlit_app.py`의 `st.radio` 목록 수정을 저장했는지, 브라우저를 새로고침했는지 확인합니다. (로그인이 풀리니 다시 로그인) |
| 이미지가 너무 크다는 API 오류                                         | 우리 제한(5MB, 8000px, 5장)보다 API 한도가 더 느슨합니다. 제한을 넘기지 않았는데 오류가 나면 오류 문장을 확인합니다.        |

### 확인 문제

1. 이미지를 보낼 때 base64로 바꾸는 이유는 무엇인가요?
<details><summary>정답</summary>요청은 글자(JSON)로만 보낼 수 있는데 이미지는 바이트 덩어리라서, 바이트를 알파벳과 숫자로 된 글자로 바꿔 보내기 위해서입니다. 크기는 약 1.33배가 됩니다.</details>

2. 이미지 블록과 글 블록을 한 메시지에 담을 때 순서는 어떻게 하는 것이 좋은가요?
<details><summary>정답</summary>이미지 블록을 먼저, 글 블록을 마지막에 둡니다. 문서가 이 구조를 권장합니다.</details>

3. 400×300 이미지는 몇 토큰인가요? 계산식과 함께 설명해 보세요.
<details><summary>정답</summary>가로÷28 올림 × 세로÷28 올림입니다. 15 × 11 = 165토큰입니다.</details>

4. 이미지 종류를 확장자가 아니라 파일 내용으로 판별하는 이유는 무엇인가요?
<details><summary>정답</summary>확장자는 이름일 뿐이라 글 파일 이름을 `.png`로 바꾸거나 PNG를 `.jpg`로 저장해도 이름은 바뀌지 않기 때문입니다. 파일 내용을 Pillow로 열어 형식을 알아내면 올바른 `media_type`을 보낼 수 있고, 이미지가 아닌 파일은 보내기 전에 걸러 낼 수 있습니다.</details>

5. 문제가 있는 이미지가 하나라도 있으면 Claude를 부르지 않는 이유는 무엇인가요?
<details><summary>정답</summary>문제가 있는 요청을 보내면 API 오류가 나거나, 정상 이미지에 대한 비용만 들고 사용자가 원하지 않은 답이 올 수 있기 때문입니다. 비용이 들기 전에 문제를 알려 주는 것이 더 안전합니다.</details>

6. 올린 이미지를 대화 기록(DB)에 저장하지 않은 이유는 무엇인가요?
<details><summary>정답</summary>이미지에 개인정보가 들어 있을 수 있고, 기존 DB 설계는 글을 저장하도록 만들어져 있기 때문입니다. 이미지는 그 화면에서 한 번 쓰고 끝냅니다.</details>

### 핵심 정리

- 이미지는 바이트를 base64 글자로 바꿔 `content`의 **이미지 블록**으로 보냅니다. 글 블록은 이미지 뒤에 둡니다.
- `ask_claude`는 `messages`를 그대로 넘기므로 `content`가 블록 목록이어도 동작합니다. `ask_about_images`로 여러 장도 보냅니다.
- 이미지 토큰은 가로÷28(올림) × 세로÷28(올림)입니다. 400×300은 165토큰입니다.
- 보내기 전에 장수(5장), 크기(5MB), 가로세로(8000px), 형식을 검사합니다. 형식은 파일 내용(Pillow)으로 판별합니다.
- 문제가 하나라도 있으면 Claude를 부르지 않고 안내만 보여 줍니다. API 오류는 `describe_api_error`로 읽기 쉽게 바꿉니다.
- 이미지는 저장하지 않고, 화면은 기존 모드 패턴(`if mode == ...` + `st.stop()`)으로 추가했습니다.
- `run_tool_call` 중복 정의를 정리했습니다.

참고: [Claude Vision 문서](https://platform.claude.com/docs/en/build-with-claude/vision)
