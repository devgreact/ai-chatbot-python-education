# AI Chat Studio Python - 가짜 챗봇 + 예상 비용 계산

print("AI Chat Studio Python에 오신 것을 환영합니다!")

# 사용자가 입력한 이름을 name 이라는 변수에 저장합니다.
name = input("이름을 입력하세요: ")

print(name, "님, 반갑습니다.")
print("앞으로 이 프로그램을 AI 챗봇으로 키워 나갑니다.")

# ----- 챗봇 흐름 체험 (진짜 AI 연결 전이라 가짜 답변을 사용합니다) -----

# 1단계: 사용자의 질문을 받습니다.
question = input("AI에게 물어볼 말을 입력하세요: ")
question = question.strip()  # 앞뒤 공백을 지웁니다.
print("[1] 프로그램이 질문을 받았습니다:", question)

# 2단계: 원래는 여기서 Claude 서버로 질문을 보냅니다.
print("[2] (가짜) Claude 서버로 보냅니다...")

# 3단계: 원래는 Claude가 만든 답변을 받습니다. 지금은 미리 적어 둔 글을 씁니다.
# answer = "저는 아직 진짜 AI가 아니에요. 곧 Claude와 연결될 예정입니다!"
# print("[3] 받은 답변:", answer)

# 3단계: 원래는 Claude가 답변을 만듭니다. 지금은 질문 속 단어를 보고 답변을 고릅니다.
question_lower = question.lower()  # 영어 대소문자를 맞추기 위해 소문자로 바꿉니다.

if question == "":
    answer = "질문이 비어 있어요. 다시 입력해주세요."
elif "안녕" in question:
    answer = "안녕하세요. 무엇을 도와드릴까요?"
elif "비용" in question:
    answer = "비용은 입력 Token 과 출력 Token의 양으로 계산되요."
elif "hello" in question_lower:
    answer = "Hello! How can I help you?"
else:
    answer = "아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다."

print("[3] 받은 답변:", answer)

# ----- 예상 비용 계산 -----

# 교육용 가정: 글자 수 = Token 수 (실제 Token 수와는 다를 수 있습니다)
input_tokens = len(question)
output_tokens = len(answer)

# 예시 단가: 100만 Token당 달러 (실제 단가는 브랜치 15에서 다시 확인합니다)
input_price = 0.10
output_price = 0.50

cost = (input_tokens * input_price + output_tokens * output_price) / 1000000

print(f"입력 Token(추정): {input_tokens}")
print(f"출력 Token(추정): {output_tokens}")
print(f"예상 비용: ${cost:.8f}")