# 직접 만든 도구와 MCP 서버 도구를 같은 질문으로 비교하기 (터미널 실습)
# 실행: python -m scripts.mcp_compare      (로그인 없음, Claude 호출 약 25번)

import asyncio
import time
import tomllib

import anthropic
from langchain.mcp import MCPAdapter
from langchain_core.messages import HumanMessage, ToolMessage

from chatbot import build_tool_agent, get_message_text, get_time, tools
from scripts.compare_single_team import UsageCounter, make_llm
from scripts.mcp_agent import QUESTIONS as BASE_QUESTIONS, SERVER

# 마지막 질문은 일부러 오류가 나는 질문입니다. (0으로 나누기)
QUESTIONS = BASE_QUESTIONS + ["10을 0으로 나누면 얼마야?"]

# 질문마다 답에 들어 있어야 하는 글자 (빈 목록이면 채점하지 않고 눈으로 봅니다)
EXPECT = [["391"], ["2026"], ["11"], ["491"], []]

async def ask(agent, question):
    # 돌려주는 값: (최종 답, 쓴 도구 이름 목록, 도구 결과 글 목록)
    final = await agent.ainvoke({"messages": [HumanMessage(question)]}, config={"recursion_limit": 50})
    messages = final["messages"]
    tool_messages = [m for m in messages if isinstance(m, ToolMessage)]
    return get_message_text(messages[-1]), [m.name for m in tool_messages], [get_message_text(m) for m in tool_messages]

async def run_mode(label, agent, counter):
    # 질문 5개를 풀게 하고 (맞힌 개수, 채점한 개수, 호출 수, 토큰, 걸린 초)를 돌려줍니다.
    print(f"\n=== {label} ===")
    right = 0
    graded = 0
    calls = 0
    tokens = 0
    seconds = 0.0
    for question, words in zip(QUESTIONS, EXPECT):
        counter.reset()
        start = time.time()
        answer, used, results = await ask(agent, question)
        sec = time.time() - start
        calls = calls + counter.calls
        tokens = tokens + counter.in_tokens + counter.out_tokens
        seconds = seconds + sec
        if words:
            graded = graded + 1
            ok = all(word in answer for word in words)
            if ok:
                right = right + 1
            mark = "맞음" if ok else "틀림"
        else:
            mark = "눈으로 확인"
        print(f"[{mark}] {question}")
        print(f"    답: {answer[:80]}")
        print(f"    도구: {', '.join(used) if used else '(없음)'} / 결과: {[r[:60] for r in results]}")
        print(f"    Claude {counter.calls}번 / 입력 {counter.in_tokens} / 출력 {counter.out_tokens} / {sec:.1f}초")
    return right, graded, calls, tokens, seconds

def summary_line(label, result):
    right, graded, calls, tokens, seconds = result
    return f"{label}: {right}/{graded} 맞음 / Claude {calls}번 / 토큰 {tokens} / {seconds:.1f}초"

async def main():
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    key = secrets["ANTHROPIC_API_KEY"]

    try:
        # 1) 직접 만든 도구 5개 (chatbot.py의 tools)
        direct_counter = UsageCounter()
        direct_agent = build_tool_agent(make_llm(key, direct_counter), tool_list=tools, use_async=True)
        direct = await run_mode("직접 만든 도구", direct_agent, direct_counter)

        # 2) MCP 서버 도구 4개 + 직접 만든 get_time 1개
        mcp_counter = UsageCounter()
        start = time.time()
        async with MCPAdapter(SERVER) as adapter:
            mcp_tools = await adapter.list_tools()
            setup_sec = time.time() - start  # 서버를 켜고 도구 목록을 받는 데 걸린 시간
            mcp_agent = build_tool_agent(make_llm(key, mcp_counter), tool_list=mcp_tools + [get_time], use_async=True)
            mcp = await run_mode("MCP 서버 도구", mcp_agent, mcp_counter)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        return

    print("\n=== 요약 ===")
    print(summary_line("직접 만든 도구", direct))
    print(summary_line("MCP 서버 도구  ", mcp))
    print(f"MCP 서버를 켜고 도구 목록을 받는 데 걸린 시간: {setup_sec:.2f}초")

if __name__ == "__main__":
    asyncio.run(main())