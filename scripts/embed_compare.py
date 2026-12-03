# 두 글이 얼마나 가까운지 숫자로 재 보기 (터미널 실습)

import math
import tomllib
from google import genai
from google.genai import errors, types

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = genai.Client(api_key=secrets["GEMINI_API_KEY"])


def embed(texts, task_type):
    # 글 목록을 숫자 묶음 목록으로 바꿉니다.
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=768,
        ),
    )
    return [item.values for item in result.embeddings]


def cosine_similarity(a, b):
    # 두 숫자 묶음이 같은 방향을 가리키는 정도 (1에 가까울수록 비슷합니다)
    dot = 0
    length_a = 0
    length_b = 0
    for x, y in zip(a, b):
        dot = dot + x * y
        length_a = length_a + x * x
        length_b = length_b + y * y
    return dot / (math.sqrt(length_a) * math.sqrt(length_b))


print("[1] 작은 숫자로 연습 (Gemini 호출 없음)")
print("같은 방향:", cosine_similarity([1, 0], [1, 0]))
print("직각(관계 없음):", cosine_similarity([1, 0], [0, 1]))
print("방향은 같고 길이만 2배:", cosine_similarity([1, 0], [2, 0]))

documents = [
    "상품을 받은 날부터 14일 안에 환불을 신청할 수 있습니다.",
    "배송비는 3,000원이며, 30,000원 이상 구매하면 무료입니다.",
    "상품이 불량이면 받은 날부터 30일 안에 교환할 수 있습니다.",
    "적립금은 적립 후 1년이 지나면 사라집니다.",
    "고객센터는 평일 오전 10시부터 오후 5시까지 운영합니다.",
]

# (질문, 정답인 문서 번호) 질문은 문서와 같은 단어를 일부러 피했습니다.
questions = [
    ("환불은 며칠 안에 신청해야 하나요?", 0),
    ("택배비는 얼마예요?", 1),
    ("물건이 망가져서 왔는데 바꿀 수 있나요?", 2),
    ("포인트는 언제 없어져요?", 3),
    ("상담원은 몇 시까지 통화할 수 있어요?", 4),
]

try:
    document_vectors = embed(documents, "RETRIEVAL_DOCUMENT")
    question_vectors = embed([q for q, answer in questions], "RETRIEVAL_QUERY")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
else:
    print("\n[2] 질문과 가장 가까운 문서 찾기")
    correct_count = 0

    for number, (question, answer_index) in enumerate(questions):
        scores = []
        for document_vector in document_vectors:
            scores.append(cosine_similarity(question_vectors[number], document_vector))

        best_index = 0
        for index, score in enumerate(scores):
            if score > scores[best_index]:
                best_index = index

        if best_index == answer_index:
            mark = "정답"
            correct_count = correct_count + 1
        else:
            mark = "오답"

        print(f"\n질문: {question}")
        print(f"  점수: {[round(s, 3) for s in scores]}")
        print(f"  1등: {best_index}번 문서 ({documents[best_index][:15]}...) -> {mark}")

    print(f"\n결과: {len(questions)}개 중 {correct_count}개 정답")