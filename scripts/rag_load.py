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