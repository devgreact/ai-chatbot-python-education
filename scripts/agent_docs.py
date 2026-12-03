# 문서 검색을 도구로 만들어 Agent에게 주기 (터미널 실습)
# 실행: python -m scripts.agent_docs

import getpass
import tomllib

import anthropic
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (
    answer_with_sources,
    auth_sign_in,
    auth_sign_out,
    create_gemini_client,
    format_sources,
    make_doc_llm,
    tools,
)
from scripts.agent_create import ask_create_agent

SYSTEM_PROMPT = (
    "당신은 쇼핑몰 안내 도우미입니다. "
    "배송, 환불, 교환, 회원 등급 같은 쇼핑몰 규정은 search_documents 도구로 확인하고, 그 결과를 근거로 답하세요. "
    "계산, 시각, 글자 수는 다른 도구로 확인하세요. 도구가 필요 없는 질문은 바로 답하세요."
)

def make_doc_search_tool(gemini, supabase, doc_llm, log):
    # 문서 검색 도구를 만들어 돌려줍니다. log에는 검색이 끝날 때마다 상태와 토큰이 쌓입니다.
    @tool
    def search_documents(question: str) -> str:
        """쇼핑몰 안내 문서(배송, 환불, 교환, 회원 등급 등)에서 답을 찾아 줍니다. 쇼핑몰 규정을 묻는 질문에만 쓰고, 계산이나 시각에는 쓰지 마세요."""
        try:
            result = answer_with_sources(gemini, supabase, doc_llm, question)
        except Exception as e:
            log.append({"status": "error", "in": 0, "out": 0})
            return f"문서를 검색하지 못했어요 ({type(e).__name__})"
        log.append({"status": result["status"], "in": result["input_tokens"], "out": result["output_tokens"]})
        text = result["answer"]
        sources = format_sources(result["sources"])
        if sources != "":
            text = text + "\n" + sources
        return text

    return search_documents

QUESTIONS = [
    "교환은 어떤 경우에 되나요?",
    "17 곱하기 23은 얼마야?",
    "오늘 서울 날씨는 어때요?",
    "문서에서 배송비 규정을 찾아서, 25000원짜리 상품 하나를 사면 상품값과 배송비를 합쳐 얼마인지 계산해 줘.",
]

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
    supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
    llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)

    doc_log = []
    search_tool = make_doc_search_tool(gemini, supabase, make_doc_llm(llm), doc_log)
    agent = create_agent(model=llm, tools=tools + [search_tool], system_prompt=SYSTEM_PROMPT)

    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    try:
        for question in QUESTIONS:
            doc_log.clear()
            print(f"\n질문: {question}")
            answer, steps, in_tokens, out_tokens = ask_create_agent(agent, question)
            for step in steps:
                print(f" - 도구 {step['name']}({step['args']}) → {step['result']} ({'성공' if step['ok'] else '실패'})")
            print(f"답: {answer}")
            print(f"Agent 토큰: 입력 {in_tokens} / 출력 {out_tokens}")
            for item in doc_log:
                print(f"문서 검색 안쪽 Claude: 상태 {item['status']} / 입력 {item['in']} / 출력 {item['out']}")
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)

    auth_sign_out(supabase)