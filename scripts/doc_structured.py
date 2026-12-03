# 문서 기반 답변을 구조화 출력으로 받기 (터미널 실습)

import getpass
import tomllib
import anthropic
from google.genai import errors
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from postgrest.exceptions import APIError
from pydantic import BaseModel, Field
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
    embed_texts,
    search_chunks,
)

QUESTIONS = [
    "교환은 어떤 경우에 되나요?",
    "제주도는 배송비가 얼마인가요?",
    "주차장은 있나요?",
    "택배사는 어디인가요?",
    "우수 등급은 어떻게 유지하나요?",
]

INSTRUCTION = """당신은 초록상점 안내 도우미입니다. 아래 [참고 자료]에 있는 내용만으로 질문에 답합니다.
규칙:
1. 참고 자료에 답이 있으면 found를 true로 하고, 답에 쓴 자료의 번호를 used에 넣습니다.
2. 참고 자료에 답이 없으면 found를 false로 하고, used는 빈 목록으로 두고, answer에는 "자료에 없어서 알 수 없어요."라고만 씁니다.
3. 질문에 묻지 않은 내용은 덧붙이지 않습니다.
4. 짧고 친절하게 답합니다.

[참고 자료]
"""


class DocAnswer(BaseModel):
    """문서를 근거로 한 답변"""

    answer: str = Field(description="사용자에게 보여 줄 답변. 참고 자료에 있는 내용만 사용한다.")
    found: bool = Field(description="참고 자료에 질문의 답이 있으면 true, 없으면 false")
    used: list[int] = Field(description="답에 근거로 쓴 참고 자료 번호들. found가 false이면 빈 목록")


def build_numbered_reference(rows):
    # 찾은 조각에 [1], [2], ... 번호를 붙여 참고 자료 글 하나로 합칩니다.
    parts = []
    for number, row in enumerate(rows, start=1):
        parts.append(f"[{number}]\n{row['content']}")
    return "\n\n".join(parts)


def ask_with_documents(doc_llm, question, rows):
    # 돌려주는 값: (DocAnswer 또는 None, 입력 토큰, 출력 토큰, 안내 글)
    system_prompt = INSTRUCTION + build_numbered_reference(rows)
    result = doc_llm.invoke(
        [SystemMessage(content=system_prompt), HumanMessage(content=question)]
    )

    usage = result["raw"].usage_metadata
    in_tokens = usage["input_tokens"]
    out_tokens = usage["output_tokens"]

    if result["parsing_error"] is not None:
        return None, in_tokens, out_tokens, f"양식에 맞지 않는 답이 왔어요: {result['parsing_error']}"

    return result["parsed"], in_tokens, out_tokens, ""


with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)
doc_llm = llm.with_structured_output(DocAnswer, include_raw=True)

# 1. 질문 전부를 한 번에 임베딩
try:
    question_vectors = embed_texts(gemini, QUESTIONS, "RETRIEVAL_QUERY")
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
    raise SystemExit(1)

# 2. 로그인
email = input("이메일: ").strip()
password = getpass.getpass("비밀번호: ")

try:
    auth_sign_in(supabase, email, password)
except AuthError as e:
    print("로그인에 실패했어요:", e)
    raise SystemExit(1)

# 3. 질문마다 검색 -> 구조화 답변
try:
    for question, vector in zip(QUESTIONS, question_vectors):
        rows = search_chunks(supabase, vector)
        doc_answer, in_tokens, out_tokens, message = ask_with_documents(doc_llm, question, rows)

        numbering = ", ".join(
            f"[{number}] {row['source']} #{row['chunk']}"
            for number, row in enumerate(rows, start=1)
        )
        print(f"\n질문: {question}")
        print(f"[번호 붙인 조각] {numbering}")
        if doc_answer is None:
            print("[오류]", message)
        else:
            print(f"found={doc_answer.found}, used={doc_answer.used}")
            print(f"[답변] {doc_answer.answer}")
        print(f"(토큰: 입력 {in_tokens}, 출력 {out_tokens})")
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)