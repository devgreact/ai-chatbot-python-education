# LangSmith로 Claude 호출 한 번 추적하기 (터미널 실습)
# 실행: python -m scripts.trace_hello

import os
import tomllib

import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.tracers.langchain import wait_for_all_tracers

from chatbot import get_message_text

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)

    # 추적 설정은 Claude를 처음 부르기 전에 환경변수로 정해 둡니다.
    os.environ["LANGSMITH_TRACING"] = "true"
    os.environ["LANGSMITH_API_KEY"] = secrets["LANGSMITH_API_KEY"]
    os.environ["LANGSMITH_ENDPOINT"] = "https://api.smith.langchain.com"
    os.environ["LANGSMITH_AGENT_ID"] = "shop-assistan"
    os.environ["LANGSMITH_AGENT_ENVIRONMENT"] = "local"

    llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=200)
    try:
        answer = llm.invoke("쇼핑몰 안내 도우미라고 한 문장으로 자기소개해 주세요.")
        print("답:", get_message_text(answer))
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
    finally:
        wait_for_all_tracers()  # 프로그램이 끝나기 전에 추적 기록을 다 보냅니다
    print("추적을 보냈어요. LangSmith 화면에서 확인하세요.")