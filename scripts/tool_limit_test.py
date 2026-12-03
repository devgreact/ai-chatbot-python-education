# 도구 사용 제한 시험: Claude를 부르지 않고 가짜 Claude로 시험합니다 (터미널 실습)

from langchain_core.messages import AIMessage
from chatbot import ask_with_tools

USAGE = {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15}


class RepeatLLM:
    # 매 바퀴마다 똑같은 부탁만 하는 가짜입니다.
    def invoke(self, messages):
        call = {"name": "add", "args": {"a": 1, "b": 2}, "id": f"r{len(messages)}"}
        return AIMessage(content="", tool_calls=[call], usage_metadata=USAGE)


class ManyLLM:
    # 매 바퀴마다 서로 다른 부탁을 4장씩 하는 가짜입니다.
    def invoke(self, messages):
        calls = []
        for number in range(4):
            calls.append({"name": "multiply", "args": {"a": len(messages), "b": number}, "id": f"m{len(messages)}-{number}"})
        return AIMessage(content="", tool_calls=calls, usage_metadata=USAGE)


class OnceLLM:
    # 도구를 한 번만 부탁하고, 결과를 받으면 답하는 정상적인 가짜입니다.
    def invoke(self, messages):
        if len(messages) == 1:
            call = {"name": "add", "args": {"a": 17, "b": 3}, "id": "o1"}
            return AIMessage(content="", tool_calls=[call], usage_metadata=USAGE)
        return AIMessage(content=f"답은 {messages[-1].content}입니다.", usage_metadata=USAGE)


print("[1] 같은 부탁만 반복하는 가짜 Claude")
answer, steps, _, _ = ask_with_tools(RepeatLLM(), "아무거나")
print("답:", answer)
print("실제로 실행한 횟수:", len([s for s in steps if s["ok"]]), "/ 전체 부탁:", len(steps))
print("두 번째 결과:", steps[1]["result"])

print("\n[2] 서로 다른 부탁을 계속하는 가짜 Claude (질문 하나에 10번까지)")
answer, steps, _, _ = ask_with_tools(ManyLLM(), "아무거나")
print("답:", answer)
print("실제로 실행한 횟수:", len([s for s in steps if s["ok"]]), "/ 전체 부탁:", len(steps))
print("건너뜀 이유:", steps[-1]["result"])

print("\n[3] 정상적인 경우는 영향이 없어요")
answer, steps, _, _ = ask_with_tools(OnceLLM(), "아무거나")
print("답:", answer)
print("실행:", [(s["name"], s["result"]) for s in steps])