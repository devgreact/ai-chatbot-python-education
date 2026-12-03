from langchain_anthropic import ChatAnthropic
import anthropic
import streamlit as st
from postgrest.exceptions import APIError
from supabase import create_client
from supabase_auth.errors import AuthError
from chatbot import (
    add_message,
    analyze_review,
    ask_about_images,
    ask_chain_stream,
    ask_claude_stream,
    ask_with_tools,
    auth_sign_in,
    auth_sign_out,
    auth_sign_up,
    build_system_prompt,
    calculate_cost,    
    check_images,
    db_delete_room,
    db_load_messages,
    db_save_message,    
    describe_api_error,
    generate_screen,
    limit_messages,
    make_review_llm,
    make_screen_llm,
    make_tool_llm,    
    MAX_IMAGE_BYTES,
    MAX_IMAGES,
    personas,
)

st.set_page_config(page_title="AI Chat Studio", page_icon="💬")

ROOM = "web"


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


client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

llm = ChatAnthropic(
    model="claude-haiku-5-5",
    api_key=st.secrets["ANTHROPIC_API_KEY"],
    max_tokens=1000,
)
review_llm = make_review_llm(llm)
tool_llm = make_tool_llm(llm)
screen_llm = make_screen_llm(
    ChatAnthropic(
        model="claude-haiku-5-5",
        api_key=st.secrets["ANTHROPIC_API_KEY"],
        max_tokens=2000,
    )
)

st.title("AI Chat Studio Python")
st.caption("Claude와 대화하는 챗봇입니다. 아래 입력창에 메시지를 입력해 대화를 시작해 보세요.")

# 방문자마다 Supabase 클라이언트를 하나씩 만듭니다. (모두가 함께 쓰면 로그인 상태가 섞입니다.)
if "supabase" not in st.session_state:
    st.session_state["supabase"] = create_client(
        st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_PUBLISHABLE_KEY"]
    )
supabase = st.session_state["supabase"]

if "user_id" not in st.session_state:
    st.session_state["user_id"] = None

if "email" not in st.session_state:
    st.session_state["email"] = ""

# 로그인하지 않았으면 로그인 화면만 보여 주고 여기서 멈춥니다.
if st.session_state["user_id"] is None:
    st.subheader("로그인")

    with st.form("login_form"):
        login_email = st.text_input("이메일")
        login_password = st.text_input("비밀번호 (6자 이상)", type="password")
        col_login, col_signup = st.columns(2)
        login_clicked = col_login.form_submit_button("로그인")
        signup_clicked = col_signup.form_submit_button("회원가입")

    if login_clicked or signup_clicked:
        if login_email.strip() == "" or login_password == "":
            st.error("이메일과 비밀번호를 모두 입력해 주세요.")
        else:
            try:
                if signup_clicked:
                    new_user_id = auth_sign_up(supabase, login_email.strip(), login_password)
                else:
                    new_user_id = auth_sign_in(supabase, login_email.strip(), login_password)
            except AuthError as e:
                st.error(f"로그인(가입)에 실패했어요: {e}")
            else:
                st.session_state["user_id"] = new_user_id
                st.session_state["email"] = login_email.strip()
                st.rerun()

    st.stop()

# 로그인한 뒤 처음 한 번, 내 대화 기록을 DB에서 불러옵니다.
if "messages" not in st.session_state:
    try:
        st.session_state["messages"] = db_load_messages(supabase, ROOM)
    except APIError as e:
        st.session_state["messages"] = []
        st.warning(f"기록을 불러오지 못했어요: {e}")

if "total_cost" not in st.session_state:
    st.session_state["total_cost"] = 0

if "total_input" not in st.session_state:
    st.session_state["total_input"] = 0

if "total_output" not in st.session_state:
    st.session_state["total_output"] = 0

with st.sidebar:
    st.caption(f"로그인: {st.session_state['email']}")

    if st.button("로그아웃"):
        auth_sign_out(supabase)
        st.session_state["user_id"] = None
        st.session_state["email"] = ""
        st.session_state.pop("messages", None)
        st.session_state["total_cost"] = 0
        st.session_state["total_input"] = 0
        st.session_state["total_output"] = 0
        st.rerun()

    mode = st.radio("화면", ["대화", "후기 분석", "화면 구성", "도구 사용", "이미지 질문"])

    st.header("챗봇 성격")
    persona_name = st.selectbox("성격을 고르세요", list(personas))

    engine = st.selectbox("엔진", ["Anthropic SDK", "LangChain"])

    limit_on = st.checkbox("기록 제한 사용", value=True)
    if limit_on:
        max_pairs = st.slider("보낼 최근 대화 수 (질문·답 쌍)", 1, 10, 3)
    else:
        max_pairs = None

    st.header("내 정보와 자료")
    user_name = st.text_input("내 이름 (선택)")
    reference = st.text_area("참고 자료 (선택)", height=150)
    st.caption(f"자료 글자 수: {len(reference)}")

    if len(reference) > 3000:
        st.warning("자료가 길면 질문할 때마다 비용이 커져요. 꼭 필요한 내용만 남겨 주세요.")

