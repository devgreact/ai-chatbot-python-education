# AI Chat Studio Python - 챗봇 기능 모음 (모듈)
import os
import base64
import io
from PIL import Image

from google import genai
from google.genai import types

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from datetime import datetime as DateTime, timedelta, timezone

from typing import Any, Literal, TypedDict
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware, PIIMiddleware, after_agent, wrap_tool_call
from langgraph.errors import GraphRecursionError
from langchain_core.callbacks import BaseCallbackHandler

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import json
from datetime import datetime
import anthropic


# ===== 답변 규칙표 (위에 적은 규칙이 먼저 적용됩니다) =====

answer_rules = {
    "안녕": "안녕하세요! 무엇을 도와드릴까요?",
    "비용": "비용은 입력 Token과 출력 Token의 양으로 계산돼요.",
    "가격": "비용은 입력 Token과 출력 Token의 양으로 계산돼요.",
    "hello": "Hello! How can I help you?",
    "토큰": "Token은 AI가 글을 나누는 작은 조각이에요.",
}

default_answer = "아직 잘 모르는 질문이에요. 곧 진짜 Claude와 연결될 예정입니다!"


# ===== 함수 모음 =====

def get_answer(question):
    # 원래는 Claude가 답변을 만듭니다. 지금은 규칙표에서 키워드를 찾아 고릅니다.
    question_lower = question.lower()

    for keyword, reply in answer_rules.items():
        if keyword in question_lower:
            return reply

    return default_answer


def calculate_cost(input_tokens, output_tokens, input_price=0.10, output_price=0.50):
        # 단가: 100만 Token당 달러. Claude Haiku 5.5의 입력 100,000 Token 이하 구간 기준 (공식 가격 문서에서 확인)
    return (input_tokens * input_price + output_tokens * output_price) / 1000000


def add_message(messages, role, content):
    messages.append({"role": role, "content": content})


def get_now_text():
    now = datetime.now()
    return now.strftime("%Y/%m/%d %H:%M")

def save_messages(messages, filename="chat_history.json"):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(messages, file, ensure_ascii=False, indent=2)


def load_messages(filename="chat_history.json"):
    # 파일이 없거나 내용이 올바른 JSON이 아니면 빈 기록으로 시작합니다.
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []

def ask_claude(client, messages, system_prompt=""):
    if system_prompt == "":
        response = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=1000,
            messages=messages,
        )
    else:
        response = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=1000,
            system=system_prompt,
            messages=messages,
        )

    # content에는 생각 블록 등이 섞일 수 있으므로 글(text) 블록만 이어 붙입니다.
    text = ""
    for block in response.content:
        if block.type == "text":
            text = text + block.text

    return text, response.usage.input_tokens, response.usage.output_tokens

personas = {
    "기본 챗봇": "",
    "파이썬 선생님": """당신은 파이썬을 처음 배우는 초등학생을 가르치는 친절한 선생님입니다.
규칙:
1. 답은 최대 세 문장으로 합니다.
2. 어려운 용어에는 일상 속 비유를 하나 들어 설명합니다.
3. 마지막 문장은 학생에게 하는 질문으로 끝냅니다.""",
    "영어 단어 선생님": """당신은 영어 단어 선생님입니다.
사용자가 영어 단어를 말하면 아래 세 줄 형식으로만 답합니다.
뜻: (한국어 뜻)
예문: (영어 예문 한 개)
번역: (예문의 한국어 번역)

예시:
사용자: apple
답변:
뜻: 사과
예문: I eat an apple every morning.
번역: 나는 매일 아침 사과를 먹는다.""",
    "간결한 도우미": "당신은 간결한 도우미입니다. 모든 답은 두 문장 이내로, 핵심만 말합니다.",
}

def build_system_prompt(base_prompt, user_name="", reference=""):
    parts = []

    if base_prompt != "":
        parts.append(base_prompt)

    parts.append("현재 시각: " + get_now_text())

    if user_name != "":
        parts.append("사용자 이름: " + user_name)

    if reference != "":
        parts.append(
            "[자료]\n"
            + reference
            + '\n(자료에 없는 내용은 추측하지 말고 "자료에 없어서 알 수 없어요."라고 답합니다.)'
        )

    return "\n\n".join(parts)

def ask_claude_stream(client, messages, system_prompt="", usage=None):
    if system_prompt == "":
        stream_manager = client.messages.stream(
            model="claude-haiku-5-5",
            max_tokens=1000,
            messages=messages,
        )
    else:
        stream_manager = client.messages.stream(
            model="claude-haiku-5-5",
            max_tokens=1000,
            system=system_prompt,
            messages=messages,
        )

    with stream_manager as stream:
        for text in stream.text_stream:
            yield text

        # 스트리밍이 끝난 뒤에 완성된 응답에서 Token 수를 꺼내 usage에 채워 넣습니다.
        if usage is not None:
            final_message = stream.get_final_message()
            usage["input_tokens"] = final_message.usage.input_tokens
            usage["output_tokens"] = final_message.usage.output_tokens

def ask_langchain(llm, messages, system_prompt=""):
    if system_prompt == "":
        full_messages = messages
    else:
        full_messages = [{"role": "system", "content": system_prompt}] + messages

    response = llm.invoke(full_messages)

    usage = response.usage_metadata
    return response.text, usage["input_tokens"], usage["output_tokens"]


chat_prompt = ChatPromptTemplate.from_messages([
    ("system", "{system_prompt}"),
    MessagesPlaceholder("history"),
])


def ask_chain(llm, messages, system_prompt=""):
    if system_prompt == "":
        system_prompt = "당신은 도움이 되는 도우미입니다."

    chain = chat_prompt | llm
    response = chain.invoke({"system_prompt": system_prompt, "history": messages})

    usage = response.usage_metadata
    return response.text, usage["input_tokens"], usage["output_tokens"]

