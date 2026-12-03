# create_agent로 Agent 만들기 (터미널 실습)
# 실행: python -m scripts.agent_create

import tomllib

from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, ToolMessage
from langgraph.errors import GraphRecursionError

from chatbot import get_message_text, tools

SYSTEM_PROMPT = "당신은 친절한 한국어 도우미입니다. 계산이나 시각, 글자 수는 도구로 확인해서 답하세요."

def build_create_agent(llm, system_prompt=SYSTEM_PROMPT):
    return create_agent(model=llm, tools=tools, system_prompt=system_prompt)

def ask_create_agent(agent, question, recursion_limit=25):
    # 돌려주는 값: (최종 답, 도구 실행 기록 목록, 입력 토큰, 출력 토큰)
    try:
        final = agent.invoke({"messages": [{"role": "user", "content": question}]},
                             config={"recursion_limit": recursion_limit})
    except GraphRecursionError:
        return f"{recursion_limit}단계를 돌아도 끝나지 않아서 멈췄어요.", [], 0, 0
    steps = []
    in_tokens = 0
    out_tokens = 0
    pending = {}  # 도구 요청 번호 -> (이름, 입력값)
    for message in final["messages"]:
        if isinstance(message, AIMessage):
            in_tokens = in_tokens + message.usage_metadata["input_tokens"]
            out_tokens = out_tokens + message.usage_metadata["output_tokens"]
            for call in message.tool_calls:
                pending[call["id"]] = (call["name"], call["args"])
        elif isinstance(message, ToolMessage):
            name, args = pending[message.tool_call_id]
            steps.append({"name": name, "args": args, "result": get_message_text(message),
                          "ok": message.status != "error"})
    last = final["messages"][-1]
    answer = get_message_text(last) if isinstance(last, AIMessage) else ""
    if answer == "":
        answer = "답을 만들지 못했어요."
    return answer, steps, in_tokens, out_tokens

QUESTIONS = ["17 곱하기 23은 얼마야?", "'안녕 파이썬'은 몇 글자야?",
             "지금 몇 시야? 그리고 12 곱하기 12도 알려줘.", "오늘 기분이 어때?"]

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    llm = ChatAnthropic(model="claude-haiku-5-5", api_key=secrets["ANTHROPIC_API_KEY"], max_tokens=1000)
    agent = build_create_agent(llm)
    for question in QUESTIONS:
        print(f"\n질문: {question}")
        answer, steps, in_tokens, out_tokens = ask_create_agent(agent, question)
        for step in steps:
            print(f" - 도구 {step['name']}({step['args']}) → {step['result']} ({'성공' if step['ok'] else '실패'})")
        print(f"답: {answer}")
        print(f"토큰: 입력 {in_tokens} / 출력 {out_tokens}")