# 후기 분석 화면: 양식(Review)에 맞춰 정리된 결과를 칸으로 보여 줍니다.
if mode == "후기 분석":
    st.subheader("상품 후기 분석")
    review_text = st.text_area("후기를 붙여 넣으세요", height=150)

    if st.button("분석하기"):
        try:
            review, in_tokens, out_tokens, message = analyze_review(review_llm, review_text)
        except anthropic.APIError as e:
            st.error(f"Claude 호출 중 오류가 났어요: {e}")
        else:
            if review is None:
                st.warning(message)
            else:
                col_sentiment, col_score = st.columns(2)
                col_sentiment.metric("감정", review.sentiment)
                col_score.metric("점수", f"{review.score} / 5")

                st.write("**좋은 점**")
                if len(review.good_points) == 0:
                    st.caption("없음")
                for point in review.good_points:
                    st.write("- " + point)

                st.write("**아쉬운 점**")
                if len(review.bad_points) == 0:
                    st.caption("없음")
                for point in review.bad_points:
                    st.write("- " + point)

                st.caption(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")

    st.stop()

# 화면 구성: Claude가 쓴 주문서(Screen)를 숫자 칸, 목록, 표로 그립니다.
if mode == "화면 구성":
    st.subheader("화면 구성")
    st.caption("원하는 내용을 적으면 Claude가 숫자 칸, 목록, 표로 화면을 구성해 줍니다.")
    screen_request = st.text_area("무엇을 보여 드릴까요?", height=120)

    if st.button("화면 만들기"):
        try:
            screen, in_tokens, out_tokens, message = generate_screen(screen_llm, screen_request)
        except anthropic.APIError as e:
            st.error(f"Claude 호출 중 오류가 났어요: {e}")
        else:
            if screen is None:
                st.warning(message)
            else:
                render_screen(screen)
                if message != "":
                    st.info(message)
                st.caption(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")

    st.stop()

# 도구 사용: Claude가 부탁한 도구를 우리가 실행하고, 결과를 본 Claude가 답합니다.
if mode == "도구 사용":
    st.subheader("도구 사용")
    st.caption("곱셈이나 글자 수 세기처럼 도구가 필요한 질문을 해 보세요.")
    tool_question = st.text_area("무엇이 궁금하세요?", height=100)

    if st.button("물어보기"):
        if tool_question.strip() == "":
            st.warning("질문이 비어 있어요.")
        else:
            try:
                answer, steps, in_tokens, out_tokens = ask_with_tools(tool_llm, tool_question.strip())
            except anthropic.APIError as e:
                st.error(f"Claude 호출 중 오류가 났어요: {e}")
            else:
                if len(steps) == 0:
                    st.caption("이 질문에는 도구를 쓰지 않았어요.")
                else:
                    st.write("**실행한 도구**")
                   
                    for step in steps:
                        line = f"- 바퀴 {step['round']}: `{step['name']}({step['args']})` → "
                        if step["ok"]:
                            st.write(line + step["result"])
                        else:
                            st.write(line + "(실패) " + step["result"])
                            
                st.write("**답**")
                st.write(answer)
                st.caption(f"입력 {in_tokens} Token, 출력 {out_tokens} Token")

    st.stop()

# 이미지 질문: 올린 이미지를 Claude가 보고 질문에 답합니다. (이미지는 저장하지 않습니다.)
if mode == "이미지 질문":
    st.subheader("이미지 질문")
    st.caption("그림이나 사진을 올리고 질문하면 Claude가 이미지를 보고 답합니다. 올린 이미지는 저장하지 않아요.")
    st.caption(
        f"한 번에 {MAX_IMAGES}장까지, 한 장에 {MAX_IMAGE_BYTES // (1024 * 1024)}MB까지 올릴 수 있어요. "
        "(PNG, JPEG, GIF, WebP)"
    )

    uploaded_files = st.file_uploader(
        "이미지를 올리세요 (여러 장 가능)",
        type=["png", "jpg", "jpeg", "gif", "webp"],
        accept_multiple_files=True,
    )

    for uploaded in uploaded_files:
        st.image(uploaded, caption=uploaded.name, width=200)

    image_question = st.text_area("이미지에 대해 무엇이 궁금하세요?", height=100)

    if st.button("이미지에 대해 물어보기"):
        if len(uploaded_files) == 0:
            st.warning("이미지를 먼저 올려 주세요.")
        elif image_question.strip() == "":
            st.warning("질문이 비어 있어요.")
        else:
            files = []
            for uploaded in uploaded_files:
                files.append((uploaded.name, uploaded.getvalue()))

            images, problems = check_images(files)

            if len(problems) > 0:
                for problem in problems:
                    st.warning(problem)
                st.info("문제를 해결하고 다시 시도해 주세요. 방금 질문은 보내지 않았어요.")
            else:
                try:
                    with st.spinner("이미지를 보는 중이에요..."):
                        text, in_tokens, out_tokens = ask_about_images(
                            client, images, image_question.strip()
                        )
                except anthropic.APIError as e:
                    st.error(describe_api_error(e))
                else:
                    st.write("**답**")
                    st.write(text)
                    st.caption(f"이미지 {len(images)}장, 입력 {in_tokens} Token, 출력 {out_tokens} Token")

    st.stop()
    
# 지난 대화를 먼저 그립니다.
for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

prompt = st.chat_input("메시지를 입력하세요")

# 새 질문은 지난 대화 아래에서 처리합니다.
if prompt:
    question = prompt.strip()

    if question == "":
        st.write("질문이 비어 있어요. 다시 입력해 주세요.")
    else:
        add_message(st.session_state["messages"], "user", question)

        with st.chat_message("user"):
            st.write(question)

        system_prompt = build_system_prompt(
            personas[persona_name], user_name.strip(), reference.strip()
        )
        usage = {}
        answer = ""
        error_message = ""

        try:
            with st.chat_message("assistant"):

                to_send = limit_messages(st.session_state.messages, max_pairs)

                if engine == "LangChain":
                    stream = ask_chain_stream(llm, to_send, system_prompt, usage=usage)
                else:
                    stream = ask_claude_stream(client, to_send, system_prompt, usage=usage)

                answer = st.write_stream(stream)

        except anthropic.AuthenticationError:
            error_message = "키가 올바르지 않아요. secrets.toml의 키를 확인해 주세요."
        except anthropic.NotFoundError:
            error_message = "모델 이름을 찾을 수 없어요. 모델 이름을 확인해 주세요."
        except anthropic.BadRequestError as e:
            error_message = f"요청이 잘못되었거나 사용 한도에 도달했어요. ({e.message})"
        except anthropic.APIConnectionError:
            error_message = "서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요."
        except anthropic.APIStatusError as e:
            error_message = f"API 오류가 발생했어요. 상태 코드: {e.status_code}"

        if error_message != "":
            st.session_state["messages"].pop()
            st.error(error_message + " 방금 질문은 취소되었습니다.")
        elif answer == "":
            st.session_state["messages"].pop()
            st.warning("답이 비어 있어요. 방금 질문은 취소되었습니다.")
        else:
            add_message(st.session_state["messages"], "assistant", answer)

            try:
                db_save_message(supabase, st.session_state["user_id"], ROOM, "user", question)
                db_save_message(supabase, st.session_state["user_id"], ROOM, "assistant", answer)
            except APIError as e:
                st.warning(f"DB 저장에 실패했어요. 이 대화는 다음에 불러오지 못할 수 있어요: {e}")

            cost = calculate_cost(usage["input_tokens"], usage["output_tokens"])
            st.session_state["total_cost"] = st.session_state["total_cost"] + cost
            st.session_state["total_input"] = st.session_state["total_input"] + usage["input_tokens"]
            st.session_state["total_output"] = st.session_state["total_output"] + usage["output_tokens"]

with st.sidebar:
    st.header("대화 정보")

    if st.button("대화 기록 지우기"):
        try:
            db_delete_room(supabase, ROOM)
        except APIError as e:
            st.error(f"기록을 지우지 못했어요: {e}")
        else:
            st.session_state["messages"] = []
            st.session_state["total_cost"] = 0
            st.session_state["total_input"] = 0
            st.session_state["total_output"] = 0
            st.rerun()

    col1, col2 = st.columns(2)
    col1.metric("메시지 개수", len(st.session_state["messages"]))
    col2.metric("누적 비용", f"${st.session_state['total_cost']:.8f}")

    st.write(f"누적 입력 Token: {st.session_state['total_input']}")
    st.write(f"누적 출력 Token: {st.session_state['total_output']}")
    st.caption("새로고침(F5)하면 로그인이 풀립니다. 대화는 저장되어 있어서 다시 로그인하면 불러옵니다.")