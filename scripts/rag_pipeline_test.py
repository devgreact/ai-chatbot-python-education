# 문서 로드와 분할 함수 테스트 (터미널 실습)

from chatbot import load_text_folder, split_documents

docs = load_text_folder("docs")
print(f"[로드] 문서 {len(docs)}개")
for doc in docs:
    print(f" - {doc.metadata['source']}: {len(doc.page_content)}글자")

chunks = split_documents(docs, chunk_size=150, chunk_overlap=30)
print(f"\n[분할] 조각 {len(chunks)}개 (최대 150글자, 겹침 30글자)")
for chunk in chunks:
    print(f" - {chunk.metadata['source']} #{chunk.metadata['chunk']} ({len(chunk.page_content)}글자)")

print("\n[첫 조각의 글과 꼬리표]")
print(chunks[0].page_content)
print(chunks[0].metadata)

print("\n[기본값으로 나누기: 300글자, 겹침 50글자]")
default_chunks = split_documents(docs)
print("조각 수:", len(default_chunks))

print("\n[없는 폴더]")
try:
    load_text_folder("no_such_folder")
except FileNotFoundError:
    print("폴더를 찾을 수 없어요. 폴더 이름을 확인해 주세요.")