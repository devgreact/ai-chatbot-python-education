# 단일 Agent와 팀장+전문가의 실행 과정을 LangSmith로 추적하기 (터미널 실습)
# 실행: python -m scripts.trace_agent

import getpass
import tomllib

import anthropic
import langsmith as ls
from langchain_core.tracers.langchain import wait_for_all_tracers
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (
    ask_tool_agent,
    auth_sign_in,
    auth_sign_out,
    build_tool_agent,
    create_gemini_client,
    enable_tracing,
    make_doc_llm,
    tools,
)
from scripts.agent_docs import SYSTEM_PROMPT, make_doc_search_tool
from scripts.compare_single_team import UsageCounter, make_llm, measure
from scripts.subagent_real import QUESTIONS, ask_boss, build_team

def run_labeled(label, question, run):
    # run()을 실행하는 동안 만들어지는 추적에 이름표(tags)와 메모(metadata)를 붙입니다.
    with ls.tracing_context(tags=[label], metadata={"question": question}):
        return run()

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    enable_tracing(secrets)
    key = secrets["ANTHROPIC_API_KEY"]
    gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
    supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

    # 단일 Agent: 모델 호출 장부 2개 (Agent 본인, 문서 검색 안쪽)
    single_c, single_inner_c = UsageCounter(), UsageCounter()
    single_search = make_doc_search_tool(gemini, supabase, make_doc_llm(make_llm(key, single_inner_c)), [])
    single = build_tool_agent(make_llm(key, single_c), tool_list=tools + [single_search], system_prompt=SYSTEM_PROMPT)

    # 팀장+전문가: 모델 호출 장부 4개 (팀장, 계산 전문가, 문서 전문가, 문서 검색 안쪽)
    boss_c, calc_c, doc_c, team_inner_c = UsageCounter(), UsageCounter(), UsageCounter(), UsageCounter()
    team_search = make_doc_search_tool(gemini, supabase, make_doc_llm(make_llm(key, team_inner_c)), [])
    boss = build_team(make_llm(key, boss_c), make_llm(key, calc_c), make_llm(key, doc_c), team_search, [])

    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    try:
        for question in QUESTIONS:
            print(f"\n질문: {question}")

            answer, calls, in_t, out_t, sec = measure(
                lambda: run_labeled("single", question, lambda: ask_tool_agent(single, question)[0]),
                [single_c, single_inner_c],
            )
            print(f" 단일      : Claude {calls}번 / 입력 {in_t} / 출력 {out_t} / {sec:.1f}초")

            answer, calls, in_t, out_t, sec = measure(
                lambda: run_labeled("team", question, lambda: ask_boss(boss, question)[0]),
                [boss_c, calc_c, doc_c, team_inner_c],
            )
            print(f" 팀장+전문가: Claude {calls}번 / 입력 {in_t} / 출력 {out_t} / {sec:.1f}초")
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
    finally:
        wait_for_all_tracers()  # 프로그램이 끝나기 전에 추적 기록을 다 보냅니다

    auth_sign_out(supabase)
    print("\n추적을 보냈어요. LangSmith 화면에서 확인하세요.")