import tomllib
import anthropic
from chatbot import add_message, ask_claude_stream, calculate_cost

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

messages = []
add_message(messages, "user", "파이썬을 배우면 좋은 점을 세 가지만 알려줘.")

usage = {}

print("Claude: ", end="")

full_text = ""
for piece in ask_claude_stream(client, messages, usage=usage):
    print(piece, end="", flush=True)
    full_text = full_text + piece

print()

in_tokens = usage["input_tokens"]
out_tokens = usage["output_tokens"]
cost = calculate_cost(in_tokens, out_tokens)

print(f"\n전체 글자 수: {len(full_text)}")
print(f"입력 {in_tokens} Token, 출력 {out_tokens} Token, 비용 ${cost:.8f}")