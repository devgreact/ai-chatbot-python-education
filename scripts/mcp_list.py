# MCP 서버에 연결해서 도구 목록을 읽고, 도구 하나를 직접 불러 보기 (터미널 실습)
# 실행: python -m scripts.mcp_list

import asyncio
from pathlib import Path

from langchain.mcp import MCPAdapter

SERVER = Path("scripts/shop_tools_server.py")

async def main():
    # async with: 연결을 열고, 블록이 끝나면 자동으로 닫습니다(서버 프로세스도 같이 끝남).
    async with MCPAdapter(SERVER) as adapter:
        tools = await adapter.list_tools()  # await: 서버가 대답할 때까지 기다립니다.
        print(f"서버에서 받은 도구: {len(tools)}개")
        for t in tools:
            print(f" - {t.name}: {t.description} / 입력 {list(t.args)}")

        multiply = [t for t in tools if t.name == "multiply"][0]
        result = await multiply.ainvoke({"a": 17, "b": 23})
        print("multiply(17, 23) 결과 전체:", result)
        print("글자만 꺼내면:", result[0]["text"])

if __name__ == "__main__":
    asyncio.run(main())  # 비동기 함수 main()을 실행하는 시작 버튼입니다.