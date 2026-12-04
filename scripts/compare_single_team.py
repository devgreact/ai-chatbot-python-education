# 단일 Agent와 팀장+전문가 구조를 같은 질문으로 비교하기: 호출 횟수, 토큰, 시간 (터미널 실습)
# 실행: python -m scripts.compare_single_team

import getpass
import time
import tomllib

import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.callbacks import BaseCallbackHandler
from supabase import create_client
from supabase_auth.errors import AuthError

from chatbot import (
    ask_tool_agent,
    auth_sign_in,
    auth_sign_out,
    build_tool_agent,
    create_gemini_client,
    make_doc_llm,
    tools,
)
from scripts.agent_docs import SYSTEM_PROMPT, make_doc_search_tool
from scripts.subagent_real import QUESTIONS, ask_boss, build_team

# 답에 꼭 들어 있어야 하는 글. 없으면 틀린 답으로 봅니다. (None이면 확인하지 않음)
MUST_CONTAIN = {
    "17 곱하기 23은 얼마야?": ["391"],
    "문서에서 배송비 규정을 찾아서, 25000원짜리 상품 하나를 사면 상품값과 배송비를 합쳐 얼마인지 계산해 줘.": ["28,000", "28000"],
}

class UsageCounter(BaseCallbackHandler):
    # Claude를 부를 때마다 횟수와 토큰을 세는 장부입니다. 모델 하나에 하나씩 붙입니다.
    def __init__(self):
        self.calls = 0
        self.in_tokens = 0
        self.out_tokens = 0

    def reset(self):
        self.calls = 0
        self.in_tokens = 0
        self.out_tokens = 0

    def on_llm_end(self, response, **kwargs):
        self.calls = self.calls + 1
        for generations in response.generations:
            for generation in generations:
                usage = getattr(generation.message, "usage_metadata", None) or {}
                self.in_tokens = self.in_tokens + usage.get("input_tokens", 0)
                self.out_tokens = self.out_tokens + usage.get("output_tokens", 0)

def total(counters):
    # (호출 횟수, 입력 토큰, 출력 토큰)의 합
    return (
        sum(c.calls for c in counters),
        sum(c.in_tokens for c in counters),
        sum(c.out_tokens for c in counters),
    )

def measure(run, counters):
    # run()을 실행하고 (답, 호출 횟수, 입력 토큰, 출력 토큰, 걸린 초)를 돌려줍니다.
    for counter in counters:
        counter.reset()
    start = time.perf_counter()
    answer = run()
    seconds = time.perf_counter() - start
    calls, in_tokens, out_tokens = total(counters)
    return answer, calls, in_tokens, out_tokens, seconds

def is_correct(question, answer):
    words = MUST_CONTAIN.get(question)
    if words is None:
        return "-"
    return "O" if any(word in answer for word in words) else "X"

def make_llm(api_key, counter):
    return ChatAnthropic(model="claude-haiku-5-5", api_key=api_key, max_tokens=1000, callbacks=[counter])

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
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

    sums = {"단일": [0, 0, 0, 0.0], "팀장+전문가": [0, 0, 0, 0.0]}
    try:
        for question in QUESTIONS:
            print(f"\n질문: {question}")

            holder = {}
            def run_single():
                answer, steps, in_tokens, out_tokens = ask_tool_agent(single, question)
                holder["agent_in"] = in_tokens
                return answer
            answer, calls, in_t, out_t, sec = measure(run_single, [single_c, single_inner_c])
            check = "일치" if holder["agent_in"] == single_c.in_tokens else "불일치"
            print(f" 단일      : Claude {calls}번 / 입력 {in_t} / 출력 {out_t} / {sec:.1f}초 / 정답 포함 {is_correct(question, answer)}"
                  f" (Agent 본인 {single_c.calls}번, 안쪽 {single_inner_c.calls}번, 토큰 검산 {check})")
            for i, value in enumerate([calls, in_t, out_t, sec]):
                sums["단일"][i] = sums["단일"][i] + value

            answer, calls, in_t, out_t, sec = measure(
                lambda: ask_boss(boss, question)[0], [boss_c, calc_c, doc_c, team_inner_c]
            )
            print(f" 팀장+전문가: Claude {calls}번 / 입력 {in_t} / 출력 {out_t} / {sec:.1f}초 / 정답 포함 {is_correct(question, answer)}"
                  f" (팀장 {boss_c.calls}, 계산 {calc_c.calls}, 문서 {doc_c.calls}, 안쪽 {team_inner_c.calls}번)")
            for i, value in enumerate([calls, in_t, out_t, sec]):
                sums["팀장+전문가"][i] = sums["팀장+전문가"][i] + value
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)

    print("\n네 질문 합계")
    for name, (calls, in_t, out_t, sec) in sums.items():
        print(f" {name}: Claude {calls}번 / 입력 {in_t} / 출력 {out_t} / {sec:.1f}초")
    single_total = sums["단일"][1] + sums["단일"][2]
    team_total = sums["팀장+전문가"][1] + sums["팀장+전문가"][2]
    if single_total > 0:
        print(f" 토큰(입력+출력) 비율: 팀장+전문가가 단일의 {team_total / single_total:.1f}배")
    if sums["단일"][3] > 0:
        print(f" 시간 비율: 팀장+전문가가 단일의 {sums['팀장+전문가'][3] / sums['단일'][3]:.1f}배")

    auth_sign_out(supabase)