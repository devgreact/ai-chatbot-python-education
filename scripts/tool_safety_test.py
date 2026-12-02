# 도구 안전장치 시험: Claude를 부르지 않고 가짜 Claude로 시험합니다 (터미널 실습)

from langchain_core.messages import AIMessage
from chatbot import ask_with_tools, run_tool_call

print("[1] 도구 한 장씩 실행해 보기")
cases = [
    {"name": "multiply", "args": {"a": 17, "b": 23}},
    {"name": "delete_all", "args": {}},
    {"name": "multiply", "args": {"a": "열", "b": 23}},
]
for call in cases:
    result, ok = run_tool_call(call)
    print(f" {call['name']}({call['args']}) -> {result} / 성공: {ok}")


class FakeToolLLM:
    # Claude인 척하는 가짜입니다. 처음에는 정해 둔 쪽지를 쓰고, 결과를 받으면 짧게 답합니다.
    def __init__(self, calls):
        self.calls = calls

    def invoke(self, messages):
        usage = {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15}
        if len(messages) == 1:
            return AIMessage(content="", tool_calls=self.calls, usage_metadata=usage)

        last = messages[-1]
        return AIMessage(content=f"마지막 결과: {last.content} ({last.status})", usage_metadata=usage)


print("\n[2] 없는 도구를 부탁하는 가짜 Claude")
fake = FakeToolLLM([{"name": "delete_all", "args": {}, "id": "t1"}])
answer, steps, _, _ = ask_with_tools(fake, "아무거나")
print("답:", answer)
print("기록:", steps)

print("\n[3] 쪽지를 7장 쓰는 가짜 Claude (한 번에 5개까지만)")
calls = []
for number in range(7):
    calls.append({"name": "multiply", "args": {"a": number, "b": 2}, "id": f"t{number}"})
fake = FakeToolLLM(calls)
answer, steps, _, _ = ask_with_tools(fake, "아무거나")
print("실행 성공 개수:", len([s for s in steps if s["ok"]]))
print("건너뜀:", [s["result"] for s in steps if not s["ok"]])