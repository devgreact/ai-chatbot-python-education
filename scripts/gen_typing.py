# 글자를 하나씩 흘려보내는 Generator (터미널 실습)

import time


def type_out(text):
    for character in text:
        time.sleep(0.05)
        yield character


answer = "안녕하세요! 저는 글자가 하나씩 흘러나오는 챗봇이에요."

print("한 번에 출력:")
print(answer)

print("\n하나씩 출력:")
for piece in type_out(answer):
    print(piece, end="", flush=True)
print()