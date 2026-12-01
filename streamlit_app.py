import streamlit as st
from chatbot import get_answer, calculate_cost

st.title("AI Chat Studio Python")

question = st.text_input("AI에게 물어볼 말을 입력하세요")

if st.button("보내기"):
    question = question.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        answer = get_answer(question)
        cost = calculate_cost(len(question), len(answer))

        st.write("사용자:", question)
        st.write("AI:", answer)
        st.write(f"이번 비용: ${cost:.8f}")

st.divider()
st.subheader("예상 비용 계산기")

prices = {
    "예시 모델 A": {"input": 0.10, "output": 0.50},
    "예시 모델 B": {"input": 1.00, "output": 5.00},
}

model_name = st.selectbox("모델을 고르세요", list(prices.keys()))
in_tokens = st.slider("입력 Token 수", 0, 10000, 1000)
out_tokens = st.slider("출력 Token 수", 0, 10000, 1000)

price = prices[model_name]
calc_cost = calculate_cost(in_tokens, out_tokens, price["input"], price["output"])

st.write("선택한 모델:", model_name)
st.write(f"예상 비용: ${calc_cost:.8f}")