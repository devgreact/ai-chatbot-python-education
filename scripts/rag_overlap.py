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