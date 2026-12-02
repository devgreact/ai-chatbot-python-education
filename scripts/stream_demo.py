# st.write_stream 연습 (Claude 없이 가짜 Generator 사용)

import time
import streamlit as st

def type_out(text):
    for character in text:
        time.sleep(0.03)
        yield character

st.title("write_stream 연습")

if st.button("흘려보내기"):
    with st.chat_message("assistant"):
        result = st.write_stream(type_out("안녕하세요! 글자가 하나씩 흘러나오는 말풍선이에요."))

    st.write("돌려받은 글:", result)
    st.write("글자 수:", len(result))