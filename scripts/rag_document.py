# Document: 글 + 출처 꼬리표 (터미널 실습)

from langchain_core.documents import Document

# 1. Document 하나 만들어 보기
doc = Document(
    page_content="상품을 받은 날부터 14일 안에 환불을 신청할 수 있습니다.",
    metadata={"source": "docs/shop_guide.txt", "section": "환불 규정"},
)
print("[Document 하나]")
print("글:", doc.page_content)
print("꼬리표:", doc.metadata)

# 2. 파일을 읽어서 문단마다 Document 만들기
with open("docs/shop_guide.txt", "r", encoding="utf-8") as file:
    text = file.read().strip()

docs = []
for number, paragraph in enumerate(text.split("\n\n"), start=1):
    docs.append(
        Document(
            page_content=paragraph,
            metadata={"source": "docs/shop_guide.txt", "paragraph": number},
        )
    )

print(f"\n[문단마다 Document: 총 {len(docs)}개]")
for d in docs:
    print(d.metadata, "->", len(d.page_content), "글자")

print("\n[3번 Document의 글]")
print(docs[2].page_content)