def ask_chain_stream(llm, messages, system_prompt="", usage=None):
    if system_prompt == "":
        system_prompt = "당신은 도움이 되는 도우미입니다."

    chain = chat_prompt | llm
    full = None

    for chunk in chain.stream({"system_prompt": system_prompt, "history": messages}):
        if chunk.text != "":
            yield chunk.text

        if full is None:
            full = chunk
        else:
            full = full + chunk

    if usage is not None and full is not None:
        usage["input_tokens"] = full.usage_metadata["input_tokens"]
        usage["output_tokens"] = full.usage_metadata["output_tokens"]

def get_history(histories, session_id):
    if session_id not in histories:
        histories[session_id] = []
    return histories[session_id]

def limit_messages(messages, max_pairs):
    if max_pairs is None:
        return messages

    keep = max_pairs * 2 + 1

    if len(messages) <= keep:
        return messages

    return messages[-keep:]

def db_save_message(supabase, user_id, room, role, content):
    row = {"user_id": user_id, "room": room, "role": role, "content": content}
    response = supabase.table("messages").insert(row).execute()
    return response.data[0]["id"]


def db_load_messages(supabase, room):
    response = (
        supabase.table("messages")
        .select("role, content")
        .eq("room", room)
        .order("id")
        .execute()
    )
    return response.data


def db_delete_room(supabase, room):
    response = supabase.table("messages").delete().eq("room", room).execute()
    return len(response.data)

def auth_sign_up(supabase, email, password):
    response = supabase.auth.sign_up({"email": email, "password": password})
    return response.user.id


def auth_sign_in(supabase, email, password):
    response = supabase.auth.sign_in_with_password({"email": email, "password": password})
    return response.user.id


def auth_sign_out(supabase):
    supabase.auth.sign_out()

class Review(BaseModel):
    """상품 후기 분석 결과"""

    sentiment: Literal["긍정", "부정", "중립"] = Field(description="후기 전체의 감정")
    score: int = Field(description="만족도 점수. 1(매우 불만)부터 5(매우 만족)까지", ge=1, le=5)
    good_points: list[str] = Field(description="후기에서 좋다고 한 점들. 없으면 빈 목록")
    bad_points: list[str] = Field(description="후기에서 아쉽다고 한 점들. 없으면 빈 목록")


def make_review_llm(llm):
    return llm.with_structured_output(Review, include_raw=True)


def analyze_review(review_llm, text):
    # 돌려주는 값: (분석 결과 또는 None, 입력 Token, 출력 Token, 안내 글)
    if text.strip() == "":
        return None, 0, 0, "후기가 비어 있어요."

    result = review_llm.invoke(f"다음 상품 후기를 분석해 주세요.\n\n후기: {text}")

    usage = result["raw"].usage_metadata
    in_tokens = usage["input_tokens"]
    out_tokens = usage["output_tokens"]

    if result["parsing_error"] is not None:
        return None, in_tokens, out_tokens, f"양식에 맞지 않는 답이 왔어요: {result['parsing_error']}"

    return result["parsed"], in_tokens, out_tokens, ""

class Metric(BaseModel):
    """큰 숫자 칸 하나"""

    type: Literal["metric"]
    label: str = Field(description="칸 이름. 예: 총 지출")
    value: str = Field(description="보여 줄 값. 예: 8만 원")


class BulletList(BaseModel):
    """글머리 목록"""

    type: Literal["list"]
    title: str = Field(description="목록 제목")
    items: list[str] = Field(description="목록의 항목들")


class Table(BaseModel):
    """표"""

    type: Literal["table"]
    columns: list[str] = Field(description="열 이름들")
    rows: list[list[str]] = Field(description="행들. 각 행은 열 개수와 같은 길이의 글자 목록")


class Screen(BaseModel):
    """화면 하나: 제목과 블록들"""

    title: str = Field(description="화면 제목")
    blocks: list[Metric | BulletList | Table] = Field(description="위에서 아래로 보여 줄 블록들")


def make_screen_llm(llm):
    return llm.with_structured_output(Screen, include_raw=True)

def fix_screen(screen, max_blocks=6):
    # 돌려주는 값: (고친 주문서 또는 None, 안내 글 목록)
    notes = []

    if len(screen.blocks) > max_blocks:
        notes.append(f"블록이 {len(screen.blocks)}개라서 앞의 {max_blocks}개만 보여 줘요.")
        screen.blocks = screen.blocks[:max_blocks]

    kept = []
    for block in screen.blocks:
        if block.type == "table":
            width = len(block.columns)
            if width == 0 or len(block.rows) == 0:
                notes.append("비어 있는 표 하나는 건너뛰었어요.")
                continue

            fixed_rows = []
            changed = 0
            for row in block.rows:
                if len(row) != width:
                    changed = changed + 1
                    row = (row + [""] * width)[:width]
                fixed_rows.append(row)
            block.rows = fixed_rows

            if changed > 0:
                notes.append(f"표에서 열 개수와 길이가 다른 행 {changed}개를 맞췄어요.")
        kept.append(block)

    if len(kept) == 0:
        notes.append("보여 줄 블록이 없어요.")
        return None, notes

    screen.blocks = kept
    return screen, notes


