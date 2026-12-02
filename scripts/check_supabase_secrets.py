# Supabase 연결 정보의 형식 점검 (값은 출력하지 않음)

import tomllib

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

url = secrets.get("SUPABASE_URL", "")
key = secrets.get("SUPABASE_PUBLISHABLE_KEY", "")

if url == "":
    print("SUPABASE_URL: 비어 있어요. secrets.toml에 추가해 주세요.")
elif url.startswith("https://") and url.endswith(".supabase.co"):
    print("SUPABASE_URL: OK")
else:
    print("SUPABASE_URL: 형식이 이상해요. https://...supabase.co 모양이어야 합니다.")

if key == "":
    print("SUPABASE_PUBLISHABLE_KEY: 비어 있어요. secrets.toml에 추가해 주세요.")
elif key.startswith("sb_secret_"):
    print("SUPABASE_PUBLISHABLE_KEY: 위험! secret 키입니다. 지금은 publishable 키를 넣어 주세요.")
elif key.startswith("sb_publishable_"):
    print("SUPABASE_PUBLISHABLE_KEY: OK (publishable 키 형식)")
else:
    print("SUPABASE_PUBLISHABLE_KEY: 형식을 알 수 없어요. sb_publishable_ 로 시작하는 키인지 확인해 주세요.")