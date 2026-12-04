# 평가 질문 세트를 진짜 Claude로 돌려서 채점하기 (터미널 실습)
# 실행: python -m scripts.eval_run single        (단일 Agent만)
#       python -m scripts.eval_run team          (팀장+전문가만)
#       python -m scripts.eval_run both          (단일과 팀을 비교)
#       python -m scripts.eval_run guard         (단일 Agent의 가드레일 끔/켬을 비교)
#       python -m scripts.eval_run both 3        (질문마다 3번씩, 최대 5번)

import getpass
import sys
import tomllib

import anthropic
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (
    ask_safe_boss,
    ask_tool_agent,
    auth_sign_in,
    auth_sign_out,
    build_safe_team,
    build_tool_agent,
    create_gemini_client,
    make_doc_llm,
    tools,
)
from scripts.agent_docs import SYSTEM_PROMPT, make_doc_search_tool
from scripts.compare_single_team import UsageCounter, make_llm, measure
from scripts.eval_cases import CASES, grade

def short(text, limit=70):
    one_line = text.replace("\n", " ")
    return one_line if len(one_line) <= limit else one_line[:limit] + "..."

def evaluate(ask, counters, repeats):
    # ask(질문)은 (답, 쓴 도구 이름 목록)을 돌려줍니다.
    # 돌려주는 값: 요약 딕셔너리 (합격 횟수, 전체 횟수, Claude 호출 수, 토큰 합계, 걸린 초)
    summary = {"passed": 0, "total": 0, "calls": 0, "tokens": 0, "sec": 0.0}
    for case in CASES:
        for turn in range(repeats):
            holder = {}

            def run():
                answer, tool_names = ask(case["question"])
                holder["tools"] = tool_names
                return answer

            answer, calls, in_t, out_t, sec = measure(run, counters)
            ok, reasons = grade(case, answer, holder["tools"])
            summary["total"] = summary["total"] + 1
            if ok:
                summary["passed"] = summary["passed"] + 1
            summary["calls"] = summary["calls"] + calls
            summary["tokens"] = summary["tokens"] + in_t + out_t
            summary["sec"] = summary["sec"] + sec
            used = ", ".join(holder["tools"]) if holder["tools"] else "(없음)"
            print(f"[{'합격' if ok else '불합격'}] {case['id']}: Claude {calls}번 / 입력 {in_t} / 출력 {out_t} / {sec:.1f}초 / 도구 {used}")
            print(f"    답: {short(answer)}")
            for reason in reasons:
                print(f"    이유: {reason}")
    return summary

def print_summary(label, s):
    print(f"{label}: {s['passed']}/{s['total']} 합격 / Claude {s['calls']}번 / 토큰 {s['tokens']} / {s['sec']:.1f}초")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    repeats = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 1
    if mode not in ("single", "team", "both", "guard") or repeats < 1 or repeats > 5:
        print("사용법: python -m scripts.eval_run single|team|both|guard [1~5]")
        raise SystemExit(1)

    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    key = secrets["ANTHROPIC_API_KEY"]
    gemini = create_gemini_client(secrets["GEMINI_API_KEY"])
    supabase = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_PUBLISHABLE_KEY"])

    # 단일 Agent: 모델 호출 장부 2개 (Agent 본인, 문서 검색 안쪽)
    agent_c, inner_c = UsageCounter(), UsageCounter()
    search = make_doc_search_tool(gemini, supabase, make_doc_llm(make_llm(key, inner_c)), [])
    agent = build_tool_agent(make_llm(key, agent_c), tool_list=tools + [search], system_prompt=SYSTEM_PROMPT)

    # 팀장+전문가: 모델 호출 장부 4개 (팀장, 계산 전문가, 문서 전문가, 문서 검색 안쪽)
    boss_c, calc_c, doc_c, team_inner_c = UsageCounter(), UsageCounter(), UsageCounter(), UsageCounter()
    team_search = make_doc_search_tool(gemini, supabase, make_doc_llm(make_llm(key, team_inner_c)), [])
    boss = build_safe_team(make_llm(key, boss_c), make_llm(key, calc_c), make_llm(key, doc_c), team_search, [])

    # 가드레일을 켠 단일 Agent: 모델 호출 장부 2개
    guard_c, guard_inner_c = UsageCounter(), UsageCounter()
    guard_search = make_doc_search_tool(gemini, supabase, make_doc_llm(make_llm(key, guard_inner_c)), [])
    guarded = build_tool_agent(make_llm(key, guard_c), tool_list=tools + [guard_search], system_prompt=SYSTEM_PROMPT, guard=True)

    def ask_single(question):
        answer, steps, in_tokens, out_tokens = ask_tool_agent(agent, question)
        return answer, [step["name"] for step in steps]

    def ask_guarded(question):
        answer, steps, in_tokens, out_tokens = ask_tool_agent(guarded, question)
        return answer, [step["name"] for step in steps]

    def ask_team(question):
        answer, reports = ask_safe_boss(boss, question)
        return answer, [name for name, report in reports]

    email = input("이메일: ").strip()
    password = getpass.getpass("비밀번호: ")
    try:
        auth_sign_in(supabase, email, password)
    except AuthError as e:
        print("로그인에 실패했어요:", e)
        raise SystemExit(1)

    results = {}
    try:
        if mode in ("single", "both", "guard"):
            print("\n=== 단일 Agent (가드레일 끔) ===")
            results["단일(가드 끔)"] = evaluate(ask_single, [agent_c, inner_c], repeats)
        if mode == "guard":
            print("\n=== 단일 Agent (가드레일 켬) ===")
            results["단일(가드 켬)"] = evaluate(ask_guarded, [guard_c, guard_inner_c], repeats)
        if mode in ("team", "both"):
            print("\n=== 팀장+전문가 ===")
            results["팀장+전문가"] = evaluate(ask_team, [boss_c, calc_c, doc_c, team_inner_c], repeats)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)

    print("\n=== 요약 ===")
    for label, summary in results.items():
        print_summary(label, summary)

    auth_sign_out(supabase)