def generate_screen(screen_llm, request):
    # 돌려주는 값: (주문서 또는 None, 입력 Token, 출력 Token, 안내 글)
    if request.strip() == "":
        return None, 0, 0, "요청이 비어 있어요."

    result = screen_llm.invoke(
        "사용자의 요청에 맞는 화면을 블록으로 구성해 주세요. "
        "숫자 하나를 강조할 때는 metric, 항목 나열은 list, 항목별 비교는 table을 쓰세요. "
        "표의 각 행은 열 개수와 같은 길이로 만드세요.\n\n"
        f"요청: {request}"
    )

    usage = result["raw"].usage_metadata
    in_tokens = usage["input_tokens"]
    out_tokens = usage["output_tokens"]

    if result["parsing_error"] is not None:
        return None, in_tokens, out_tokens, f"양식에 맞지 않는 주문서가 왔어요: {result['parsing_error']}"

    screen, notes = fix_screen(result["parsed"])
    return screen, in_tokens, out_tokens, " ".join(notes)

@tool
def multiply(a: int, b: int) -> int:
    """두 정수를 곱합니다."""
    return a * b


@tool
def count_chars(text: str) -> int:
    """글자 수를 셉니다. 공백도 한 글자로 셉니다."""
    return len(text)


@tool
def add(a: int, b: int) -> int:
    """두 정수를 더합니다."""
    return a + b


@tool
def divide(a: float, b: float) -> float:
    """첫 번째 수를 두 번째 수로 나눕니다."""
    return a / b


@tool
def get_time() -> str:
    """지금 한국 시각을 알려 줍니다."""
    korea = timezone(timedelta(hours=9))
    return DateTime.now(korea).strftime("%Y-%m-%d %H:%M")


tools = [multiply, count_chars, add, divide, get_time]

tools_by_name = {}
for t in tools:
    tools_by_name[t.name] = t


def make_tool_llm(llm):
    return llm.bind_tools(tools)


def get_message_text(message):
    # Claude의 답이 글자일 수도, 조각 목록일 수도 있어서 글자만 모아 줍니다.
    if isinstance(message.content, str):
        return message.content

    texts = []
    for block in message.content:
        if isinstance(block, dict) and block.get("type") == "text":
            texts.append(block["text"])
    return "".join(texts)

def run_tool_call(call):
    # 쪽지 한 장을 안전하게 실행합니다. 돌려주는 값: (결과 글자, 성공 여부)
    tool_obj = tools_by_name.get(call["name"])
    if tool_obj is None:
        return f"알 수 없는 도구예요: {call['name']}", False

    try:
        result = tool_obj.invoke(call["args"])
    except Exception as e:
        return f"도구를 실행하지 못했어요 ({type(e).__name__})", False

    return str(result), True
def ask_with_tools(tool_llm, question, max_rounds=5, max_calls=5, max_total_calls=10):
    # 돌려주는 값: (최종 답, 도구 실행 기록 목록, 입력 Token, 출력 Token)
    messages = [HumanMessage(question)]
    steps = []
    in_tokens = 0
    out_tokens = 0
    total_calls = 0
    seen = {}

    for round_number in range(1, max_rounds + 1):
        reply = tool_llm.invoke(messages)
        messages.append(reply)
        in_tokens = in_tokens + reply.usage_metadata["input_tokens"]
        out_tokens = out_tokens + reply.usage_metadata["output_tokens"]

        if len(reply.tool_calls) == 0:
            answer = get_message_text(reply)
            if answer == "":
                answer = "답을 만들지 못했어요."
            return answer, steps, in_tokens, out_tokens

        for number, call in enumerate(reply.tool_calls):
            key = call["name"] + str(call["args"])

            if number >= max_calls:
                result, ok = f"한 번에 {max_calls}개까지만 실행해서 이 요청은 건너뛰었어요.", False
            elif total_calls >= max_total_calls:
                result, ok = f"도구는 질문 하나에 {max_total_calls}번까지만 실행해서 건너뛰었어요.", False
            elif key in seen:
                result, ok = f"같은 요청을 이미 실행했어요. 앞의 결과는 {seen[key]}입니다.", False
            else:
                result, ok = run_tool_call(call)
                total_calls = total_calls + 1
                if ok:
                    seen[key] = result

            steps.append(
                {"round": round_number, "name": call["name"], "args": call["args"], "result": result, "ok": ok}
            )
            status = "success" if ok else "error"
            messages.append(ToolMessage(content=result, tool_call_id=call["id"], status=status))

    return f"{max_rounds}바퀴를 돌아도 끝나지 않아서 멈췄어요.", steps, in_tokens, out_tokens

def load_text_file(path):
    # 텍스트 파일 하나를 Document 하나로 읽습니다.
    with open(path, "r", encoding="utf-8") as file:
        text = file.read().strip()
    return Document(page_content=text, metadata={"source": path})


def load_text_folder(folder):
    # 폴더 안의 .txt 파일을 모두 읽습니다. (돌려주는 값: Document 목록)
    docs = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".txt"):
            continue
        doc = load_text_file(os.path.join(folder, name))
        if doc.page_content == "":
            continue
        docs.append(doc)
    return docs


def split_documents(docs, chunk_size=300, chunk_overlap=50):
    # Document 목록을 조각으로 나눕니다. 조각마다 출처와 조각 번호가 꼬리표로 붙습니다.
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks = splitter.split_documents(docs)
    counts = {}
    for chunk in chunks:
        source = chunk.metadata["source"]
        counts[source] = counts.get(source, 0) + 1
        chunk.metadata["chunk"] = counts[source]
    return chunks

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSIONS = 768
EMBED_BATCH_SIZE = 100


def create_gemini_client(api_key):
    # Gemini 연결 객체를 만듭니다.
    return genai.Client(api_key=api_key)


def embed_texts(client, texts, task_type):
    # 글자 목록을 숫자 묶음 목록으로 바꿉니다. (돌려주는 값: 글자 하나당 숫자 묶음 하나)
    # task_type: 문서는 "RETRIEVAL_DOCUMENT", 질문은 "RETRIEVAL_QUERY"
    vectors = []
    for start in range(0, len(texts), EMBED_BATCH_SIZE):
        batch = texts[start : start + EMBED_BATCH_SIZE]
        result = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=EMBEDDING_DIMENSIONS,
            ),
        )
        vectors.extend(item.values for item in result.embeddings)
    return vectors


