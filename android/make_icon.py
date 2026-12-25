# 앱 아이콘 만들기: 남색 바탕에 흰 박물관 정면(지붕 삼각형 + 기둥) (지붕 안 금색 십자가)
#   python android/make_icon.py            → android/res/mipmap-*/ic_launcher.png, 투어_아이콘.png(아이폰 홈 화면용 1024px)
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
NAVY = (29, 42, 58, 255)
WHITE = (255, 255, 255, 255)
GOLD = (214, 178, 102, 255)


def draw(S):
    k = 4
    N = S * k
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, N - 1, N - 1), radius=int(N * 0.22), fill=NAVY)
    u = N / 100
    R = lambda x0, y0, x1, y1, c=WHITE: d.rectangle((x0 * u, y0 * u, x1 * u, y1 * u), fill=c)
    # 지붕(삼각형)
    d.polygon([(18 * u, 40 * u), (50 * u, 22 * u), (82 * u, 40 * u)], fill=WHITE)
    # 지붕 안 십자가
    R(48.4, 27.5, 51.6, 37.5, GOLD)
    R(45.5, 30.2, 54.5, 32.8, GOLD)
    # 처마
    R(20, 41.5, 80, 45.5)
    # 기둥 5개
    for i in range(5):
        x = 24 + i * 11.4
        R(x, 48, x + 6.4, 70)
    # 계단
    R(20, 72, 80, 75.5)
    R(16, 77.5, 84, 81)
    return im.resize((S, S), Image.LANCZOS)


for name, s in {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}.items():
    p = os.path.join(HERE, "res", "mipmap-" + name)
    os.makedirs(p, exist_ok=True)
    draw(s).save(os.path.join(p, "ic_launcher.png"))
big = draw(1024)
# 아이폰 홈 화면 아이콘은 모서리를 iOS가 둥글게 깎으므로 바탕을 꽉 채운 것으로 만든다
full = Image.new("RGBA", (1024, 1024), NAVY)
full.alpha_composite(big)
full.convert("RGB").save(os.path.join(os.path.dirname(HERE), "ios", "투어_아이콘.png"))
print("ok")
