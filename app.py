# AI Chat Studio Python - 함수로 정리한 챗봇

# ===== 함수 모음 (함수는 사용하기 전에, 위쪽에 만듭니다) =====

def get_answer(question):
    # 원래는 Claude가 답변을 만듭니다. 지금은 단어를 보고 고릅니다.
    question_lower = question.lower()

    if "안녕" in question:
        return "안녕하세요! 무엇을 도와드릴까요?"
    elif "비용" in question or "가격" in question:
        return "비용은 입력 Token과 출력 Token의 양으로 계산돼요."
    elif "hello" in question_lower:
        return "Hello! How can I help you?"
    else:
        return "아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다!"


def calculate_cost(input_tokens, output_tokens, input_price=0.10, output_price=0.50):
    # 예시 단가: 100만 Token당 달러 (실제 단가는 브랜치 15에서 다시 확인합니다)
    return (input_tokens * input_price + output_tokens * output_price) / 1000000


def add_message(messages, role, content):
    messages.append({"role": role, "content": content})


def show_messages(messages):
    for message in messages:
        if message["role"] == "user":
            print("사용자:", message["content"])
        else:
            print("AI:", message["content"])


# ===== 프로그램 시작 =====

print("AI Chat Studio Python에 오신 것을 환영합니다!")

name = input("이름을 입력하세요: ")

print(name, "님, 반갑습니다.")
print("대화를 끝내려면 '종료', 기록을 보려면 '기록'을 입력하세요.")

# 반복 전에 누적용 변수와 메시지 리스트를 만듭니다.
chat_count = 0
total_cost = 0
messages = []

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

    # 빈 입력이면 이번 바퀴만 건너뜁니다.
    if question == "":
        print("질문이 비어 있어요. 다시 입력해 주세요.")
        continue

    print("[1] 프로그램이 질문을 받았습니다:", question)

    # 2단계: 원래는 여기서 Claude 서버로 질문을 보냅니다.
    print("[2] (가짜) Claude 서버로 보냅니다...")

    # 3단계: 답변을 만듭니다.
    answer = get_answer(question)
    print("[3] 받은 답변:", answer)

    # 질문과 답변을 메시지 구조로 쌓습니다.
    add_message(messages, "user", question)
    add_message(messages, "assistant", answer)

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