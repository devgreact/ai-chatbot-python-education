# Claude 호출과 오류 처리 (터미널 실습)

import tomllib
import anthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = anthropic.Anthropic(api_key=secrets["ANTHROPIC_API_KEY"])

try:
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=200,
        messages=[
            {"role": "user", "content": "안녕! 한 문장으로 인사해 줘."},
        ],
    )
    answer = ""
    for block in response.content:
        if block.type == "text":
            answer = answer + block.text
    print("답변:", answer)
except anthropic.AuthenticationError:
    print("키가 올바르지 않아요. secrets.toml의 키를 확인해 주세요.")
except anthropic.NotFoundError:
    print("모델 이름을 찾을 수 없어요. model 값을 확인해 주세요.")
except anthropic.BadRequestError as e:
    print("요청이 잘못되었거나 사용 한도에 도달했어요.")
    print("자세한 내용:", e.message)
except anthropic.APIConnectionError:
    print("서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요.")
except anthropic.APIStatusError as e:
    print(f"API 오류가 발생했어요. 상태 코드: {e.status_code}")