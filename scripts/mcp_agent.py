# MCP 서버의 도구를 Agent에 연결하고 진짜 Claude로 실행하기 (터미널 실습)
# 실행: python -m scripts.mcp_agent      (로그인 없음, Claude 호출 약 10번)

import asyncio
import time
import tomllib
from pathlib import Path

import anthropic
from langchain.mcp import MCPAdapter
from langchain_core.messages import HumanMessage, ToolMessage

from chatbot import build_tool_agent, get_message_text, get_time
from scripts.compare_single_team import UsageCounter, make_llm

SERVER = Path("scripts/shop_tools_server.py")

QUESTIONS = [
    "17 곱하기 23은 얼마야?",
    "지금 한국 시각이 몇 시야?",
    "'안녕하세요 반갑습니다'는 몇 글자야?",
    "17 곱하기 23을 계산하고, 그 결과에 100을 더해 줘.",
]

async def ask(agent, question):
    # 돌려주는 값: (최종 답, 쓴 도구 이름 목록)
    final = await agent.ainvoke({"messages": [HumanMessage(question)]}, config={"recursion_limit": 50})
    messages = final["messages"]
    used = [m.name for m in messages if isinstance(m, ToolMessage)]
    return get_message_text(messages[-1]), used

async def main():
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    counter = UsageCounter()
    llm = make_llm(secrets["ANTHROPIC_API_KEY"], counter)

    async with MCPAdapter(SERVER) as adapter:
        mcp_tools = await adapter.list_tools()
        mcp_names = [t.name for t in mcp_tools]
        # 서버에서 받은 도구 4개 + 직접 만든 도구(get_time) 1개를 함께 줍니다.
        agent = build_tool_agent(llm, tool_list=mcp_tools + [get_time], use_async=True)

        try:
            for question in QUESTIONS:
                counter.reset()
                start = time.time()
                answer, used = await ask(agent, question)
                sec = time.time() - start
                labels = [f"{name}({'MCP' if name in mcp_names else '직접'})" for name in used]
                print(f"\n질문: {question}")
                print(f"  답: {answer}")
                print(f"  쓴 도구: {', '.join(labels) if labels else '(없음)'}")
                print(f"  Claude {counter.calls}번 / 입력 {counter.in_tokens} / 출력 {counter.out_tokens} / {sec:.1f}초")
        except anthropic.APIError as e:
            print("Claude 호출 중 오류가 났어요:", e)

if __name__ == "__main__":
    asyncio.run(main())