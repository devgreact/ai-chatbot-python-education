# 팀장+전문가 구조의 안전장치 실험 (터미널 실습, API 호출 없음)
# 실행: python -m scripts.subagent_safety

from chatbot import CallBudget, ask_safe_boss, build_safe_team, check_no_nesting, make_safe_expert_tool, multiply
from scripts.agent_lib_test import ScriptedClaude, call, reply
from scripts.subagent_fake import search_documents
from scripts.subagent_real import ask_boss as ask_plain_boss
from scripts.subagent_real import build_team as build_plain_team

def endless(tool_name, args):
    # 같은 도구를 끝없이 부탁하는 가짜 답 목록 (번호만 바뀜)
    return [reply(calls=[call(tool_name, args(n), n)]) for n in range(1, 80)]

def show_plain(label, run):
    try:
        answer, reports = run()
        print(f" {label}: 정상 종료 / 보고 {len(reports)}개")
    except Exception as e:
        print(f" {label}: 프로그램 오류 {type(e).__name__}")

if __name__ == "__main__":
    print("[1] 전문가 안에서 도구가 예외를 낼 때 (0으로 나누기)")
    def zero_models():
        boss = ScriptedClaude(replies=[reply(calls=[call("ask_calc_expert", {"task": "1을 0으로 나눠 주세요"}, 1)]),
                                       reply("계산할 수 없다고 합니다.")])
        calc = ScriptedClaude(replies=[reply(calls=[call("divide", {"a": 1, "b": 0}, 1)]), reply("0으로는 나눌 수 없어요.")])
        return boss, calc, ScriptedClaude(replies=[])
    boss_m, calc_m, doc_m = zero_models()
    show_plain("보호 없음(4단계 팀)", lambda: ask_plain_boss(build_plain_team(boss_m, calc_m, doc_m, search_documents, []), "q"))
    boss_m, calc_m, doc_m = zero_models()
    answer, reports = ask_safe_boss(build_safe_team(boss_m, calc_m, doc_m, search_documents, []), "q")
    print(f" 보호 있음: 정상 종료 / 보고: {reports[0][1]}")

    print("\n[2] 전문가가 도구를 끝없이 부탁할 때")
    def endless_expert_models():
        boss = ScriptedClaude(replies=[reply(calls=[call("ask_calc_expert", {"task": "계산해 주세요"}, 1)]),
                                       reply("전문가가 끝내지 못했다고 합니다.")])
        calc = ScriptedClaude(replies=endless("multiply", lambda n: {"a": n, "b": 2}))
        return boss, calc, ScriptedClaude(replies=[])
    boss_m, calc_m, doc_m = endless_expert_models()
    show_plain("보호 없음(4단계 팀)", lambda: ask_plain_boss(build_plain_team(boss_m, calc_m, doc_m, search_documents, []), "q"))
    boss_m, calc_m, doc_m = endless_expert_models()
    answer, reports = ask_safe_boss(build_safe_team(boss_m, calc_m, doc_m, search_documents, []), "q")
    print(f" 보호 있음: 정상 종료 / 보고: {reports[0][1]} / 전문가 Claude 호출 {calc_m.count}번")

    print("\n[3] 팀장과 전문가가 모두 끝없이 반복할 때 (Claude 호출 횟수)")
    def endless_team_models(budget=None):
        callbacks = [budget] if budget is not None else []
        boss = ScriptedClaude(replies=endless("ask_calc_expert", lambda n: {"task": f"{n}번째 일"}), callbacks=callbacks)
        calc = ScriptedClaude(replies=endless("multiply", lambda n: {"a": n, "b": 2}), callbacks=callbacks)
        return boss, calc, ScriptedClaude(replies=[], callbacks=callbacks)
    boss_m, calc_m, doc_m = endless_team_models()
    answer, reports = ask_safe_boss(build_safe_team(boss_m, calc_m, doc_m, search_documents, []), "q")
    print(f" 예산 없음: {answer} / Claude 호출 합계 {boss_m.count + calc_m.count + doc_m.count}번 (팀장 {boss_m.count}, 계산 {calc_m.count})")
    budget = CallBudget(max_calls=12)
    boss_m, calc_m, doc_m = endless_team_models(budget)
    answer, reports = ask_safe_boss(build_safe_team(boss_m, calc_m, doc_m, search_documents, []), "q", budget)
    print(f" 예산 12번: {answer} / Claude 호출 합계 {boss_m.count + calc_m.count + doc_m.count}번 (팀장 {boss_m.count}, 계산 {calc_m.count})")

    print("\n[4] 전문가에게 다른 전문가를 도구로 주려 할 때")
    try:
        check_no_nesting([multiply, make_safe_expert_tool("ask_other_expert", "다른 전문가", None, [])])
    except ValueError as e:
        print(" 막힘:", e)