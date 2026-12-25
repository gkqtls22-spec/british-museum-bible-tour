// ---- Scriptable 쪽 ----
const fm = FileManager.local();
const SAVE = fm.joinPath(fm.documentsDirectory(), "bm-bible-tour-record.json");
let saved = "{}";
try { if (fm.fileExists(SAVE)) saved = fm.readString(SAVE) || "{}"; JSON.parse(saved); } catch (e) { saved = "{}"; }
const html = PAGE.replace("/*__SAVED__*/", "window.__SAVED__=" + saved.replace(/</g, "\\u003c") + ";");

// 화면이 커서 글자로 바로 넘기면 흰 화면이 될 수 있음 → 임시 파일로 저장해 두고 그 파일을 엶.
// 창을 먼저 띄운 뒤 그 안에서 불러옴.
const PAGE_FILE = fm.joinPath(fm.temporaryDirectory(), "bm-tour-page.html");
const wv = new WebView();
let open = true;
wv.present(true).then(() => { open = false; });
const ready = async () => { try { return await wv.evaluateJavaScript("!!document.getElementById('app') && document.getElementById('app').children.length > 0"); } catch (e) { return false; } };
try { fm.writeString(PAGE_FILE, html); await wv.loadFile(PAGE_FILE); } catch (e) {}
if (!(await ready())){
  try { await wv.loadHTML(html, "https://gkqtls22-spec.github.io/british-museum-bible-tour/"); } catch (e) {}
}

async function handle(r){
  if (r.t === "open"){
    Safari.open(r.url);
  } else if (r.t === "store"){
    fm.writeString(SAVE, r.data);
  }
}

// 오래 기다리는 evaluateJavaScript(…, true)는 쓰지 않는다(창이 멈춰 흰 화면이 됨). 0.3초마다 요청을 가져온다.
while (open){
  let reqs = [];
  try { reqs = JSON.parse(await wv.evaluateJavaScript("window.__drain ? __drain() : '[]'", false) || "[]"); } catch (e) { break; }
  for (const r of reqs || []) handle(r).catch(() => {});
  await new Promise(res => Timer.schedule(300, false, res));
}
Script.complete();
