# Agent 안전장치 실험: 도구 오류와 끝없는 반복 (터미널 실습, API 호출 없음)
# 실행: python -m scripts.agent_safety

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware, wrap_tool_call
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.errors import GraphRecursionError

from chatbot import get_message_text, tools

class FakeClaude(BaseChatModel):
    # 연습용 가짜 Claude. mode가 "zero"면 0으로 나누기를 한 번 부탁한 뒤 마무리하고,
    # "forever"면 도구를 끝없이 부탁합니다. (진짜 Claude를 부르지 않아서 돈이 들지 않아요)
    mode: str
    count: int = 0

    @property
    def _llm_type(self):
        return "fake-claude"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.count = self.count + 1
        if self.mode == "zero" and self.count > 1:
            message = AIMessage(content="0으로는 나눌 수 없어요.")
        elif self.mode == "zero":
            message = AIMessage(content="", tool_calls=[{"name": "divide", "args": {"a": 1, "b": 0}, "id": "call_1"}])
        else:
            call = {"name": "multiply", "args": {"a": self.count, "b": 2}, "id": f"call_{self.count}"}
            message = AIMessage(content="", tool_calls=[call])
        return ChatResult(generations=[ChatGeneration(message=message)])

@wrap_tool_call
def catch_tool_errors(request, handler):
    # 도구가 예외를 내면 프로그램을 멈추지 않고, 실패했다는 도구 결과로 바꿔 줍니다.
    try:
        return handler(request)
    except Exception as e:
        return ToolMessage(content=f"도구를 실행하지 못했어요 ({type(e).__name__})",
                           tool_call_id=request.tool_call["id"], status="error")

def run(mode, middleware=(), recursion_limit=25):
    # 돌려주는 값: (어떻게 끝났는지, 도구 결과 개수와 그중 성공 개수, 마지막 말)
    agent = create_agent(model=FakeClaude(mode=mode), tools=tools, middleware=list(middleware))
    try:
        final = agent.invoke({"messages": [{"role": "user", "content": "시작"}]},
                             config={"recursion_limit": recursion_limit})
    except GraphRecursionError:
        return "recursion_limit에서 멈춤", "?", "(오류로 끝나서 마지막 말 없음)"
    except Exception as e:
        return f"프로그램 오류: {type(e).__name__}", "?", "(오류로 끝나서 마지막 말 없음)"
    results = [m for m in final["messages"] if isinstance(m, ToolMessage)]
    good = len([m for m in results if m.status != "error"])
    return "정상 종료", f"{len(results)}개(성공 {good}개)", get_message_text(final["messages"][-1])

if __name__ == "__main__":
    print("[1] 도구가 예외를 낼 때 (0으로 나누기)")
    for name, middleware in [("기본", []), ("오류 처리 추가", [catch_tool_errors])]:
        how, done, last = run("zero", middleware)
        print(f" {name}: {how} / 도구 결과 {done} / 마지막 말: {last}")

    print("\n[2] 도구를 끝없이 부탁할 때 (recursion_limit=25 기준)")
    cases = [
        ("아무 장치 없음", []),
        ("모델 호출 3번까지", [ModelCallLimitMiddleware(run_limit=3, exit_behavior="end")]),
        ("도구 3번까지(end)", [ToolCallLimitMiddleware(run_limit=3, exit_behavior="end")]),
        ("도구 3번까지(continue)", [ToolCallLimitMiddleware(run_limit=3, exit_behavior="continue")]),
    ]
    for name, middleware in cases:
        how, done, last = run("forever", middleware)
        print(f" {name}: {how} / 도구 결과 {done} / 마지막 말: {last}")