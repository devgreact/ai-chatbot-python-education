# 직접 만든 방식(ask_with_tools)과 create_agent 방식(ask_tool_agent)을 같은 가짜 Claude로 비교하기
# (터미널 실습, API 호출 없음)
# 실행: python -m scripts.agent_lib_test

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from chatbot import ask_tool_agent, ask_with_tools, build_tool_agent

def usage():
    return {"input_tokens": 7, "output_tokens": 3, "total_tokens": 10}

def call(name, args, number):
    return {"name": name, "args": args, "id": f"call_{number}", "type": "tool_call"}

def reply(text="", calls=()):
    return AIMessage(content=text, tool_calls=list(calls), usage_metadata=usage())

class ScriptedClaude(BaseChatModel):
    # 정해 둔 답을 차례로 돌려주는 가짜 Claude. forever가 True면 도구를 끝없이 부탁합니다.
    replies: list
    forever: bool = False
    count: int = 0

    @property
    def _llm_type(self):
        return "scripted-claude"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.count = self.count + 1
        if self.forever:
            message = reply(calls=[call("multiply", {"a": self.count, "b": 2}, self.count)])
        else:
            message = self.replies[min(self.count - 1, len(self.replies) - 1)]
        return ChatResult(generations=[ChatGeneration(message=message)])

def many_calls(numbers):
    return reply(calls=[call("multiply", {"a": n, "b": 2}, n) for n in numbers])

# (이름, 가짜 Claude의 답 목록, forever 여부, 같아야 하는가, 설명)
SCENARIOS = [
    ("도구 없이 바로 답", [reply("안녕하세요")], False, True, ""),
    ("도구 한 번", [reply(calls=[call("multiply", {"a": 17, "b": 23}, 1)]), reply("391이에요")], False, True, ""),
    ("두 도구 한 번에", [reply(calls=[call("multiply", {"a": 12, "b": 12}, 1), call("get_time", {}, 2)]), reply("끝")],
     False, True, ""),
    ("없는 도구", [reply(calls=[call("delete_all", {}, 1)]), reply("못 했어요")], False, True, ""),
    ("잘못된 인자", [reply(calls=[call("multiply", {"a": "열", "b": 23}, 1)]), reply("실패했어요")], False, True, ""),
    ("0으로 나누기", [reply(calls=[call("divide", {"a": 1, "b": 0}, 1)]), reply("나눌 수 없어요")], False, True, ""),
    ("끝나지 않음", [], True, True, ""),
    ("한 번에 7개", [many_calls(range(1, 8)), reply("끝")], False, False,
     "기존은 5개만 실행하고 2개를 건너뜀 / 새 방식은 7개 모두 실행 (한 번에 N개 제한을 넣지 않기로 함)"),
    ("같은 요청 반복",
     [reply(calls=[call("multiply", {"a": 2, "b": 3}, 1)]), reply(calls=[call("multiply", {"a": 2, "b": 3}, 2)]), reply("6")],
     False, False, "기존은 두 번째 요청을 건너뜀 / 새 방식은 그대로 실행 (중복 건너뛰기를 넣지 않기로 함)"),
    ("도구 10번 초과", [many_calls(range(r * 10 + 1, r * 10 + 5)) for r in range(1, 5)] + [reply("끝")], False, False,
     "기존은 10번 이후를 건너뛰고 계속 / 새 방식은 한도에 닿으면 바로 멈춤"),
]

def summarize(result):
    # result: (답, 기록 목록, 입력 토큰, 출력 토큰). 도구 결과 글자는 오류 문장이 서로 달라서 빼고 비교합니다.
    answer, steps, in_tokens, out_tokens = result
    return answer, [(s["round"], s["name"], s["args"], s["ok"]) for s in steps], in_tokens, out_tokens

if __name__ == "__main__":
    passed = 0
    for name, replies, forever, expect_same, note in SCENARIOS:
        old = summarize(ask_with_tools(ScriptedClaude(replies=replies, forever=forever), "질문"))
        new_agent = build_tool_agent(ScriptedClaude(replies=replies, forever=forever))
        new = summarize(ask_tool_agent(new_agent, "질문"))
        same = old == new
        good = same == expect_same
        if good:
            passed = passed + 1
        label = "같음" if same else "다름"
        print(f"{name}: {label} -> {'통과' if good else '실패'}")
        if note != "":
            print(f"  이유: {note}")
        if not good:
            print("  기존:", old)
            print("  새 방식:", new)
    print(f"\n예상과 일치: {passed}/{len(SCENARIOS)}")