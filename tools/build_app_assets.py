# 앱용 화면 파일 만들기 (안드로이드 assets)
#   python tools/build_app_assets.py
# 사이트(index.html, styles.css, app.js, data/tour.js)를 android/assets 로 복사하고
# media/ 사진은 앱 크기를 줄이려고 긴 쪽 1280px, JPEG 품질 80으로 줄여서 넣는다. (원본 media/ 는 그대로)
import os, shutil, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "android", "assets")
MAX = 1280

if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(os.path.join(OUT, "data"))
os.makedirs(os.path.join(OUT, "media"))

for f in ("index.html", "styles.css", "app.js"):
    shutil.copy(os.path.join(ROOT, f), os.path.join(OUT, f))
shutil.copy(os.path.join(ROOT, "data", "tour.js"), os.path.join(OUT, "data", "tour.js"))


def has_alpha(im):
    if im.mode in ("RGBA", "LA"):
        return im.getchannel("A").getextrema()[0] < 255
    return im.mode == "P" and "transparency" in im.info


before = after = 0
for f in sorted(os.listdir(os.path.join(ROOT, "media"))):
    src = os.path.join(ROOT, "media", f)
    dst = os.path.join(OUT, "media", f)
    before += os.path.getsize(src)
    try:
        im = Image.open(src)
        im.load()
    except Exception:
        shutil.copy(src, dst)
        after += os.path.getsize(dst)
        continue
    if max(im.size) > MAX:
        im.thumbnail((MAX, MAX), Image.LANCZOS)
    # 파일 이름은 그대로 둔다(화면이 이 이름으로 부름). 브라우저는 확장자가 아니라 내용으로 그림 형식을 알아본다.
    if has_alpha(im):
        im.convert("RGBA").save(dst, "PNG", optimize=True)
    else:
        im.convert("RGB").save(dst, "JPEG", quality=80, optimize=True, progressive=True)
    # 줄인 것이 더 크면 원본을 쓴다
    if os.path.getsize(dst) > os.path.getsize(src):
        shutil.copy(src, dst)
    after += os.path.getsize(dst)

print(f"ok {OUT}  사진 {before // 1024 // 1024}MB → {after // 1024 // 1024}MB")
