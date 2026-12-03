# 글을 임베딩(숫자 묶음)으로 바꿔 보기 (터미널 실습)

import tomllib
from google import genai
from google.genai import errors, types

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = genai.Client(api_key=secrets["GEMINI_API_KEY"])

texts = [
    "상품을 받은 날부터 14일 안에 환불을 신청할 수 있습니다.",
    "배송비는 3,000원이며, 30,000원 이상 구매하면 무료입니다.",
]

try:
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=768,
        ),
    )
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
else:
    vectors = [item.values for item in result.embeddings]

    print("글 개수:", len(texts))
    print("숫자 묶음 개수:", len(vectors))
    print("숫자 묶음 하나의 길이:", len(vectors[0]))
    print("첫 글의 처음 5개 숫자:", [round(x, 4) for x in vectors[0][:5]])
    print("둘째 글의 처음 5개 숫자:", [round(x, 4) for x in vectors[1][:5]])