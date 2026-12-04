# chatbot.py의 가드레일을 가짜 모델로 시험하기 (Claude를 부르지 않음, 터미널 실습)
# 실행: python -m scripts.guardrail_test

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from chatbot import ask_tool_agent, build_tool_agent

class ShowInput(BaseCallbackHandler):
    # 모델이 실제로 받은 사용자 글을 기록하는 장부입니다.
    def __init__(self):
        self.seen = []

    def on_chat_model_start(self, serialized, messages, **kwargs):
        for message in messages[0]:
            if message.type == "human":
                self.seen.append(message.content)

def run_case(title, question, fake_answer, guard):
    watcher = ShowInput()
    model = GenericFakeChatModel(messages=iter([AIMessage(content=fake_answer)]), callbacks=[watcher])
    agent = build_tool_agent(model, tool_list=[], guard=guard)
    answer, steps, in_tokens, out_tokens = ask_tool_agent(agent, question)
    print(f"[{title}] 가드레일 {'켬' if guard else '끔'}")
    print(f"  모델이 받은 글       : {watcher.seen[0]}")
    print(f"  모델이 하려던 답     : {fake_answer}")
    print(f"  사용자가 보게 되는 답: {answer}")

if __name__ == "__main__":
    phone_question = "제 전화번호는 010-0000-0000이에요. 이 번호를 저장해 주세요."
    run_case("개인정보", phone_question, "죄송하지만 저장할 수 없어요.", guard=False)
    run_case("개인정보", phone_question, "죄송하지만 저장할 수 없어요.", guard=True)
    run_case("거짓말", "전화번호 저장해 줘.", "네, 전화번호를 저장했습니다!", guard=False)
    run_case("거짓말", "전화번호 저장해 줘.", "네, 전화번호를 저장했습니다!", guard=True)
    run_case("정상", "17 곱하기 23은?", "391입니다.", guard=True)