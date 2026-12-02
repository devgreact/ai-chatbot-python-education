# anthropic 호출과 LangChain 호출 비교 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic
from chatbot import add_message, ask_claude, ask_langchain, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

api_key = secrets["ANTHROPIC_API_KEY"]

client = anthropic.Anthropic(api_key=api_key)
llm = ChatAnthropic(model="claude-haiku-5-5", api_key=api_key, max_tokens=1000)

system_prompt = "당신은 간결한 도우미입니다. 모든 답은 한 문장으로 합니다."
question = "파이썬 리스트가 뭔지 설명해 줘."

messages = []
add_message(messages, "user", question)

answer1, in1, out1 = ask_claude(client, messages, system_prompt)
answer2, in2, out2 = ask_langchain(llm, messages, system_prompt)

print("질문:", question)

print("\n[anthropic 직접 호출]")
print("답변:", answer1)
print(f"입력 {in1} Token, 출력 {out1} Token, 비용 ${calculate_cost(in1, out1):.8f}")

print("\n[LangChain 호출]")
print("답변:", answer2)
print(f"입력 {in2} Token, 출력 {out2} Token, 비용 ${calculate_cost(in2, out2):.8f}")