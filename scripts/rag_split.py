# 문서 나누기: 단순 자르기 vs RecursiveCharacterTextSplitter (터미널 실습)

from langchain_text_splitters import RecursiveCharacterTextSplitter

with open("docs/shop_guide.txt", "r", encoding="utf-8") as file:
    text = file.read().strip()

# 1. 단순히 100글자씩 자르기
print("[1] 100글자씩 단순하게 자르기")
simple_chunks = []
for start in range(0, len(text), 100):
    simple_chunks.append(text[start:start + 100])

print("조각 수:", len(simple_chunks))
for number, chunk in enumerate(simple_chunks[:3], start=1):
    print(f"--- {number}번 조각 ---")
    print(chunk)

# 2. 문단과 문장을 살려서 자르기
print("\n[2] RecursiveCharacterTextSplitter로 자르기 (최대 150글자)")
splitter = RecursiveCharacterTextSplitter(chunk_size=150, chunk_overlap=0)
chunks = splitter.split_text(text)

print("조각 수:", len(chunks))
for number, chunk in enumerate(chunks, start=1):
    print(f"--- {number}번 조각 ({len(chunk)}글자) ---")
    print(chunk)