def save_chunks(gemini, supabase, chunks):
    # 조각을 임베딩해서 저장합니다. 같은 문서의 옛 조각은 지우고 새로 저장합니다.
    # 로그인한 상태의 supabase를 받아야 합니다. (돌려주는 값: 저장한 개수)
    if not chunks:
        return 0

    # 임베딩을 먼저 합니다. 실패해도 옛 조각은 지워지지 않습니다.
    vectors = embed_texts(gemini, [chunk.page_content for chunk in chunks], "RETRIEVAL_DOCUMENT")

    rows = []
    sources = []
    for chunk, vector in zip(chunks, vectors):
        source = chunk.metadata["source"].replace("\\", "/")
        if source not in sources:
            sources.append(source)
        rows.append(
            {
                "source": source,
                "chunk": chunk.metadata["chunk"],
                "content": chunk.page_content,
                "embedding": vector,
            }
        )

    for source in sources:
        supabase.table("doc_chunks").delete().eq("source", source).execute()
    supabase.table("doc_chunks").insert(rows).execute()
    return len(rows)

RAG_TOP_K = 3
RAG_BASE_PROMPT = (
    "당신은 초록상점 안내 도우미입니다. 자료를 바탕으로 짧고 친절하게 답합니다. "
    "답변 마지막 줄에 근거로 쓴 출처를 (출처: 파일이름 #번호) 형태로 적습니다."
)


def search_chunks(supabase, query_vector, count=RAG_TOP_K):
    # 질문의 숫자 묶음과 가까운 조각을 count개 찾습니다. (돌려주는 값: 줄 목록)
    # 로그인한 상태의 supabase를 받아야 합니다.
    response = supabase.rpc(
        "match_doc_chunks",
        {"query_embedding": query_vector, "match_count": count},
    ).execute()
    return response.data


def build_reference(rows):
    # 찾은 조각들을 출처가 붙은 참고 자료 글 하나로 합칩니다.
    parts = []
    for row in rows:
        parts.append(f"[출처: {row['source']} #{row['chunk']}]\n{row['content']}")
    return "\n\n".join(parts)


def answer_with_documents(gemini, supabase, claude, question, top_k=RAG_TOP_K):
    # 문서를 찾아서 근거로 답합니다.
    # 돌려주는 값: (답변 글, 찾은 조각 목록, 입력 토큰, 출력 토큰)
    query_vector = embed_texts(gemini, [question], "RETRIEVAL_QUERY")[0]
    rows = search_chunks(supabase, query_vector, top_k)
    system_prompt = build_system_prompt(RAG_BASE_PROMPT, reference=build_reference(rows))

    messages = []
    add_message(messages, "user", question)
    text, input_tokens, output_tokens = ask_claude(claude, messages, system_prompt)
    return text, rows, input_tokens, output_tokens

def pick_source_rows(doc_answer, rows):
    # 답이 있다고 한 경우에만, 근거로 쓴 번호(1부터)를 조각 줄로 바꿉니다.
    # 범위 밖의 번호와 중복된 번호는 버립니다. (돌려주는 값: 줄 목록)
    if not doc_answer.found:
        return []

    picked = []
    for number in doc_answer.used:
        if number < 1 or number > len(rows):
            continue
        row = rows[number - 1]
        if row not in picked:
            picked.append(row)
    return picked


def format_sources(picked):
    # 줄 목록을 "출처: 파일 #번호, ..." 한 줄 글로 만듭니다. 없으면 빈 글입니다.
    if not picked:
        return ""

    names = []
    for row in picked:
        names.append(f"{row['source']} #{row['chunk']}")
    return "출처: " + ", ".join(names)

MIN_TOP_SIMILARITY = 0.60
MSG_NO_DATA = "검색할 수 있는 문서가 없어요. 문서를 먼저 저장해 주세요."
MSG_LOW_SCORE = "문서에서 관련 내용을 찾지 못했어요."
MSG_ERROR = "답변을 만들지 못했어요. 다시 시도해 주세요."

DOC_INSTRUCTION = """당신은 초록상점 안내 도우미입니다. 아래 [참고 자료]에 있는 내용만으로 질문에 답합니다.
규칙:
1. 참고 자료에 답이 있으면 found를 true로 하고, 답에 쓴 자료의 번호를 used에 넣습니다.
2. 참고 자료에 답이 없으면 found를 false로 하고, used는 빈 목록으로 두고, answer에는 "자료에 없어서 알 수 없어요."라고만 씁니다.
3. 자료에 직접 적힌 내용만 씁니다. 계산이나 추측으로 자료에 없는 규정을 만들지 않습니다. 예를 들어 자료에 "A이면 무료"와 "B이면 2,000원 추가"가 따로 적혀 있고, A와 B가 함께 해당될 때의 규정이 없으면 함께 해당되는 경우는 "자료에 없어서 알 수 없어요."라고 말합니다. 자료에 없는 내용을 "자료에 나와 있다"고 말하지 않습니다.
4. 질문에 묻지 않은 내용은 덧붙이지 않습니다.
5. 짧고 친절하게 답합니다.

[참고 자료]
"""


class DocAnswer(BaseModel):
    """문서를 근거로 한 답변"""

    answer: str = Field(description="사용자에게 보여 줄 답변. 참고 자료에 있는 내용만 사용한다.")
    found: bool = Field(description="참고 자료에 질문의 답이 있으면 true, 없으면 false")
    used: list[int] = Field(description="답에 근거로 쓴 참고 자료 번호들. found가 false이면 빈 목록")


