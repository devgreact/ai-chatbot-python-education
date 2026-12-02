# LangChain으로 Claude 첫 호출 (터미널 실습)
import tomllib
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)

response = llm.invoke("안녕! 한 문장으로 인사해 줘.")

print("답변:", response.text)
print("응답 종류:", type(response).__name__)
print("Token 정보:", response.usage_metadata)