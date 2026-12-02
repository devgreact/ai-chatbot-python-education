# 대화방별 기록 보관함 만들기 (Claude 호출 없음)

from chatbot import add_message

histories = {}


def get_history(histories, session_id):
    if session_id not in histories:
        histories[session_id] = []
    return histories[session_id]


print("처음 방 목록:", list(histories.keys()))

history_a = get_history(histories, "방1")
add_message(history_a, "user", "안녕, 내 이름은 지민이야.")
add_message(history_a, "assistant", "안녕하세요, 지민 님!")

history_b = get_history(histories, "방2")
add_message(history_b, "user", "영어 단어 apple 뜻이 뭐야?")

print("방 목록:", list(histories.keys()))
print("방1 메시지 수:", len(get_history(histories, "방1")))
print("방2 메시지 수:", len(get_history(histories, "방2")))
print("방1을 다시 꺼내면 같은 리스트인가?", get_history(histories, "방1") is history_a)
print("방3 (처음 꺼냄) 메시지 수:", len(get_history(histories, "방3")))
print("방 목록:", list(histories.keys()))

print()
print("[방1 내용]")
for message in get_history(histories, "방1"):
    print(message["role"], ":", message["content"])