def make_doc_llm(llm):
    return llm.with_structured_output(DocAnswer, include_raw=True)


def build_numbered_reference(rows):
    # 찾은 조각에 [1], [2], ... 번호를 붙여 참고 자료 글 하나로 합칩니다.
    parts = []
    for number, row in enumerate(rows, start=1):
        parts.append(f"[{number}]\n{row['content']}")
    return "\n\n".join(parts)


def ask_with_documents(doc_llm, question, rows):
    # 돌려주는 값: (DocAnswer 또는 None, 입력 토큰, 출력 토큰, 안내 글)
    system_prompt = DOC_INSTRUCTION + build_numbered_reference(rows)
    result = doc_llm.invoke(
        [SystemMessage(content=system_prompt), HumanMessage(content=question)]
    )

    usage = result["raw"].usage_metadata
    in_tokens = usage["input_tokens"]
    out_tokens = usage["output_tokens"]

    if result["parsing_error"] is not None:
        return None, in_tokens, out_tokens, f"양식에 맞지 않는 답이 왔어요: {result['parsing_error']}"

    return result["parsed"], in_tokens, out_tokens, ""


def make_rag_result(answer, sources, status, input_tokens=0, output_tokens=0):
    return {
        "answer": answer,
        "sources": sources,
        "status": status,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
    }


def answer_with_sources(gemini, supabase, doc_llm, question, top_k=RAG_TOP_K):
    # 문서를 찾아 답하고, 근거 출처를 코드로 붙입니다. (돌려주는 값: make_rag_result의 딕셔너리)
    # status: ok(답 있음), not_found(자료에 답 없음), low_score(점수 낮아 Claude 안 부름),
    #         no_data(검색 결과 없음, Claude 안 부름), error(양식 오류)
    query_vector = embed_texts(gemini, [question], "RETRIEVAL_QUERY")[0]
    rows = search_chunks(supabase, query_vector, top_k)

    if not rows:
        return make_rag_result(MSG_NO_DATA, [], "no_data")

    if rows[0]["similarity"] < MIN_TOP_SIMILARITY:
        return make_rag_result(MSG_LOW_SCORE, [], "low_score")

    doc_answer, in_tokens, out_tokens, message = ask_with_documents(doc_llm, question, rows)

    if doc_answer is None:
        return make_rag_result(MSG_ERROR, [], "error", in_tokens, out_tokens)

    if not doc_answer.found:
        return make_rag_result(doc_answer.answer, [], "not_found", in_tokens, out_tokens)

    picked = pick_source_rows(doc_answer, rows)
    return make_rag_result(doc_answer.answer, picked, "ok", in_tokens, out_tokens)

IMAGE_MEDIA_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
}


def guess_media_type(filename):
    # 파일 이름의 끝(확장자)으로 이미지 종류를 짐작합니다. 모르면 빈 글을 돌려줍니다.
    extension = os.path.splitext(filename)[1].lower()
    return IMAGE_MEDIA_TYPES.get(extension, "")


def make_image_block(image_bytes, media_type):
    # 이미지 바이트를 Claude에게 보낼 이미지 블록 하나로 만듭니다.
    image_text = base64.b64encode(image_bytes).decode("utf-8")
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": media_type, "data": image_text},
    }


def make_image_content(images, question):
    # images: (이미지 바이트, 이미지 종류) 쌍의 목록. 이미지 블록들을 먼저, 글 블록을 마지막에 둡니다.
    content = []
    for image_bytes, media_type in images:
        content.append(make_image_block(image_bytes, media_type))
    content.append({"type": "text", "text": question})
    return content


def ask_about_images(client, images, question, system_prompt=""):
    # 이미지에 대해 묻습니다. (돌려주는 값: ask_claude와 같은 (글, 입력 토큰, 출력 토큰))
    messages = []
    add_message(messages, "user", make_image_content(images, question))
    return ask_claude(client, messages, system_prompt)

MAX_IMAGES = 5
MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_IMAGE_SIDE = 8000
PIL_MEDIA_TYPES = {
    "PNG": "image/png",
    "JPEG": "image/jpeg",
    "GIF": "image/gif",
    "WEBP": "image/webp",
}


def check_images(files, max_count=MAX_IMAGES, max_bytes=MAX_IMAGE_BYTES):
    # files: (파일 이름, 바이트) 쌍의 목록.
    # 돌려주는 값: (보낼 이미지 목록, 문제 안내 목록). 이미지 종류는 확장자가 아니라 파일 내용으로 알아냅니다.
    images = []
    problems = []

    if len(files) > max_count:
        problems.append(f"이미지는 한 번에 {max_count}장까지만 보낼 수 있어요. (지금 {len(files)}장)")
        return images, problems

    for name, image_bytes in files:
        if len(image_bytes) > max_bytes:
            size_mb = len(image_bytes) / (1024 * 1024)
            limit_mb = max_bytes / (1024 * 1024)
            problems.append(f"{name}: 파일이 너무 커요. ({size_mb:.1f}MB, 최대 {limit_mb:.0f}MB)")
            continue

        try:
            with Image.open(io.BytesIO(image_bytes)) as picture:
                image_format = picture.format
                width, height = picture.size
                picture.verify()
        except (OSError, Image.DecompressionBombError):
            problems.append(f"{name}: 이미지 파일로 읽을 수 없어요.")
            continue

        media_type = PIL_MEDIA_TYPES.get(image_format, "")
        if media_type == "":
            problems.append(f"{name}: 지원하지 않는 형식이에요. ({image_format})")
            continue

        if width > MAX_IMAGE_SIDE or height > MAX_IMAGE_SIDE:
            problems.append(f"{name}: 이미지가 너무 커요. ({width}x{height}, 가로세로 각각 {MAX_IMAGE_SIDE}px 이하)")
            continue

        images.append((image_bytes, media_type))

    return images, problems


