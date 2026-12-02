# 주문서 안전장치(fix_screen) 시험: Claude를 부르지 않습니다 (터미널 실습)

from chatbot import BulletList, Metric, Screen, Table, fix_screen

print("[1] 행 길이가 틀린 표, 빈 표, 블록 9개")
screen = Screen(
    title="시험",
    blocks=[
        Table(type="table", columns=["a", "b"], rows=[["1", "2"], ["3"], ["4", "5", "6"]]),
        Table(type="table", columns=[], rows=[]),
        Metric(type="metric", label="l", value="v"),
        BulletList(type="list", title="x1", items=["q"]),
        BulletList(type="list", title="x2", items=["q"]),
        BulletList(type="list", title="x3", items=["q"]),
        BulletList(type="list", title="x4", items=["q"]),
        BulletList(type="list", title="x5", items=["q"]),
        BulletList(type="list", title="x6", items=["q"]),
    ],
)
fixed, notes = fix_screen(screen)
print("남은 블록 수:", len(fixed.blocks))
print("첫 표의 행:", fixed.blocks[0].rows)
for note in notes:
    print(" -", note)

print("\n[2] 블록이 하나도 없는 주문서")
fixed, notes = fix_screen(Screen(title="빈 화면", blocks=[]))
print("결과:", fixed)
print("안내:", notes)

print("\n[3] 문제가 없는 주문서")
fixed, notes = fix_screen(Screen(title="정상", blocks=[Metric(type="metric", label="a", value="b")]))
print("블록 수:", len(fixed.blocks))
print("안내:", notes)