# 결과를 보고 또 부탁하는 여러 바퀴 돌리기 (터미널 실습)
import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, ToolMessage
from chatbot import make_tool_llm, run_tool_call

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
tool_llm = make_tool_llm(llm)

MAX_ROUNDS = 5

questions = [
    "(17 + 3) × 5는 얼마야?",
    "17 곱하기 23과 '안녕 파이썬'의 글자 수를 알려 줘.",
]
for question in questions:
    print("\n==============================")
    print("질문:", question)

    messages = [HumanMessage(question)]
    finished = False

    try:
        for round_number in range(1, MAX_ROUNDS + 1):
            reply = tool_llm.invoke(messages)
            messages.append(reply)

            if len(reply.tool_calls) == 0:
                print(f"\n[바퀴 {round_number}] 쪽지가 없어요. 이제 최종 답입니다.")
                print("최종 답:", reply.content)
                finished = True
                break

            print(f"\n[바퀴 {round_number}] 쪽지 {len(reply.tool_calls)}장")
            for call in reply.tool_calls:
                result, ok = run_tool_call(call)
                print(f"  실행: {call['name']}({call['args']}) -> {result}")
                messages.append(ToolMessage(content=result, tool_call_id=call["id"]))
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)
        continue

    if not finished:
        print(f"\n{MAX_ROUNDS}바퀴를 돌아도 끝나지 않아서 멈췄어요.")