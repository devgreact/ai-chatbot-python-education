# LangChain 호출의 오류 처리 (터미널 실습)

import tomllib
import anthropic
from langchain_anthropic import ChatAnthropic

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

real_key = secrets["ANTHROPIC_API_KEY"]


def try_call(label, model, api_key):
    llm = ChatAnthropic(
        model=model,
        api_key=api_key,
        max_tokens=100,
        max_retries=0,
    )

    try:
        response = llm.invoke("안녕! 한 문장으로 인사해 줘.")
        print(f"[{label}] 성공: {response.text}")
    except anthropic.AuthenticationError:
        print(f"[{label}] 키가 올바르지 않아요.")
    except anthropic.NotFoundError:
        print(f"[{label}] 모델 이름을 찾을 수 없어요.")
    except anthropic.BadRequestError as e:
        print(f"[{label}] 요청이 잘못되었거나 사용 한도에 도달했어요. ({e.message})")
    except anthropic.APIConnectionError:
        print(f"[{label}] 서버에 연결하지 못했어요.")
    except anthropic.APIStatusError as e:
        print(f"[{label}] API 오류가 발생했어요. 상태 코드: {e.status_code}")


try_call("정상", "claude-haiku-5-5", real_key)
try_call("모델 이름 오류", "claude-haiku-5-5-x", real_key)
try_call("키 오류", "claude-haiku-5-5", "wrong-key")