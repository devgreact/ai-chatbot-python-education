# 늘어난 도구 상자를 직접 실행해 보기 (API 호출 없음)

from chatbot import run_tool_call, tools

print("[도구 상자]")

for t in tools:
    print(f" - {t.name}: {t.description}")

print("\n[직접 실행]")
calls = [
    {"name": "add", "args": {"a": 17, "b": 3}},
    {"name": "divide", "args": {"a": 10, "b": 4}},
    {"name": "divide", "args": {"a": 1, "b": 0}},
    {"name": "get_time", "args": {}},
]
for call in calls:
    result, ok = run_tool_call(call)
    print(f" {call['name']}({call['args']}) -> {result} / 성공: {ok}")