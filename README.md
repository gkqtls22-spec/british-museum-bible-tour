# 대영박물관 성경 유물 Self Guided Tour

대영박물관 셀프 가이드 투어를 웹으로 옮긴 사이트입니다.
원본: [Notion 페이지](https://cubic-makeup-115.notion.site/2025-Self-Guided-Tour-1cb32b3276c580e8a1a5f926c41a1289)

- 한국어 / English 두 가지 언어 (상단 버튼으로 전환, 보고 있던 유물 그대로 이동)
- 7개 전시실 (이스라엘 → 이집트 → 아시리아 → 바빌론 → 메대-페르시아 → 그리스 → 로마), 유물 64점 (영어 62점)
- 전시실별 추천 관람 동선, 유물 위치(Room / Case / 소장 번호), 성경 구절
- 유물 이름·방 번호 검색, 관람 완료 체크 (브라우저에 저장)

## 실행

빌드 과정이 없는 정적 사이트입니다. `index.html`을 브라우저로 바로 열어도 되고, 로컬 서버로 띄워도 됩니다.

```bash
python3 -m http.server 8000
# http://localhost:8000
```

GitHub Pages, Netlify 등 정적 호스팅에 폴더 그대로 올리면 배포됩니다.

## 앱 (안드로이드 · 아이폰)

| 파일 | 내용 |
|---|---|
| `android/대영박물관투어_안드로이드.apk` | 안드로이드 설치 파일. 사진까지 앱 안에 들어 있어 인터넷 없이도 볼 수 있음 |
| `ios/대영박물관투어_아이폰.js` | 아이폰 Scriptable 앱용 스크립트. 글은 스크립트 안에, 사진은 GitHub Pages에서 불러옴(인터넷 필요) |
| `ios/투어_아이콘.png` | 아이폰 홈 화면 아이콘 그림 |

다시 만들기 (사이트 내용을 고친 뒤):

```bash
python tools/build_app_assets.py                         # 사이트 → android/assets (사진 1280px로 줄임)
powershell -ExecutionPolicy Bypass -File android/build.ps1  # → android/대영박물관투어_안드로이드.apk
python ios/build_ios.py                                  # → ios/대영박물관투어_아이폰.js
```

- 안드로이드 빌드 도구와 서명 키(`bm-tour.keystore`)는 `C:\Users\hanbe\AndroidBuild`에만 있음. 키를 바꾸면 기존 앱 위에 업데이트가 안 됨.
- 고칠 때마다 `android/AndroidManifest.xml`의 `versionCode`를 1 올림.
- 아이폰: 스크립트를 Scriptable 폴더(iCloud Drive 또는 나의 iPhone)에 넣고, 단축어 앱 'Run Script'(앱에서 실행 켜기)로 홈 화면 아이콘을 만듦.

## 구조

- `index.html`, `styles.css`, `app.js` — 화면
- `data/tour.js` — Notion에서 추출한 투어 내용 (`langs.ko`, `langs.en` 각각 전시실·유물·본문 블록)
- 주소 형식: `#/ko/room/israel`, `#/en/room/persia/<유물 id>`
- `media/` — 이미지
- `tools/` — 노션에서 다시 가져와 데이터를 만드는 스크립트와 내용 정정 스크립트

## 노션 내용이 바뀌었을 때

```bash
sh tools/update.sh            # 노션에서 새로 받아서 data/tour.js 다시 만들기
sh tools/update.sh --offline  # 이미 받아 둔 .notion-cache 로만 다시 만들기
```

순서: `notion_fetch.py`(노션 → `.notion-cache/`) → `build_tour.py`(→ `data/tour.js`) → `fixes_ko.py` → `fixes_en.py` → `fixes_extra.py` → `fixes_review.py` → `site_overrides.py` → `download_media.py`(→ `media/`)

### 내용 정정 (노션 원문과 다른 부분)

사이트의 `data/tour.js`는 노션 원문에 아래 정정을 덧입힌 결과입니다. 노션에서 다시 가져와도 자동으로 다시 적용됩니다.

- `tools/fixes_ko.py` — 한국어: 사실 오류, 소장번호·방 번호, 빠진 동선(이집트 동선 신설 등), 발라왓 성문 내용, 성경 절 번호, 오타
- `tools/fixes_en.py` — 영어: 위와 같은 정정 + 영어 페이지에 남아 있던 한국어 문구·구절, Philip 동전 연대 등
- `tools/fixes_extra.py` — 출애굽 파라오(람세스 2세) 서술, 음성 해설 제거(녹음이 정정 전 원문이라 본문과 달라서)
- `tools/fixes_review.py` + `review_edits.json` — 단정적 표현 완화 등 검토 문구 수정 62곳(한국어·영어). `old`(원래 문구) → `new`(바꾼 문구) 목록이라 직접 추가·수정할 수 있습니다
- `tools/site_overrides.py` — 상단 로고 이미지

노션 원문을 직접 고치면 해당 정정 문구를 찾지 못해 스크립트가 멈추고 어느 문구인지 알려 줍니다. 그 줄을 지우거나 고치면 됩니다.
