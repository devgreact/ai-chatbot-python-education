# 번호를 출처로 바꾸는 함수를 가짜 데이터로 확인하기 (터미널 실습)

from types import SimpleNamespace
from chatbot import format_sources, pick_source_rows

rows = [
    {"source": "docs/shop_guide.txt", "chunk": 3, "content": "교환 안내"},
    {"source": "docs/shop_guide.txt", "chunk": 1, "content": "환불 규정"},
    {"source": "docs/membership.txt", "chunk": 2, "content": "등급 혜택"},
]

cases = [
    ("정상: 1번만 사용", SimpleNamespace(found=True, used=[1])),
    ("순서 유지: 3번, 1번", SimpleNamespace(found=True, used=[3, 1])),
    ("중복 제거: 2번 두 번", SimpleNamespace(found=True, used=[2, 2])),
    ("범위 밖 번호 버림: 0, 4, 2", SimpleNamespace(found=True, used=[0, 4, 2])),
    ("found가 False면 없음", SimpleNamespace(found=False, used=[1])),
    ("번호가 비어 있으면 없음", SimpleNamespace(found=True, used=[])),
]

for title, doc_answer in cases:
    picked = pick_source_rows(doc_answer, rows)
    text = format_sources(picked)
    print(f"{title}: [{text}]")