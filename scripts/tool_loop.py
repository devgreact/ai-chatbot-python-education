# 도구를 실제로 실행하고 결과를 돌려줘서 최종 답까지 받기 (한 바퀴, 터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)


@tool
def multiply(a: int, b: int) -> int:
    """두 정수를 곱합니다."""
    return a * b


@tool
def count_chars(text: str) -> int:
    """글자 수를 셉니다. 공백도 한 글자로 셉니다."""
    return len(text)


tools = [multiply, count_chars]
tools_by_name = {}
for t in tools:
    tools_by_name[t.name] = t

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
llm_with_tools = llm.bind_tools(tools)

question = "17 곱하기 23은 얼마야?"
print("질문:", question)

messages = [HumanMessage(question)]

try:
    # 1) Claude가 쪽지를 씁니다.
    first = llm_with_tools.invoke(messages)
    messages.append(first)
    print("\n[1] 쪽지 개수:", len(first.tool_calls))

    # 2) 쪽지대로 우리가 도구를 실행하고, 결과를 쪽지로 돌려줍니다.
    for call in first.tool_calls:
        result = tools_by_name[call["name"]].invoke(call["args"])
        print(f"[2] 실행: {call['name']}({call['args']}) -> {result}")
        messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

    # 3) 결과를 본 Claude가 최종 답을 씁니다.
    final = llm_with_tools.invoke(messages)
    print("\n[3] 최종 답:", final.content)
    print("    (이번에 온 쪽지 개수:", len(final.tool_calls), ")")
except anthropic.APIError as e:
    print("Claude 호출 중 오류가 났어요:", e)