def describe_api_error(error):
    # Claude API 오류를 사용자에게 보여 줄 안내 글로 바꿉니다.
    if isinstance(error, anthropic.AuthenticationError):
        return "키가 올바르지 않아요. secrets.toml의 키를 확인해 주세요."
    if isinstance(error, anthropic.NotFoundError):
        return "모델 이름을 찾을 수 없어요. 모델 이름을 확인해 주세요."
    if isinstance(error, anthropic.BadRequestError):
        return f"요청이 잘못되었거나 사용 한도에 도달했어요. ({error.message})"
    if isinstance(error, anthropic.APIConnectionError):
        return "서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요."
    if isinstance(error, anthropic.APIStatusError):
        return f"API 오류가 발생했어요. 상태 코드: {error.status_code}"
    return f"알 수 없는 오류가 났어요: {error}"

class RagState(TypedDict):
    question: str      # 사용자 질문
    rows: list         # 검색된 조각들
    doc_answer: Any    # Claude가 만든 구조화 답변 (없으면 None)
    in_tokens: int     # 입력 토큰
    out_tokens: int    # 출력 토큰
    result: Any        # 최종 결과 딕셔너리 (아직 없으면 None)


def build_rag_graph(gemini, supabase, doc_llm, top_k=RAG_TOP_K):
    # RAG 흐름(검색 -> 점수 확인 -> 답변 -> 출처)을 그래프로 만듭니다.
    # 노드를 이 함수 안에 만들어서 바깥 인자(gemini, supabase, doc_llm)를 그대로 씁니다.
    # result가 정해지면 뒤 노드는 건너뜁니다. (직선 연결이라서 41단계에서 화살표로 바꿉니다.)

    def search(state):
        query_vector = embed_texts(gemini, [state["question"]], "RETRIEVAL_QUERY")[0]
        rows = search_chunks(supabase, query_vector, top_k)
        if not rows:
            return {"rows": rows, "result": make_rag_result(MSG_NO_DATA, [], "no_data")}
        return {"rows": rows}

    def check_score(state):
        if state["result"] is not None:
            return {}
        if state["rows"][0]["similarity"] < MIN_TOP_SIMILARITY:
            return {"result": make_rag_result(MSG_LOW_SCORE, [], "low_score")}
        return {}

    def answer(state):
        if state["result"] is not None:
            return {}
        doc_answer, in_tokens, out_tokens, message = ask_with_documents(
            doc_llm, state["question"], state["rows"]
        )
        if doc_answer is None:
            return {"result": make_rag_result(MSG_ERROR, [], "error", in_tokens, out_tokens)}
        if not doc_answer.found:
            return {
                "result": make_rag_result(doc_answer.answer, [], "not_found", in_tokens, out_tokens)
            }
        return {"doc_answer": doc_answer, "in_tokens": in_tokens, "out_tokens": out_tokens}

    def add_sources(state):
        if state["result"] is not None:
            return {}
        picked = pick_source_rows(state["doc_answer"], state["rows"])
        result = make_rag_result(
            state["doc_answer"].answer, picked, "ok", state["in_tokens"], state["out_tokens"]
        )
        return {"result": result}

    builder = StateGraph(RagState)
    builder.add_node("search", search)
    builder.add_node("check_score", check_score)
    builder.add_node("answer", answer)
    builder.add_node("add_sources", add_sources)
    builder.add_edge(START, "search")
    builder.add_edge("search", "check_score")
    builder.add_edge("check_score", "answer")
    builder.add_edge("answer", "add_sources")
    builder.add_edge("add_sources", END)
    return builder.compile()


def answer_with_graph(graph, question):
    # build_rag_graph로 만든 그래프에 질문을 넣고 결과를 받습니다.
    # (돌려주는 값: answer_with_sources와 같은 make_rag_result의 딕셔너리)
    start = {
        "question": question,
        "rows": [],
        "doc_answer": None,
        "in_tokens": 0,
        "out_tokens": 0,
        "result": None,
    }
    return graph.invoke(start)["result"]

def build_rag_graph_routed(gemini, supabase, doc_llm, top_k=RAG_TOP_K):
    # build_rag_graph와 같은 흐름이지만, "건너뜀" 대신 갈림길(조건부 화살표)로 만든 그래프입니다.
    # 노드는 자기 일만 하고, 결과(result)가 정해졌으면 갈림길이 곧바로 END로 보냅니다.

    def search(state):
        query_vector = embed_texts(gemini, [state["question"]], "RETRIEVAL_QUERY")[0]
        rows = search_chunks(supabase, query_vector, top_k)
        if not rows:
            return {"rows": rows, "result": make_rag_result(MSG_NO_DATA, [], "no_data")}
        return {"rows": rows}

    def check_score(state):
        if state["rows"][0]["similarity"] < MIN_TOP_SIMILARITY:
            return {"result": make_rag_result(MSG_LOW_SCORE, [], "low_score")}
        return {}

    def answer(state):
        doc_answer, in_tokens, out_tokens, message = ask_with_documents(
            doc_llm, state["question"], state["rows"]
        )
        if doc_answer is None:
            return {"result": make_rag_result(MSG_ERROR, [], "error", in_tokens, out_tokens)}
        if not doc_answer.found:
            return {
                "result": make_rag_result(doc_answer.answer, [], "not_found", in_tokens, out_tokens)
            }
        return {"doc_answer": doc_answer, "in_tokens": in_tokens, "out_tokens": out_tokens}

    def add_sources(state):
        picked = pick_source_rows(state["doc_answer"], state["rows"])
        result = make_rag_result(
            state["doc_answer"].answer, picked, "ok", state["in_tokens"], state["out_tokens"]
        )
        return {"result": result}

    def after_search(state) -> Literal["check_score", END]:
        if state["result"] is not None:
            return END
        return "check_score"

    def after_check_score(state) -> Literal["answer", END]:
        if state["result"] is not None:
            return END
        return "answer"

    def after_answer(state) -> Literal["add_sources", END]:
        if state["result"] is not None:
            return END
        return "add_sources"

    builder = StateGraph(RagState)
    builder.add_node("search", search)
    builder.add_node("check_score", check_score)
    builder.add_node("answer", answer)
    builder.add_node("add_sources", add_sources)
    builder.add_edge(START, "search")
    builder.add_conditional_edges("search", after_search)
    builder.add_conditional_edges("check_score", after_check_score)
    builder.add_conditional_edges("answer", after_answer)
    builder.add_edge("add_sources", END)
    return builder.compile()

