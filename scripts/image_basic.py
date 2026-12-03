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