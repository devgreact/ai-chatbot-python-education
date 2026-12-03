# RAG 그래프의 "건너뜀"을 갈림길(조건부 화살표)로 바꾸기 (노드 4개, 갈림길 3곳)
# 실행: python -m scripts.graph_rag_branch

import getpass
import tomllib
from typing import Any, Literal, TypedDict

import anthropic
from google.genai import errors
from langchain_anthropic import ChatAnthropic
from langgraph.graph import END, START, StateGraph
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (
    MIN_TOP_SIMILARITY,
    MSG_ERROR,
    MSG_LOW_SCORE,
    MSG_NO_DATA,
    RAG_TOP_K,
    ask_with_documents,
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
    embed_texts,
    format_sources,
    make_doc_llm,
    make_rag_result,
    pick_source_rows,
    search_chunks,
)

QUESTIONS = [
    "교환은 어떤 경우에 되나요?",
    "제주도는 배송비가 얼마인가요?",
    "주차장은 있나요?",
    "오늘 서울 날씨는 어때요?",
]


class State(TypedDict):
    question: str      # 사용자 질문
    rows: list         # 검색된 조각들
    doc_answer: Any    # Claude가 만든 구조화 답변 (없으면 None)
    in_tokens: int     # 입력 토큰
    out_tokens: int    # 출력 토큰
    result: Any        # 최종 결과 딕셔너리 (아직 없으면 None)


def build_rag_graph_routed(gemini, supabase, doc_llm, top_k=RAG_TOP_K):
    # 노드는 자기 일만 하고, 결과가 정해졌는지는 갈림길(라우팅 함수)이 보고 길을 정합니다.

    def search(state):
        query_vector = embed_texts(gemini, [state["question"]], "RETRIEVAL_QUERY")[0]
        rows = search_chunks(supabase, query_vector, top_k)
        print(f" [노드 search] 찾은 조각: {len(rows)}개")
        if not rows:
            return {"rows": rows, "result": make_rag_result(MSG_NO_DATA, [], "no_data")}
        return {"rows": rows}

    def check_score(state):
        top = state["rows"][0]["similarity"]
        print(f" [노드 check_score] 1등 점수: {top:.3f}")
        if top < MIN_TOP_SIMILARITY:
            return {"result": make_rag_result(MSG_LOW_SCORE, [], "low_score")}
        return {}

    def answer(state):
        doc_answer, in_tokens, out_tokens, message = ask_with_documents(
            doc_llm, state["question"], state["rows"]
        )
        print(" [노드 answer] Claude 호출 완료")
        if doc_answer is None:
            return {"result": make_rag_result(MSG_ERROR, [], "error", in_tokens, out_tokens)}
        if not doc_answer.found:
            return {
                "result": make_rag_result(doc_answer.answer, [], "not_found", in_tokens, out_tokens)
            }
        return {"doc_answer": doc_answer, "in_tokens": in_tokens, "out_tokens": out_tokens}

    def add_sources(state):
        picked = pick_source_rows(state["doc_answer"], state["rows"])
        print(f" [노드 add_sources] 출처 {len(picked)}개 붙임")
        result = make_rag_result(
            state["doc_answer"].answer, picked, "ok", state["in_tokens"], state["out_tokens"]
        )
        return {"result": result}

    # 갈림길 안내원 세 명: 결과가 이미 정해졌으면 END, 아니면 다음 노드로
    def after_search(state) -> Literal["check_score", END]:
        if state["result"] is not None:
            return END
        return "check_score"

    def after_check_score(state) -> Literal["answer", END]:
        if state["result"] is not None:
            return END
        return "answer"

    def after_answer(state) -> Literal["add_sources", END]:
        if state["result"] is not None:
            return END
        return "add_sources"

    builder = StateGraph(State)
    builder.add_node("search", search)
    builder.add_node("check_score", check_score)
    builder.add_node("answer", answer)
    builder.add_node("add_sources", add_sources)
    builder.add_edge(START, "search")
    builder.add_conditional_edges("search", after_search)
    builder.add_conditional_edges("check_score", after_check_score)
    builder.add_conditional_edges("answer", after_answer)
    builder.add_edge("add_sources", END)
    return builder.compile()


def ask_graph(graph, question):
    start = {
        "question": question,
        "rows": [],
        "doc_answer": None,
        "in_tokens": 0,
        "out_tokens": 0,
        "result": None,
    }
    return graph.invoke(start)["result"]


def show(result):
    print(f"[상태] {result['status']}")
    print(f"[답변] {result['answer']}")
    sources_text = format_sources(result["sources"])
    if sources_text != "":
        print(sources_text)
    print(f"(토큰: 입력 {result['input_tokens']}, 출력 {result['output_tokens']})")


with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)
doc_llm = make_doc_llm(llm)
graph = build_rag_graph_routed(gemini, supabase, doc_llm)

try:
    print("[로그인 전]")
    result = ask_graph(graph, "환불은 며칠 안에 되나요?")
    print(" ->", result["status"], "-", result["answer"])

    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    for question in QUESTIONS:
        print(f"\n질문: {question}")
        show(ask_graph(graph, question))
except errors.APIError as e:
    print("Gemini 호출 중 오류가 났어요:", e)
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)
except APIError as e:
    print("검색하지 못했어요:", e.message)

auth_sign_out(supabase)

print("\n그림(Mermaid 글)")
print(graph.get_graph().draw_mermaid())