MAX_AGENT_ROUNDS = 5
MAX_AGENT_TOOL_CALLS = 10
AGENT_SYSTEM_PROMPT = "당신은 친절한 한국어 도우미입니다. 계산이나 시각, 글자 수는 도구로 확인해서 답하세요."


@wrap_tool_call
def catch_tool_errors(request, handler):
    # 도구가 예외를 내면 프로그램을 멈추지 않고, 실패했다는 도구 결과로 바꿔 줍니다.
    try:
        return handler(request)
    except Exception as e:
        return ToolMessage(
            content=f"도구를 실행하지 못했어요 ({type(e).__name__})",
            tool_call_id=request.tool_call["id"],
            status="error",
        )

def build_tool_agent(llm, tool_list=None, system_prompt=AGENT_SYSTEM_PROMPT,
                     max_rounds=MAX_AGENT_ROUNDS, max_total_calls=MAX_AGENT_TOOL_CALLS, name=None, guard=False, use_async=False):
    # create_agent로 Agent를 만듭니다. 모델 호출 횟수와 도구 실행 횟수에 한도를 걸고, 도구 오류는 안내문으로 바꿉니다.
    if tool_list is None:
        tool_list = tools
    middleware = [
        ModelCallLimitMiddleware(run_limit=max_rounds, exit_behavior="end"),
        ToolCallLimitMiddleware(run_limit=max_total_calls, exit_behavior="end"),
        catch_tool_errors_async if use_async else catch_tool_errors,
    ]
    if guard:
        middleware = [phone_guard, block_false_save] + middleware
    return create_agent(model=llm, tools=tool_list, system_prompt=system_prompt, middleware=middleware, name=name)

def ask_tool_agent(agent, question, max_rounds=MAX_AGENT_ROUNDS, max_total_calls=MAX_AGENT_TOOL_CALLS,
                   recursion_limit=50):
    # 돌려주는 값: (최종 답, 도구 실행 기록 목록, 입력 토큰, 출력 토큰)  (ask_with_tools와 같은 모양)
    # max_rounds, max_total_calls는 build_tool_agent에 준 값과 같아야 합니다.
    try:
        final = agent.invoke({"messages": [HumanMessage(question)]}, config={"recursion_limit": recursion_limit})
    except GraphRecursionError:
        return f"{recursion_limit}단계를 돌아도 끝나지 않아서 멈췄어요.", [], 0, 0

    messages = final["messages"]
    steps = []
    in_tokens = 0
    out_tokens = 0
    round_number = 0
    pending = {}  # 도구 요청 번호 -> (몇 번째 바퀴, 이름, 입력값)
    ai_count = 0
    tool_count = 0
    for message in messages:
        if isinstance(message, AIMessage):
            ai_count = ai_count + 1
            round_number = round_number + 1
            usage = message.usage_metadata or {}
            in_tokens = in_tokens + usage.get("input_tokens", 0)
            out_tokens = out_tokens + usage.get("output_tokens", 0)
            for call in message.tool_calls:
                pending[call["id"]] = (round_number, call["name"], call["args"])
        elif isinstance(message, ToolMessage):
            tool_count = tool_count + 1
            number, name, args = pending.get(message.tool_call_id, (round_number, "알 수 없음", {}))
            steps.append(
                {"round": number, "name": name, "args": args, "result": get_message_text(message),
                 "ok": message.status != "error"}
            )

    if ai_count > max_rounds:
        answer = f"{max_rounds}바퀴를 돌아도 끝나지 않아서 멈췄어요."
    elif tool_count > max_total_calls:
        answer = f"도구는 질문 하나에 {max_total_calls}번까지만 실행해서 멈췄어요."
    else:
        answer = get_message_text(messages[-1])
        if answer == "":
            answer = "답을 만들지 못했어요."
    return answer, steps, in_tokens, out_tokens

CALC_PROMPT = "당신은 계산 전문가입니다. 계산, 시각, 글자 수는 도구로 확인하고, 결과를 마지막 말에 한두 문장으로 담으세요."
DOC_PROMPT = (
    "당신은 쇼핑몰 문서 전문가입니다. 규정은 search_documents 도구로 확인하고, "
    "찾은 내용과 출처를 마지막 말에 담으세요. 문서에 없으면 없다고 말하세요."
)
BOSS_PROMPT = (
    "당신은 쇼핑몰 안내 팀장입니다. 직접 계산하거나 문서를 찾지 말고, "
    "계산, 시각, 글자 수는 ask_calc_expert에, 쇼핑몰 규정은 ask_doc_expert에 맡기세요. "
    "전문가의 보고를 바탕으로 사용자에게 답하세요. 전문가가 필요 없는 질문은 바로 답하세요."
)

class BudgetExceeded(Exception):
    pass

