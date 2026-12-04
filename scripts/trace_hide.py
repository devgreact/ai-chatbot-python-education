# 추적에 이름을 붙이고, 질문과 답을 LangSmith에 보내지 않게 숨기기 (터미널 실습)
# 실행: python -m scripts.trace_hide open   (그대로 보냄)
#       python -m scripts.trace_hide hide   (입력, 출력, 메모를 숨김)

import sys
import tomllib

import anthropic
import langsmith as ls
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.tracers.langchain import wait_for_all_tracers

from chatbot import enable_hiding, enable_tracing, get_message_text, tools

QUESTION = "제 전화번호는 010-0000-0000이에요. 그리고 17 곱하기 23은 얼마예요?"

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("open", "hide"):
        print("사용법: python -m scripts.trace_hide open  또는  python -m scripts.trace_hide hide")
        raise SystemExit(1)

    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    enable_tracing(secrets)
    if mode == "hide":
        enable_hiding()

    llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=300)
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="당신은 친절한 한국어 도우미입니다. 계산은 도구로 확인해서 답하세요.",
        name=f"hide_test_{mode}",  # 추적 화면에 보이는 이름
    )
    try:
        with ls.tracing_context(tags=[mode], metadata={"mode": mode}):
            result = agent.invoke({"messages": [{"role": "user", "content": QUESTION}]}, config={"recursion_limit": 25})
        print("답:", get_message_text(result["messages"][-1]))
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
    finally:
        wait_for_all_tracers()  # 프로그램이 끝나기 전에 추적 기록을 다 보냅니다
    print(f"추적을 보냈어요 ({mode}). LangSmith 화면에서 hide_test_{mode}를 찾으세요.")