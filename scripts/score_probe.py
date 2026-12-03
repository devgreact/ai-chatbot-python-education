# 질문 종류별 검색 점수 비교하기 (터미널 실습, Claude는 부르지 않습니다)

import getpass
import tomllib
from google.genai import errors
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
    embed_texts,
    search_chunks,
)

GROUPS = [
    (
        "답 있음",
        [
            "환불은 며칠 안에 되나요?",
            "배송은 얼마나 걸려요?",
            "멤버십에 어떻게 가입하나요?",
            "등급이 올라가면 어떤 혜택이 있나요?",
            "고객센터는 몇 시까지 운영하나요?",
            "교환은 어떤 경우에 되나요?",
            "제주도는 배송비가 얼마인가요?",
            "우수 등급은 어떻게 유지하나요?",
        ],
    ),
    (
        "없음(가게 관련)",
        [
            "주차장은 있나요?",
            "택배사는 어디인가요?",
            "선물 포장도 해 주나요?",
            "매장 위치가 어디인가요?",
        ],
    ),
    (
        "없음(무관)",
        [
            "오늘 서울 날씨는 어때요?",
            "파이썬에서 리스트를 만드는 방법을 알려 주세요.",
            "점심 메뉴 추천해 주세요.",
        ],
    ),
]

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

# 1. 질문과 종류 이름을 한 줄로 펴기
questions = []
labels = []
for label, items in GROUPS:
    for item in items:
        questions.append(item)
        labels.append(label)

# 2. 질문 전부를 한 번에 임베딩
try:
    vectors = embed_texts(gemini, questions, "RETRIEVAL_QUERY")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
    raise SystemExit(1)

# 3. 로그인
email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

# 4. 질문마다 1등, 2등 점수 재기
scores = {}
try:
    for label, question, vector in zip(labels, questions, vectors):
        rows = search_chunks(supabase, vector, 2)
        top = rows[0]["similarity"]
        gap = top - rows[1]["similarity"]
        if label not in scores:
            scores[label] = []
        scores[label].append(top)
        print(f"{label:<10} 1등 {top:.3f}  격차 {gap:.3f}  {question}")
except APIError as e:
    print("검색하지 못했어요:", e.message)

# 5. 종류별 요약
print()
for label, values in scores.items():
    print(f"{label:<10} 1등 점수 범위: {min(values):.3f} ~ {max(values):.3f}")

auth_sign_out(supabase)