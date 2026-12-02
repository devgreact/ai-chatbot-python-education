# return과 yield의 차이 (터미널 실습)

def count_with_return():
    print("준비: 1, 2, 3을 모두 만들었습니다")
    return [1, 2, 3]


def count_with_yield():
    print("준비: 1을 만들었습니다")
    yield 1
    print("준비: 2를 만들었습니다")
    yield 2
    print("준비: 3을 만들었습니다")
    yield 3


print("--- return ---")
for number in count_with_return():
    print("받음:", number)

print("\n--- yield ---")
for number in count_with_yield():
    print("받음:", number)