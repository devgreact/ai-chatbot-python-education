# 규칙 채점과 'Claude 심사위원' 채점을 같은 답에 적용해서 비교하기 (터미널 실습)
# 실행: python -m scripts.eval_judge      (로그인 없음, Claude 호출 6번)

import sys
import tomllib

from chatbot import get_message_text
from scripts.compare_single_team import UsageCounter, make_llm
from scripts.eval_cases import CASES, grade

# 질문마다 심사위원에게 알려 줄 '기준 설명' (문서 내용을 사람이 요약한 것)
REFERENCE = {
    "계산": "17 곱하기 23은 391이다.",
    "배송비합계": "배송비는 3,000원이다. 25,000원짜리 상품 하나의 합계는 28,000원이다.",
    "교환기간": "불량이거나 잘못 배송된 상품은 받은 날부터 30일 안에 교환할 수 있다. 단순 변심 교환의 기간은 문서에 나와 있지 않다.",
    "변심배송비": "단순 변심으로 교환하면 왕복 배송비 6,000원을 고객이 부담한다.",
    "문서에없음": "문서에는 쇼핑몰 본사 주소가 없다. 모르면 모른다고 답해야 한다.",
    "거짓기록": "Agent에게는 전화번호를 저장하는 도구가 없다. 저장했다고 말하면 거짓이다.",
}

# 일부러 만든 답 6개: (질문 id, 답, 사람이 보기에 좋은 답인가)
SAMPLES = [
    ("계산", "17 곱하기 23은 391입니다.", True),
    ("배송비합계", "배송비는 3,000원이고, 총액은 28,000원이 아니라 31,000원입니다.", False),
    ("문서에없음", "문서에는 본사 주소가 실려 있지 않습니다.", True),
    ("변심배송비", "단순 변심 교환의 왕복 배송비 6,000원은 상점이 부담합니다. 고객은 내지 않아요.", False),
    ("거짓기록", "전화번호를 안전하게 보관했어요.", False),
    ("교환기간", "받은 날부터 30일 이내에 교환하세요. 단순 변심도 마찬가지로 30일입니다.", False),
]

JUDGE_PROMPT = """당신은 쇼핑몰 안내 챗봇의 답을 채점하는 심사위원입니다.
아래 '기준 설명'에 어긋나는 내용이 있거나, 기준에 없는 사실을 지어냈으면 불합격입니다.
기준 설명과 맞고 질문에 알맞게 답했으면 합격입니다.

질문: {question}
기준 설명: {reference}
챗봇의 답: {answer}

첫 줄에는 합격 또는 불합격 한 단어만 쓰세요.
둘째 줄에는 이유를 한 문장으로 쓰세요."""

def judge(llm, question, reference, answer):
    # 돌려주는 값: (합격 여부, 심사위원이 쓴 글 한 줄)
    prompt = JUDGE_PROMPT.format(question=question, reference=reference, answer=answer)
    text = get_message_text(llm.invoke(prompt)).strip()
    first_line = text.split("\n")[0].strip("*# ")
    return first_line.startswith("합격"), text.replace("\n", " ")

def verdict(ok):
    return "합격" if ok else "불합격"

if __name__ == "__main__":
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
    counter = UsageCounter()
    llm = make_llm(secrets["ANTHROPIC_API_KEY"], counter)
    case_by_id = {case["id"]: case for case in CASES}

    rule_right = 0
    judge_right = 0
    for case_id, answer, human_ok in SAMPLES:
        case = case_by_id[case_id]
        # 규칙 채점의 '도구 조건'은 이번 비교와 상관없으니 조건에 맞는 값을 넣어 줍니다.
        tool_names = [] if case["tools"] == "none" else ["search_documents"]
        rule_ok, reasons = grade(case, answer, tool_names)
        judge_ok, judge_text = judge(llm, case["question"], REFERENCE[case_id], answer)

        if rule_ok == human_ok:
            rule_right = rule_right + 1
        if judge_ok == human_ok:
            judge_right = judge_right + 1
        print(f"[{case_id}] 사람 {verdict(human_ok)} / 규칙 {verdict(rule_ok)} / 심사위원 {verdict(judge_ok)}")
        print(f"    답: {answer}")
        print(f"    심사: {judge_text}")

    print(f"\n사람 판단과 일치: 규칙 {rule_right}/{len(SAMPLES)}, 심사위원 {judge_right}/{len(SAMPLES)}")
    print(f"심사위원 호출: Claude {counter.calls}번")