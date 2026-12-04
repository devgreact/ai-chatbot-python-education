# 진짜 Claude로 팀장과 전문가(Sub-Agent) 실행하기 (터미널 실습)
# 실행: python -m scripts.subagent_real

import getpass
import tomllib

import anthropic
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (BOSS_PROMPT, CALC_PROMPT, DOC_PROMPT, auth_sign_in, auth_sign_out, create_gemini_client,
                     get_message_text, make_doc_llm, tools)
from scripts.agent_docs import make_doc_search_tool

def make_expert_tool(name, description, expert, log):
    # 전문가 Agent를 도구 하나로 포장합니다. 전문가가 한 일은 log에 따로 기록합니다. (3단계 함수에 기록 기능을 더함)
    @tool(name, description=description)
    def ask_expert(task: str) -> str:
        result = expert.invoke({"messages": [{"role": "user", "content": task}]}, config={"recursion_limit": 25})
        used = []
        for message in result["messages"]:
            if isinstance(message, AIMessage):
                for tool_call in message.tool_calls:
                    used.append(f"{tool_call['name']}({tool_call['args']})")
        log.append({"expert": name, "task": task, "used": used})
        return get_message_text(result["messages"][-1])

    return ask_expert

def build_team(boss_llm, calc_llm, doc_llm, search_tool, log):
    # 계산 전문가, 문서 전문가, 팀장을 만들어 팀장을 돌려줍니다.
    calc_expert = create_agent(model=calc_llm, tools=tools, system_prompt=CALC_PROMPT)
    doc_expert = create_agent(model=doc_llm, tools=[search_tool], system_prompt=DOC_PROMPT)
    boss_tools = [
        make_expert_tool("ask_calc_expert", "계산, 지금 시각, 글자 수 세기를 계산 전문가에게 맡깁니다.", calc_expert, log),
        make_expert_tool("ask_doc_expert", "쇼핑몰 규정(배송, 환불, 교환, 회원 등급)을 문서 전문가에게 물어봅니다.", doc_expert, log),
    ]
    return create_agent(model=boss_llm, tools=boss_tools, system_prompt=BOSS_PROMPT)

def ask_boss(boss, question):
    # 돌려주는 값: (팀장의 최종 답, 팀장이 받은 보고 목록 [(전문가 이름, 보고 글)])
    final = boss.invoke({"messages": [{"role": "user", "content": question}]}, config={"recursion_limit": 50})
    reports = []
    for message in final["messages"]:
        if isinstance(message, ToolMessage):
            reports.append((message.name, get_message_text(message)))
    answer = get_message_text(final["messages"][-1])
    if answer == "":
        answer = "답을 만들지 못했어요."
    return answer, reports

QUESTIONS = [
    "17 곱하기 23은 얼마야?",
    "교환은 어떤 경우에 되나요?",
    "문서에서 배송비 규정을 찾아서, 25000원짜리 상품 하나를 사면 상품값과 배송비를 합쳐 얼마인지 계산해 줘.",
    "오늘 서울 날씨는 어때요?",
]

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
    supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])
    llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)

    expert_log = []
    doc_log = []
    search_tool = make_doc_search_tool(gemini, supabase, make_doc_llm(llm), doc_log)
    boss = build_team(llm, llm, llm, search_tool, expert_log)

    # email = input("이메일: ").strip()
    # password = getpass.getpass("비밀번호: ")
    email = "student1@example.com"
    password = "test1234"
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    try:
        for question in QUESTIONS:
            expert_log.clear()
            doc_log.clear()
            print(f"\n질문: {question}")
            answer, reports = ask_boss(boss, question)
            for item in expert_log:
                used = ", ".join(item["used"]) if item["used"] else "(도구 안 씀)"
                print(f" [{item['expert']}] 맡은 일: {item['task']} / 쓴 도구: {used}")
            for name, text in reports:
                print(f" 팀장이 받은 보고: {name} -> {text}")
            if len(reports) == 0:
                print(" 팀장이 받은 보고: (없음)")
            print(f"답: {answer}")
            for item in doc_log:
                print(f" 문서 검색 안쪽 Claude: 상태 {item['status']} / 입력 {item['in']} / 출력 {item['out']}")
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)

    auth_sign_out(supabase)