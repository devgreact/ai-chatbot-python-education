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