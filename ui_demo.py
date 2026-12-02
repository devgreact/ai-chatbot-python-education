# 주문서(Screen)를 화면으로 그리는 렌더러 (Streamlit 실습, API 호출 없음)

import streamlit as st
from ui_blocks import Screen

st.set_page_config(page_title="화면 블록 연습", page_icon="🧩")


def render_block(block):
    if block.type == "metric":
        st.metric(block.label, block.value)
    elif block.type == "list":
        st.write("**" + block.title + "**")
        for item in block.items:
            st.write("- " + item)
    elif block.type == "table":
        rows = []
        for row in block.rows:
            rows.append(dict(zip(block.columns, row)))
        st.table(rows)


def render_screen(screen):
    st.subheader(screen.title)
    for block in screen.blocks:
        render_block(block)


samples = {
    "이번 주 지출": {
        "title": "이번 주 지출",
        "blocks": [
            {"type": "metric", "label": "총 지출", "value": "8만 원"},
            {
                "type": "table",
                "columns": ["항목", "금액"],
                "rows": [["식비", "5만 원"], ["교통비", "2만 원"], ["커피", "1만 원"]],
            },
            {"type": "list", "title": "메모", "items": ["식비가 가장 큼", "커피를 줄이면 좋음"]},
        ],
    },
    "오늘 할 일": {
        "title": "오늘 할 일",
        "blocks": [
            {"type": "metric", "label": "남은 일", "value": "3개"},
            {"type": "list", "title": "목록", "items": ["README 쓰기", "커밋하기", "산책하기"]},
        ],
    },
}

st.title("화면 블록 연습")
choice = st.radio("예시 주문서를 고르세요", list(samples))

screen = Screen.model_validate(samples[choice])
render_screen(screen)

with st.expander("주문서(JSON) 보기"):
    st.json(screen.model_dump())