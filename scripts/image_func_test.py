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