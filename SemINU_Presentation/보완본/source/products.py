"""2쪽의 전자제품 그림 세 장(스마트폰, 노트북, 슈퍼컴퓨터)을 직접 그린다. 특정 회사의 제품이 아니다. 그림을 바꿀 때만 다시 실행한다
실행: uv run --no-project --with pillow python SemINU_Presentation/보완본/source/products.py
출력: asset/그림/phone.webp, laptop.webp, super.webp
"""
from pathlib import Path

from PIL import Image, ImageDraw

A = Path(__file__).resolve().parent / "asset" / "그림"
K = 3  # 크게 그린 뒤 줄여서 가장자리를 매끄럽게 한다
NAVY, KEY, MID, TINT, WARN = "#1d2a5c", "#1428a0", "#4a74dc", "#dfe6f8", "#e2b566"


def canvas(w, h):
    im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = lambda v: [round(x * K) for x in v]
    return im, lambda b, r, f: d.rounded_rectangle(s(b), r * K, fill=f), lambda p, f: d.polygon([tuple(s(q)) for q in p], fill=f)


def save(im, name):
    im.resize((im.width // K, im.height // K), Image.LANCZOS).save(A / f"{name}.webp", quality=90, method=6)


im, box, poly = canvas(400, 640)
box((50, 10, 350, 630), 44, NAVY)
box((62, 22, 338, 618), 34, TINT)
box((160, 36, 240, 52), 8, NAVY)
for r in range(4):
    for c in range(3):
        box((90 + c * 78, 90 + r * 88, 154 + c * 78, 154 + r * 88), 16, (KEY, MID, "#9db4ee")[(r + c) % 3])
box((86, 470, 314, 540), 20, "#fff")
box((106, 494, 236, 504), 5, MID)
box((106, 514, 196, 522), 4, "#b9c6ee")
box((150, 592, 250, 600), 4, NAVY)
save(im, "phone")

im, box, poly = canvas(900, 600)
box((130, 20, 770, 450), 26, NAVY)
box((150, 40, 750, 430), 12, TINT)
box((180, 70, 450, 240), 12, "#fff")
for i, h in enumerate((50, 84, 66, 112, 130)):
    box((206 + i * 46, 220 - h, 236 + i * 46, 220), 5, KEY if i == 4 else MID)
box((480, 70, 720, 240), 12, "#fff")
for i, w in enumerate((190, 150, 176, 110)):
    box((504, 98 + i * 34, 504 + w, 110 + i * 34), 6, "#b9c6ee" if i else MID)
box((180, 270, 720, 400), 12, "#fff")
for i in range(6):
    box((204 + i * 85, 294, 268 + i * 85, 376), 10, (KEY, "#9db4ee", MID)[i % 3])
poly([(130, 452), (770, 452), (880, 550), (20, 550)], "#8fa3dc")
poly([(168, 466), (732, 466), (778, 508), (122, 508)], NAVY)
poly([(360, 518), (540, 518), (552, 542), (348, 542)], "#c3cff0")
box((20, 548, 880, 572), 10, NAVY)
save(im, "laptop")

im, box, poly = canvas(620, 640)
for n in range(3):
    x = 20 + n * 196
    box((x, 20, x + 188, 610), 14, NAVY)
    box((x + 14, 36, x + 174, 82), 6, KEY)
    for i in range(3):
        box((x + 28 + i * 22, 53, x + 40 + i * 22, 65), 6, WARN if i == 0 else "#9db4ee")
    for r in range(14):
        y = 98 + r * 30
        box((x + 14, y, x + 174, y + 22), 4, MID if (r + n) % 4 else "#7f9be8")
        box((x + 24, y + 8, x + 104, y + 14), 3, TINT)
        box((x + 150, y + 7, x + 158, y + 15), 4, WARN)
    box((x + 14, 528, x + 174, 592), 6, "#2c3b78")
    for i in range(6):
        box((x + 28 + i * 23, 540, x + 38 + i * 23, 580), 4, NAVY)
save(im, "super")
