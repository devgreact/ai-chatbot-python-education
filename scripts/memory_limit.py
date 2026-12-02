# 기록 제한: 최근 N쌍만 남기기 (Claude 호출 없음)

from chatbot import add_message

messages = []

for number in range(1, 6):
    add_message(messages, "user", f"질문{number}")
    add_message(messages, "assistant", f"답{number}")

add_message(messages, "user", "질문6")

print("전체 메시지 수:", len(messages))

max_pairs = 2
keep = max_pairs * 2 + 1
print("남길 메시지 수:", keep)

recent = messages[-keep:]

print("\n[보낼 메시지]")
for message in recent:
    print(message["role"], ":", message["content"])

print("\n보낼 메시지 수:", len(recent))
print("첫 메시지의 역할:", recent[0]["role"])
print("마지막 메시지의 역할:", recent[-1]["role"])
print("원래 기록의 메시지 수 (그대로여야 함):", len(messages))

short = messages[:3]
print("\n짧은 기록(3개)에 [-5:]를 적용하면:", len(short[-keep:]), "개")