import streamlit as st
from chatbot import get_answer, add_message, calculate_cost

st.title("AI Chat Studio Python")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "total_cost" not in st.session_state:
    st.session_state["total_cost"] = 0

question = st.text_input("AI에게 물어볼 말을 입력하세요")

if st.button("보내기"):
    question = question.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)
        cost = calculate_cost(len(question), len(answer))

        add_message(st.session_state["messages"], "user", question)
        add_message(st.session_state["messages"], "assistant", answer)
        st.session_state["total_cost"] = st.session_state["total_cost"] + cost

        st.write(f"이번 비용: ${cost:.8f}")

if st.button("대화 기록 지우기"):
    st.session_state["messages"] = []
    st.session_state["total_cost"] = 0
    st.write("대화 기록을 모두 지웠습니다.")

st.divider()
st.subheader("대화 기록")
st.write("메시지 개수:", len(st.session_state["messages"]))
st.write(f"누적 비용: ${st.session_state['total_cost']:.8f}")

if len(st.session_state["messages"]) == 0:
    st.write("아직 대화가 없어요. 위에서 질문을 보내 보세요.")
else:
    for message in st.session_state["messages"]:
        if message["role"] == "user":
            st.write("사용자:", message["content"])
        else:
            st.write("AI:", message["content"])