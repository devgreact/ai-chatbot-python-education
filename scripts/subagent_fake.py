# 팀장과 전문가(Sub-Agent) 구조를 가짜 Claude로 확인하기 (터미널 실습, API 호출 없음)
# 실행: python -m scripts.subagent_fake

from langchain.agents import create_agent
from langchain_core.messages import ToolMessage
from langchain_core.tools import tool

from chatbot import add, get_message_text, multiply
from scripts.agent_lib_test import ScriptedClaude, call, reply

@tool
def search_documents(question: str) -> str:
    """쇼핑몰 안내 문서에서 답을 찾아 줍니다. (연습용 가짜 검색)"""
    return "배송비는 3,000원이며, 30,000원 이상 구매하면 무료입니다."

def make_expert_tool(name, description, expert):
    # 전문가 Agent를 도구 하나로 포장해서 돌려줍니다.
    @tool(name, description=description)
    def ask_expert(task: str) -> str:
        result = expert.invoke({"messages": [{"role": "user", "content": task}]})
        return get_message_text(result["messages"][-1])  # 전문가의 마지막 말만 돌려줍니다

    return ask_expert

def run_case(title, question, boss_replies, calc_replies, doc_replies):
    boss_model = ScriptedClaude(replies=boss_replies)
    calc_model = ScriptedClaude(replies=calc_replies)
    doc_model = ScriptedClaude(replies=doc_replies)

    calc_expert = create_agent(model=calc_model, tools=[multiply, add],
                               system_prompt="당신은 계산 전문가입니다. 계산은 도구로 하고, 결과를 마지막 말에 담으세요.")
    doc_expert = create_agent(model=doc_model, tools=[search_documents],
                              system_prompt="당신은 문서 전문가입니다. 문서를 검색하고, 찾은 내용을 마지막 말에 담으세요.")
    boss = create_agent(
        model=boss_model,
        tools=[
            make_expert_tool("ask_calc_expert", "계산이 필요한 일을 계산 전문가에게 맡깁니다.", calc_expert),
            make_expert_tool("ask_doc_expert", "쇼핑몰 규정을 문서 전문가에게 물어봅니다.", doc_expert),
        ],
        system_prompt="당신은 팀장입니다. 직접 계산하거나 검색하지 말고, 알맞은 전문가에게 맡긴 뒤 결과를 모아 답하세요.",
    )

    final = boss.invoke({"messages": [{"role": "user", "content": question}]})
    print(f"\n[{title}] 질문: {question}")
    reports = [m for m in final["messages"] if isinstance(m, ToolMessage)]
    for report in reports:
        print(f" 팀장이 받은 보고: {report.name} -> {get_message_text(report)}")
    if len(reports) == 0:
        print(" 팀장이 받은 보고: (없음)")
    print(f" 팀장의 최종 답: {get_message_text(final['messages'][-1])}")
    total = boss_model.count + calc_model.count + doc_model.count
    print(f" 모델 호출 횟수: 팀장 {boss_model.count} / 계산 전문가 {calc_model.count} / 문서 전문가 {doc_model.count} / 합계 {total}")

if __name__ == "__main__":
    run_case(
        "1. 계산을 맡김", "17 곱하기 23은 얼마야?",
        boss_replies=[reply(calls=[call("ask_calc_expert", {"task": "17 곱하기 23을 계산해 주세요"}, 1)]),
                      reply("17 곱하기 23은 391입니다.")],
        calc_replies=[reply(calls=[call("multiply", {"a": 17, "b": 23}, 1)]), reply("391입니다.")],
        doc_replies=[],
    )
    run_case(
        "2. 아무에게도 안 맡김", "안녕하세요",
        boss_replies=[reply("안녕하세요! 무엇을 도와드릴까요?")],
        calc_replies=[],
        doc_replies=[],
    )
    run_case(
        "3. 두 전문가에게 한 번에 맡김", "배송비 규정을 찾아서 25000원 상품의 총액을 알려 줘.",
        boss_replies=[reply(calls=[call("ask_doc_expert", {"task": "배송비 규정을 찾아 주세요"}, 1),
                                   call("ask_calc_expert", {"task": "25000과 3000을 더해 주세요"}, 2)]),
                      reply("배송비는 3,000원이어서 총액은 28,000원입니다.")],
        calc_replies=[reply(calls=[call("add", {"a": 25000, "b": 3000}, 1)]), reply("28000입니다.")],
        doc_replies=[reply(calls=[call("search_documents", {"question": "배송비 규정"}, 1)]),
                     reply("배송비는 3,000원이고 30,000원 이상이면 무료입니다.")],
    )