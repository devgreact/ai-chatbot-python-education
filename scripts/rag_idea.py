# RAG 아이디어: 문서 없이 물을 때 vs 문서를 붙여 물을 때 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import get_message_text

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=500,
)

# 우리 가게의 규정 문서입니다. (가상의 내용)
document = """[초록상점 환불 규정]
1. 상품을 받은 날부터 14일 안에 환불을 신청할 수 있습니다.
2. 포장을 뜯지 않은 상품만 환불됩니다.
3. 환불 신청은 고객센터 채팅으로만 받습니다.
4. 환불 금액은 신청 후 3영업일 안에 돌려드립니다."""

question1 = "초록상점에서 산 물건은 며칠 안에 환불할 수 있어요?"
question2 = "초록상점 배송비는 얼마예요?"


def ask(prompt):
    try:
        reply = llm.invoke(prompt)
    except anthropic.APIError as e:
        return f"Claude 호출 중 오류가 났어요: {e}"
    return get_message_text(reply)


print("[1] 문서 없이 물어보기 (맨손 시험)")
print("질문:", question1)
print("답:", ask(question1))

print("\n[2] 문서를 붙여서 물어보기 (오픈북 시험)")
for question in [question1, question2]:
    prompt = f"""아래 [문서]의 내용만 보고 [질문]에 답해 주세요.
문서에 없는 내용이면 '문서에 없어요'라고만 답해 주세요.

[문서]
{document}

[질문]
{question}"""
    print("질문:", question)
    print("답:", ask(prompt))