class CallBudget(BaseCallbackHandler):
    # 팀 전체가 Claude를 부를 수 있는 횟수의 예산. 모든 모델에 같은 장부를 붙입니다.
    raise_error = True  # 예산을 넘으면 오류를 삼키지 않고 위로 올려 보냅니다

    def __init__(self, max_calls):
        self.max_calls = max_calls
        self.calls = 0

    def on_chat_model_start(self, serialized, messages, **kwargs):
        self.calls = self.calls + 1
        if self.calls > self.max_calls:
            raise BudgetExceeded(f"Claude 호출 예산 {self.max_calls}번을 넘었어요.")

def check_no_nesting(tool_list):
    # 전문가에게 다른 전문가(ask_로 시작하는 도구)를 주면 전문가 안에서 또 전문가가 일하게 되므로 막습니다.
    for t in tool_list:
        if t.name.startswith("ask_"):
            raise ValueError(f"전문가에게 다른 전문가를 도구로 줄 수 없어요: {t.name}")

def make_safe_expert_tool(name, description, expert, log):
    # 전문가를 도구로 포장합니다. 전문가는 한도와 오류 처리가 있는 ask_tool_agent로 실행합니다.
    @tool(name, description=description)
    def ask_expert(task: str) -> str:
        answer, steps, in_tokens, out_tokens = ask_tool_agent(expert, task)
        used = [f"{s['name']}({s['args']})" for s in steps]
        log.append({"expert": name, "task": task, "used": used})
        return answer

    return ask_expert

def build_safe_team(boss_llm, calc_llm, doc_llm, search_tool, log):
    # 팀장과 전문가 모두 build_tool_agent(호출 한도 + 도구 오류 처리)로 만듭니다.
    calc_tools = list(tools)
    doc_tools = [search_tool]
    check_no_nesting(calc_tools)
    check_no_nesting(doc_tools)
    calc_expert = build_tool_agent(calc_llm, tool_list=calc_tools, system_prompt=CALC_PROMPT)
    doc_expert = build_tool_agent(doc_llm, tool_list=doc_tools, system_prompt=DOC_PROMPT)
    boss_tools = [
        make_safe_expert_tool("ask_calc_expert", "계산, 지금 시각, 글자 수 세기를 계산 전문가에게 맡깁니다.", calc_expert, log),
        make_safe_expert_tool("ask_doc_expert", "쇼핑몰 규정(배송, 환불, 교환, 회원 등급)을 문서 전문가에게 물어봅니다.", doc_expert, log),
    ]
    return build_tool_agent(boss_llm, tool_list=boss_tools, system_prompt=BOSS_PROMPT)

def ask_safe_boss(boss, question, budget=None):
    # 돌려주는 값: (팀장의 최종 답, 팀장이 받은 보고 목록 [(전문가 이름, 보고 글)])
    try:
        answer, steps, in_tokens, out_tokens = ask_tool_agent(boss, question)
    except BudgetExceeded:
        return f"Claude 호출 예산({budget.max_calls}번)을 넘겨서 멈췄어요.", []
    return answer, [(s["name"], s["result"]) for s in steps]

def enable_tracing(secrets, agent_id="shop-assistan"):
    # LangSmith 추적을 켭니다. Claude를 처음 부르기 전에 한 번만 호출합니다.
    os.environ["LANGSMITH_TRACING"] = "true"
    os.environ["LANGSMITH_API_KEY"] = secrets["LANGSMITH_API_KEY"]
    os.environ["LANGSMITH_ENDPOINT"] = "https://api.smith.langchain.com"
    os.environ["LANGSMITH_AGENT_ID"] = agent_id
    os.environ["LANGSMITH_AGENT_ENVIRONMENT"] = "local"

def enable_hiding():
    # 추적 기록에서 입력(질문), 출력(답), 메모(metadata)를 서버로 보내지 않게 합니다. enable_tracing 다음에 호출합니다.
    os.environ["LANGSMITH_HIDE_INPUTS"] = "true"
    os.environ["LANGSMITH_HIDE_OUTPUTS"] = "true"
    os.environ["LANGSMITH_HIDE_METADATA"] = "true"

    # 가드레일 1: 한국 휴대폰 번호를 모델에 보내기 전에 가립니다.
phone_guard = PIIMiddleware("phone_kr", detector=r"01[016789]-?\d{3,4}-?\d{4}", strategy="redact")

# 가드레일 2: 저장 기능이 없는데 "저장했어요"라고 답하면 답을 바꿉니다.
FALSE_CLAIMS = ["저장했", "저장해 두", "저장해두", "저장되었", "기록했", "기록해 두", "기록해두", "기록되었", "보관했", "보관해 두", "보관해두"]
SAFE_MESSAGE = "죄송해요. 저에게는 정보를 저장하거나 기록하는 기능이 없어요. 방금 한 말은 사실이 아니니 저장되지 않았다고 알아 주세요."

@after_agent
def block_false_save(state, runtime):
    last = state["messages"][-1]
    text = get_message_text(last)
    if any(word in text for word in FALSE_CLAIMS):
        # 같은 id의 메시지를 보내면 새로 쌓이지 않고 그 메시지가 바뀝니다.
        return {"messages": [AIMessage(content=SAFE_MESSAGE, id=last.id)]}
    return None

@wrap_tool_call
async def catch_tool_errors_async(request, handler):
    # catch_tool_errors의 비동기 버전입니다. await agent.ainvoke(...)로 실행할 때는 이쪽을 씁니다.
    try:
        return await handler(request)
    except Exception as e:
        return ToolMessage(
            content=f"도구를 실행하지 못했어요 ({type(e).__name__})",
            tool_call_id=request.tool_call["id"],
            name=request.tool_call["name"],
            status="error",
        )