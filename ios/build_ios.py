# 아이폰 Scriptable용 스크립트 만들기
#   python ios/build_ios.py   → ios/대영박물관투어_아이폰.js
# 화면(index.html + styles.css + data/tour.js + app.js)을 한 파일로 합친다.
# 사진은 파일이 너무 커지지 않게 넣지 않고, GitHub Pages에 올라가 있는 사진을 인터넷으로 불러온다.
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = "https://gkqtls22-spec.github.io/british-museum-bible-tour/"
rd = lambda *p: open(os.path.join(ROOT, *p), encoding="utf-8").read()

page = rd("index.html")
css = rd("styles.css")
tour = rd("data", "tour.js").replace('"media/', '"' + SITE + 'media/')
app = rd("app.js")
shim = open(os.path.join(HERE, "shim.js"), encoding="utf-8").read()


def swap(s, old, new):
    assert s.count(old) == 1, old
    return s.replace(old, new)


page = swap(page, '<link rel="stylesheet" href="styles.css" />', "<style>" + css + "</style>")
page = swap(page, '<script src="data/tour.js"></script>',
            "<script>/*__SAVED__*/</script><script>" + shim + "</script><script>" + tour + "</script>")
page = swap(page, '<script src="app.js"></script>', "<script>" + app + "</script>")
# 화면에 오류가 나면 위쪽에 빨간 글씨로 보여 줌 (아이폰에서 원인을 알 수 있게)
catcher = ("<script>window.__errs=[];function __showErr(m){window.__errs.push(m);var s=function(){var b=document.getElementById('__err');"
           "if(!b){b=document.createElement('pre');b.id='__err';b.style.cssText='position:fixed;left:0;right:0;top:0;z-index:99999;margin:0;padding:calc(env(safe-area-inset-top) + 8px) 10px 8px;"
           "background:#b00020;color:#fff;font-size:12px;white-space:pre-wrap;max-height:40vh;overflow:auto';document.body.appendChild(b);}b.textContent='오류: '+window.__errs.join('\\n');};"
           "document.body?s():document.addEventListener('DOMContentLoaded',s);}"
           "window.addEventListener('error',function(e){__showErr((e.message||'')+' ('+(e.lineno||'')+')');});"
           "window.addEventListener('unhandledrejection',function(e){__showErr(String(e.reason&&e.reason.message||e.reason));});</script>")
page = swap(page, "<head>", "<head>" + catcher)

runner = open(os.path.join(HERE, "runner.js"), encoding="utf-8").read()
head = ("// Variables used by Scriptable.\n// These must be at the very top of the file. Do not edit.\n"
        "// icon-color: deep-blue; icon-glyph: landmark;\n"
        "// 대영박물관 성경 유물 투어 (아이폰 Scriptable 앱용)\n")
out = head + "const PAGE = " + json.dumps(page, ensure_ascii=False).replace("</", "<\\/") + ";\n" + runner
dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "대영박물관투어_아이폰.js")
open(dst, "w", encoding="utf-8", newline="\n").write(out)
print("ok", dst, len(out.encode()) // 1024, "KB")
