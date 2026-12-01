# AI Chat Studio Python - 터미널 챗봇 (화면 담당)

from chatbot import get_answer, calculate_cost, add_message, save_messages, load_messages

# ===== 화면에 보여 주는 함수 =====

def show_messages(messages):
    for message in messages:
        if message["role"] == "user":
            print("사용자:", message["content"])
        else:
            print("AI:", message["content"])


def show_help():
    print("----- 사용 방법 -----")
    print("도움말 : 사용 방법을 보여 줍니다.")
    print("기록   : 지금까지의 대화를 보여 줍니다.")
    print("최근   : 가장 최근 대화 한 쌍만 보여 줍니다.")
    print("초기화 : 대화 기록을 모두 지웁니다.")
    print("계산   : Token 수를 입력해 예상 비용을 계산합니다.")
    print("종료   : 프로그램을 끝냅니다.")


# ===== 프로그램 시작 =====

print("AI Chat Studio Python에 오신 것을 환영합니다!")

name = input("이름을 입력하세요: ")
name = name.strip()

# 이름이 비어 있으면 값이 들어올 때까지 다시 묻습니다.
while name == "":
    print("이름을 비워 둘 수 없어요.")
    name = input("이름을 입력하세요: ")
    name = name.strip()

print(name, "님, 반갑습니다.")
print("사용 방법을 보려면 '도움말'을 입력하세요.")

# 반복 전에 누적용 변수와 메시지 리스트를 만듭니다.
chat_count = 0
total_cost = 0
messages = load_messages()

if len(messages) > 0:
    print(f"이전 대화 기록 {len(messages)}개를 불러왔어요.")

save_messages(messages)

while True:
    # 1단계: 사용자의 질문을 받습니다.
    question = input("\nAI에게 물어볼 말을 입력하세요: ")
    question = question.strip()

    # 종료 입력이면 반복 전체를 끝냅니다.
    if question == "종료":
        break

    # 기록 입력이면 지금까지의 메시지를 보여 주고 이번 바퀴를 건너뜁니다.
    if question == "기록":
        print("----- 대화 기록 -----")
        show_messages(messages)
        print(f"기록 개수: {len(messages)}")
        continue

    # 도움말 입력이면 사용 방법을 보여 주고 이번 바퀴를 건너뜁니다.
    if question == "도움말":
        show_help()
        continue

    # 최근 입력이면 마지막 메시지 2개(질문과 답변 한 쌍)만 보여 줍니다.
    if question == "최근":
        print("----- 최근 대화 -----")
        show_messages(messages[-2:])
        continue

    # 초기화 입력이면 대화 기록을 비우고 이번 바퀴를 건너뜁니다.
    if question == "초기화":
        messages = []
        save_messages(messages)
        print("대화 기록을 모두 지웠습니다.")
        continue

    # 계산 입력이면 Token 수를 직접 입력받아 예상 비용을 계산합니다.
    if question == "계산":
        try:
            in_tokens = int(input("입력 Token 수: "))
            out_tokens = int(input("출력 Token 수: "))
            print(f"예상 비용: ${calculate_cost(in_tokens, out_tokens):.8f}")
        except ValueError:
            print("숫자로 입력해 주세요.")
        continue

    # 빈 입력이면 이번 바퀴만 건너뜁니다.
    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    print("[1] 프로그램이 질문을 받았습니다:", question)

    # 2단계: 원래는 여기서 Claude 서버로 질문을 보냅니다.
    print("[2] (가짜) Claude 서버로 보냅니다...")

    # 3단계: 답변을 만듭니다. (chatbot.py의 함수)
    answer = get_answer(question)
    print("[3] 받은 답변:", answer)

    # 질문과 답변을 메시지 구조로 쌓습니다. (chatbot.py의 함수)
    add_message(messages, "user", question)
    add_message(messages, "assistant", answer)
    save_messages(messages)

    # 교육용 가정: 글자 수 = Token 수 (실제 Token 수와는 다를 수 있습니다)
    cost = calculate_cost(len(question), len(answer))

    # 누적합니다.
    chat_count = chat_count + 1
    total_cost = total_cost + cost

    print(f"이번 비용: ${cost:.8f}")
    print(f"누적 비용: ${total_cost:.8f}")

# 반복이 끝난 뒤 요약을 보여 줍니다.
print("\n----- 대화 종료 -----")
print(name, "님, 안녕히 가세요!")
print(f"총 대화 횟수: {chat_count}")
print(f"저장된 메시지 개수: {len(messages)}")
print(f"총 누적 비용: ${total_cost:.8f}")