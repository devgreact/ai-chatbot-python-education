# AI Chat Studio Python - 가짜 챗봇 (AI 연결 전)

print("AI Chat Studio Python에 오신 것을 환영합니다!")

# 사용자가 입력한 이름을 name 이라는 변수에 저장합니다.
name = input("이름을 입력하세요: ")

print(name, "님, 반갑습니다.")
print("앞으로 이 프로그램을 AI 챗봇으로 키워 나갑니다.")

# ----- 챗봇 흐름 체험 (진짜 AI 연결 전이라 가짜 답변을 사용합니다) -----

# 1단계: 사용자의 질문을 받습니다.
question = input("AI에게 물어볼 말을 입력하세요: ")
print("[1] 프로그램이 질문을 받았습니다:", question)

# 2단계: 원래는 여기서 Claude 서버로 질문을 보냅니다.
print("[2] (가짜) Claude 서버로 보냅니다...")

# 3단계: 원래는 Claude가 만든 답변을 받습니다. 지금은 미리 적어 둔 글을 씁니다.
answer = "저는 아직 진짜 AI가 아니에요. 곧 Claude와 연결될 예정입니다!"
print("[3] 받은 답변:", answer)