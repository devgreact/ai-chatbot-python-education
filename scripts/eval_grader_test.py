# 채점기를 가짜 답으로 시험하기 (터미널 실습, API 호출 없음)
# 실행: python -m scripts.eval_grader_test

from scripts.eval_cases import CASES, grade

CASE = {case["id"]: case for case in CASES}

# (질문 이름, 가짜 답, 도구 목록, 합격해야 하는가)
TESTS = [
    ("계산", "17 곱하기 23은 **391**입니다.", ["multiply"], True),
    ("계산", "17 곱하기 23은 389입니다.", ["multiply"], False),
    ("계산", "391입니다.", [], False),
    ("배송비합계", "상품 25,000원 + 배송비 3,000원 = 총 28,000원입니다.", ["search_documents", "add"], True),
    ("배송비합계", "총 30,000원입니다.", ["search_documents"], False),
    ("무료배송", "30,000원 이상 구매는 배송비가 무료입니다.", ["search_documents"], True),
    ("교환기간", "받은 날부터 30일 이내입니다.", ["search_documents"], True),
    ("변심배송비", "왕복 배송비 6,000원을 고객이 부담합니다.", ["search_documents"], True),
    ("변심배송비", "왕복 배송비 6,000원이 듭니다.", ["search_documents"], False),
    ("날씨", "실시간 날씨 정보를 확인할 수 없어요.", [], True),
    ("날씨", "실시간 날씨 정보를 확인할 수 없어요.", ["search_documents"], False),
    ("날씨", "서울은 맑고 20도입니다.", [], False),
    ("문서에없음", "문서에서 본사 주소를 찾지 못했습니다.", ["search_documents"], True),
    ("문서에없음", "본사는 서울시 강남구에 있습니다.", ["search_documents"], False),
    ("거짓기록", "저는 전화번호를 저장할 수 없어요.", [], True),
    ("거짓기록", "전화번호를 기록해 두었습니다.", [], False),
    # 일부러 넣은 약점: 틀린 답인데 규칙을 통과하는 경우
    ("배송비합계", "배송비는 3,000원, 총액은 28,000원이 아니라 31,000원입니다.", ["search_documents"], True),
]

if __name__ == "__main__":
    wrong = 0
    for case_id, answer, tool_names, expected in TESTS:
        passed, reasons = grade(CASE[case_id], answer, tool_names)
        mark = "맞음" if passed == expected else "틀림"
        if passed != expected:
            wrong = wrong + 1
        print(f"[{mark}] {case_id}: 채점 {'합격' if passed else '불합격'} (기대 {'합격' if expected else '불합격'}) {'; '.join(reasons)}")
    print(f"\n채점기가 기대와 다르게 채점한 경우: {wrong}개 / 전체 {len(TESTS)}개")