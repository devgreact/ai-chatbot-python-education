# 파일 저장의 문제: 두 사람이 동시에 저장하면 한쪽이 사라진다

import json
import os

file_name = "demo_history.json"


def read_file():
    with open(file_name, "r", encoding="utf-8") as file:
        return json.load(file)


def write_file(data):
    with open(file_name, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False)


write_file([])

data_a = read_file()
data_b = read_file()

data_a.append({"user": "A", "text": "안녕하세요"})
data_b.append({"user": "B", "text": "반갑습니다"})

write_file(data_a)
write_file(data_b)

result = read_file()

print("A가 1개, B가 1개를 저장했으니 2개여야 합니다.")
print("실제 저장된 메시지 수:", len(result))

for item in result:
    print(item["user"], ":", item["text"])

os.remove(file_name)
print("실습 파일을 지웠어요.")