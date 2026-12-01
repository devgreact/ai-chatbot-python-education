import streamlit as st
from chatbot import get_answer, add_message, calculate_cost

st.set_page_config(page_title="AI Chat Studio", page_icon="💬")

st.title("AI Chat Studio Python")
st.caption("규칙표로 답하는 연습용 챗봇입니다. 곧 진짜 Claude와 연결됩니다.")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "total_cost" not in st.session_state:
    st.session_state["total_cost"] = 0

prompt = st.chat_input("메시지를 입력하세요")

if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)
        cost = calculate_cost(len(question), len(answer))

        add_message(st.session_state["messages"], "user", question)
        add_message(st.session_state["messages"], "assistant", answer)
        st.session_state["total_cost"] = st.session_state["total_cost"] + cost

with st.sidebar:
    st.header("대화 정보")

    if st.button("대화 기록 지우기"):
        st.session_state["messages"] = []
        st.session_state["total_cost"] = 0

    st.caption("새로고침(F5)하면 대화가 사라집니다.")

col1, col2 = st.columns(2)
col1.metric("메시지 개수", len(st.session_state["messages"]))
col2.metric("누적 비용", f"${st.session_state['total_cost']:.8f}")

if len(st.session_state["messages"]) == 0:
    st.info("아래 입력창에 메시지를 입력해 대화를 시작해 보세요.")

for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])