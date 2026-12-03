import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, ToolMessage
from chatbot import make_tool_llm, run_tool_call, get_message_text

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
tool_llm = make_tool_llm(llm)

MAX_ROUNDS = 5


def ask_rounds(question):
    messages = [HumanMessage(question)]

    for round_number in range(1, MAX_ROUNDS + 1):
        reply = tool_llm.invoke(messages)
        messages.append(reply)

        if len(reply.tool_calls) == 0:
            print(f"\n[바퀴 {round_number}] 최종 답:", get_message_text(reply))
            return

        print(f"\n[바퀴 {round_number}] 쪽지 {len(reply.tool_calls)}장")
        for call in reply.tool_calls:
            result, ok = run_tool_call(call)
            mark = "성공" if ok else "실패"
            print(f"  실행: {call['name']}({call['args']}) -> {result} [{mark}]")

            status = "success" if ok else "error"
            messages.append(ToolMessage(content=result, tool_call_id=call["id"], status=status))

    print(f"\n{MAX_ROUNDS}바퀴를 돌아도 끝나지 않아서 멈췄어요.")


questions = [
    "1을 0으로 나누면 얼마야?",
    "10을 4로 나눈 값과, 1을 0으로 나눈 값을 둘 다 알려 줘.",
]

for question in questions:
    print("\n==============================")
    print("질문:", question)

    try:
        ask_rounds(question)
    except anthropic.APIError as e:
        print("Claude 호출 중 오류가 났어요:", e)