# 연습용 막대 그림을 만들어 images/sample_bars.png로 저장하기 (터미널 실습)

import os
from PIL import Image, ImageDraw

WIDTH = 400
HEIGHT = 300
BASE_Y = 260

os.makedirs("images", exist_ok=True)

image = Image.new("RGB", (WIDTH, HEIGHT), "white")
draw = ImageDraw.Draw(image)

# 막대 세 개: (왼쪽 x, 높이, 색)
bars = [(60, 80, "red"), (160, 200, "blue"), (260, 140, "green")]
for left, height, color in bars:
    draw.rectangle([left, BASE_Y - height, left + 80, BASE_Y], fill=color)

# 바닥선
draw.line([30, BASE_Y, 370, BASE_Y], fill="black", width=3)

image.save("images/sample_bars.png")
print("저장했어요: images/sample_bars.png", image.size)