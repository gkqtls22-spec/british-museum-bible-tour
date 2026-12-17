#!/usr/bin/env python3
"""한국어 버전(langs.ko) 내용 정정.

Antigravity가 노션 원문을 검토해 찾은 사실 오류·소장번호 오류·누락 동선·성경 절 번호 깨짐·오타를
data/tour.js 의 한국어 데이터에 반영합니다. 노션에서 다시 가져온 뒤(tools/update.sh) 자동으로 다시 적용됩니다.

사용법: python3 tools/fixes_ko.py data/tour.js
"""
import json
import re
import sys

TOUR_PATH = sys.argv[1] if len(sys.argv) > 1 else "data/tour.js"

with open(TOUR_PATH, "r", encoding="utf-8") as f:
    raw = f.read()

prefix = "window.TOUR = "
assert raw.startswith(prefix)
data = json.loads(raw[len(prefix):].rstrip(";\n "))
full = data  # 두 언어 데이터 전체
data = {"rooms": full["langs"]["ko"]["rooms"]}  # 아래 정정은 한국어에만 적용


def get_room(rid):
    for r in data["rooms"]:
        if r["id"] == rid:
            return r
    raise KeyError(rid)


def get_art(rid, aid):
    for a in get_room(rid)["artefacts"]:
        if a["id"] == aid:
            return a
    raise KeyError((rid, aid))


def replace_in_spans(blocks, old, new):
    count = 0
    for b in blocks or []:
        for sp in b.get("text", []) or []:
            if old in sp.get("t", ""):
                sp["t"] = sp["t"].replace(old, new)
                count += 1
        for row in b.get("rows", []) or []:
            for cell in row:
                for sp in cell:
                    if old in sp.get("t", ""):
                        sp["t"] = sp["t"].replace(old, new)
                        count += 1
        if b.get("children"):
            count += replace_in_spans(b["children"], old, new)
    return count


def _cross_span_replace(spans, old, new):
    full = "".join(sp.get("t", "") for sp in spans)
    pos = full.find(old)
    if pos < 0:
        return 0
    end = pos + len(old)
    off = 0
    first = True
    for sp in spans:
        t = sp.get("t", "")
        s0, s1 = off, off + len(t)
        off = s1
        if s1 <= pos or s0 >= end:
            continue
        a, b = max(pos, s0) - s0, min(end, s1) - s0
        sp["t"] = t[:a] + (new if first else "") + t[b:]
        first = False
    return 1


def _cross_replace_blocks(blocks, old, new):
    c = 0
    for b in blocks or []:
        if b.get("text"):
            c += _cross_span_replace(b["text"], old, new)
        for row in b.get("rows", []) or []:
            for cell in row:
                c += _cross_span_replace(cell, old, new)
        if b.get("children"):
            c += _cross_replace_blocks(b["children"], old, new)
    return c


def must_replace(blocks, old, new, label):
    c = replace_in_spans(blocks, old, new) or _cross_replace_blocks(blocks, old, new)
    assert c > 0, f"Expected to replace {old!r} in {label}, found 0!"
    return c


def replace_block_by_substr(blocks, substr, new_spans, label):
    for b in blocks or []:
        full = "".join(sp.get("t", "") for sp in b.get("text", []) or [])
        if substr in full:
            b["text"] = new_spans
            return
        if b.get("children"):
            try:
                replace_block_by_substr(b["children"], substr, new_spans, label)
                return
            except AssertionError:
                pass
    raise AssertionError(f"Block containing {substr!r} not found in {label}")


def fix_callout_verses(blocks, ref_substr, verse_nums):
    """Convert numbered_list blocks or leading '1. ' inside callouts matching ref_substr to explicit verse numbers."""
    changed = 0
    for b in blocks or []:
        if b.get("type") == "callout" and b.get("children"):
            full = "".join("".join(sp.get("t", "") for sp in ch.get("text", [])) for ch in b["children"])
            if ref_substr in full:
                nl_idx = [i for i, ch in enumerate(b["children"]) if ch.get("type") == "numbered_list"]
                if nl_idx:
                    assert len(nl_idx) == len(verse_nums), f"Mismatch in {ref_substr}: {len(nl_idx)} vs {len(verse_nums)}"
                    for idx, vnum in zip(nl_idx, verse_nums):
                        ch = b["children"][idx]
                        ch["type"] = "text"
                        if ch.get("text"):
                            ch["text"][0]["t"] = f"{vnum}. " + ch["text"][0]["t"].lstrip()
                        else:
                            ch["text"] = [{"t": f"{vnum}. "}]
                    changed += 1
                else:
                    # Handle single text block with '\n1. ' or leading '1. '
                    for ch in b["children"]:
                        for sp in ch.get("text", []):
                            if "\n1. " in sp.get("t", "") and len(verse_nums) == 1:
                                sp["t"] = sp["t"].replace("\n1. ", f"\n{verse_nums[0]}. ", 1)
                                changed += 1
                            elif sp.get("t", "") == "1. " and len(verse_nums) == 1:
                                sp["t"] = f"{verse_nums[0]}. "
                                changed += 1
        if b.get("children"):
            changed += fix_callout_verses(b["children"], ref_substr, verse_nums)
    return changed


# ---------------------------------------------------------
# 1. ISRAEL fixes
# ---------------------------------------------------------
# Amarna Letters (e85df8423e)
a = get_art("israel", "e85df8423e")
must_replace(
    a["blocks"],
    "아마르나 편지는 성경의 주요 세부 사항들에 대한 놀라운 역사적 증거를 제공하여 성경 연구에서 중요한 의미를 지닙니다.",
    "대영박물관에 전시된 EA 29831은 가나안 북부 하솔(Hazor) 왕 압디-티르시가 이집트 파라오에게 충성을 맹세하며 보낸 설형문자 서신입니다. 이처럼 기원전 14세기 가나안 도시 국가들이 이집트에 보낸 '아마르나 편지' 전체 기록은 당시 가나안 정세를 이해하는 데 중요한 역사적 자료입니다.",
    "Amarna intro",
)
must_replace(
    a["blocks"],
    "첫째, 편지들은 예루살렘('우루살림'이라고 함)을 언급하며, 여호수아의 정복 이전에도 예루살렘이 이미 중요한 도시 국가로 존재했다는 성서 기록을 뒷받침합니다.",
    "첫째, 아마르나 서신(예루살렘 왕 압디-헤바의 편지 등)은 예루살렘('우루살림')을 언급하며, 이 시기 예루살렘이 이미 주요 도시 국가로 존재했음을 보여줍니다.",
    "Amarna point 1",
)
must_replace(
    a["blocks"],
    "둘째, 편지들은 히브리인들을 가리키는 '하비루'라는 침략 집단(이스라엘 백성들)에 대항하여 가나안 통치자들이 이집트 파라오에게 보낸 긴급 구조 요청을 담고 있습니다.",
    "둘째, 편지들은 가나안 통치자들이 '하비루(Habiru/Apiru)'라는 유랑·침략 세력에 맞서 이집트 파라오에게 보낸 구조 요청을 담고 있습니다(학계에서는 하비루를 사회적 유랑 집단으로 보며, 일부에서는 초기 히브리인과 연관지어 해석하기도 합니다).",
    "Amarna point 2",
)
must_replace(
    a["blocks"],
    "하나님의 약속에 따라 가나안 땅을 정복했다는 성경의 기록과 정확히 일치",
    "여호수아서에 묘사된 가나안 정복기 전후의 정치적 혼란과 도시 국가들의 긴장감을 이해하는 데 유익한 고고학적 배경을 제공",
    "Amarna point 3",
)

# Philistine Coffin Lids & Pottery (b3fb3dae31)
a = get_art("israel", "b3fb3dae31")
replace_block_by_substr(
    a["blocks"],
    "라기스 성읍에서 출토된 유물",
    [
        {"t": "이것들은 "},
        {"t": "라기스(Tell ed-Duweir) 무덤군에서 출토된 인형 관과 토기 유물", "b": 1, "h": "red"},
        {"t": "로, 기원전 13~12세기경 이집트와 에게해(블레셋) 계통의 문화가 가나안 남부 지역에 미친 영향을 보여줍니다."},
    ],
    "Philistine provenance",
)

# Silver Bull (d0e6a3e368)
a = get_art("israel", "d0e6a3e368")
must_replace(
    a["blocks"],
    "금 상감으로 만든 은 송아지                  방 : 56 / 케이스 : 2 / 번호 : ME 135851",
    "금 상감으로 만든 은 송아지",
    "Silver Bull header room fix",
)
fix_callout_verses(a["blocks"], "출애굽기 32:4", [4])

# Copper Bull (b290f8db00)
a = get_art("israel", "b290f8db00")
must_replace(
    a["blocks"],
    "구리로 만든 송아지                              방 : 56 / 케이스 : 6 / 번호 : ME 116740",
    "구리로 만든 황소상",
    "Copper Bull header cleanup",
)
must_replace(
    a["blocks"],
    "이것은 구리를 가지고 만든 황소 형상입니다. 이스라엘 백성들의 성읍 무덤 가운데에서 출토된 것으로 보고 있습니다. ",
    "이것은 기원전 2600년경 남부 메소포타미아(우르 인근 텔 알우바이드)의 수메르 여신 닌후르사그 신전 유적에서 출토된 구리 황소상입니다. 이스라엘 유적에서 출토된 것은 아니지만, 출애굽기 32장의 금송아지 사건 당시 고대 근동 전역에 퍼져 있던 황소 형상 숭배 문화를 이해하는 참고 자료입니다.",
    "Copper Bull provenance",
)
fix_callout_verses(a["blocks"], "출애굽기 32:4", [4])

# Ivories from Samaria (4ff546bae0)
a = get_art("israel", "4ff546bae0")
must_replace(a["blocks"], "상아는 상아는 코끼리", "상아는 코끼리", "Samaria ivory duplicate")

# Hezekiah Jar Handles (27587162bc)
a = get_art("israel", "27587162bc")
must_replace(
    a["blocks"],
    "소고, 십, 헤브론, 엠마오와 같은 당시 주요 도시들의 이름이 새겨져 있습니다.",
    "소고(Socoh), 십(Ziph), 헤브론(Hebron), 므므삿(MMST) 등 유다 왕국의 4대 주요 행정 거점 이름이 새겨져 있습니다.",
    "LMLK 4 cities",
)

# Lachish Letters (84b5b746da)
a = get_art("israel", "84b5b746da")
must_replace(a["blocks"], "라기스에 주둔한 이스라엘 군대 장관", "라기스에 주둔한 남유다 군대 지휘관", "Lachish Judah")
fix_callout_verses(a["blocks"], "예레미야 34:7", [7])

# Ram in the Thicket (c18d8b3ad6)
a = get_art("israel", "c18d8b3ad6")
must_replace(a["blocks"], "아브라함과 사라,", "아브람(아브라함)과 사래(사라),", "Ram Abram")

# Standard of Ur (449dee6dab)
a = get_art("israel", "449dee6dab")
must_replace(a["blocks"], "아브람과 사라의 고향인", "아브람(아브라함)과 사래(사라)의 고향인", "Ur Abram")
must_replace(a["blocks"], "아브라함과 사라,", "아브람과 사래,", "Ur Abram 2")
fix_callout_verses(a["blocks"], "창세기 12:1-2", [1, 2])

# Israel Route
ir = get_room("israel")["route"]
ir["title"] = "우르의 깃발 → 수풀 속의 숫양 → 은제 수금 → 은 송아지 → 구리 황소 → 아스다롯 여신상 → 라기스 서신 → 히스기야의 항아리 → 사마리아 상아 → 블레셋 관뚜껑 토기 → 아마르나 서신"
fix_callout_verses(ir["blocks"], "예레미야 34:7", [7])
# Add Silver Lyre and Silver Bull into Israel route blocks right after 1. 우르의 깃발 & 수풀 속의 숫양
ir_blocks = ir["blocks"]
# Find index of "2. 구리 송아지"
idx_2 = next(i for i, b in enumerate(ir_blocks) if "2. 구리 송아지" in "".join(s.get("t", "") for s in b.get("text", [])))
silver_bull_img = get_art("israel", "d0e6a3e368")["blocks"][0]["src"]
silver_lyre_img = get_art("israel", "91d9be549d")["blocks"][0]["src"]
extra_israel_blocks = [
    {"type": "text", "text": [{"t": "2. 은제 수금 (Room 56 / Case 20)", "b": 1}]},
    {"type": "image", "src": silver_lyre_img},
    {"type": "spacer"},
    {"type": "text", "text": [{"t": "3. 은으로 만든 송아지 (Room 54 / Case 2)", "b": 1}]},
    {"type": "image", "src": silver_bull_img},
    {"type": "spacer"},
]
ir_blocks[idx_2:idx_2] = extra_israel_blocks
# Renumber 2..8 -> 4..10 in Israel route
renum_map = [
    ("2. 구리 송아지", "4. 구리 황소 (Room 56 / Case 6)"),
    ("3. 아스다롯 여신상", "5. 아스다롯 여신상"),
    ("4. 라기스 서신", "6. 라기스 서신"),
    ("5. 히스기야의 항아리", "7. 히스기야의 항아리"),
    ("6. 사마리아 상아", "8. 사마리아 상아"),
    ("7. 블레셋 관뚜껑 토기", "9. 블레셋 관뚜껑 토기"),
    ("8. 아마르나 서신", "10. 아마르나 서신"),
]
for old_t, new_t in renum_map:
    must_replace(ir_blocks, old_t, new_t, f"Israel route {old_t}")

# ---------------------------------------------------------
# 2. EGYPT fixes
# ---------------------------------------------------------
# Apis Bull (9f6f179b6d)
a = get_art("egypt", "9f6f179b6d")
must_replace(
    a["blocks"],
    "아피스 황소는 오시리스 신의 살아있는 화신으로 여겨졌습니다.",
    "아피스 황소는 본래 멤피스의 창조신 프타(Ptah)의 살아있는 화신으로 여겨졌으며, 후대에는 오시리스 신앙(오시리스-아피스/세라피스)과 결합해 숭배되었습니다.",
    "Apis Ptah",
)
fix_callout_verses(a["blocks"], "출애굽기 32:4", [4])

# Ramses II (d9872d5a82)
a = get_art("egypt", "d9872d5a82")
a["loc"]["number"] = "EA 19"
must_replace(a["blocks"], "번호 : EA 79", "번호 : EA 19", "Ramses EA 19")
must_replace(
    a["blocks"],
    "많은 고고학자들은 람세스 2세로 추정하고 있음",
    "후기 출애굽 연대(기원전 13세기)를 지지하는 많은 고고학자들은 람세스 2세로 추정하고 있음(전기 출애굽설에서는 18왕조 아멘호텝 2세 등을 꼽기도 함)",
    "Ramses II exodus nuance",
)

# Cow Goddess Hathor (4ce3f10e72)
a = get_art("egypt", "4ce3f10e72")
must_replace(
    a["blocks"],
    "핫셉수트는 처음에 이복동생 투트모세 2세와 결혼했으며, 그가 사망한 후에는 왕위 수호를 위해 의붓아들 투트모세 3세와 결혼했습니다. 이로 인해 그녀는 투트모세 3세의 아내이자 새어머니, 그리고 이모라는 독특한 관계를 갖게 되었습니다.",
    "핫셉수트는 이복동생 투트모세 2세와 결혼했으며, 그가 사망한 후에는 어린 의붓아들(이자 조카)인 투트모세 3세의 섭정을 맡았다가 스스로 파라오에 올라 투트모세 3세와 공동 통치자로 나라를 다스렸습니다.",
    "Hatshepsut fix",
)

# Sekhmet (0af25cd02c)
a = get_art("egypt", "0af25cd02c")
must_replace(a["blocks"], "세크멘트 여신상", "세크메트 여신상", "Sekhmet typo")

# Papyrus Column (258e776b7d)
a = get_art("egypt", "258e776b7d")
must_replace(a["blocks"], "페니키아의 바빌로스는", "페니키아의 비블로스(Byblos)는", "Byblos typo")
must_replace(
    a["blocks"],
    "메르넵타 비석의 '이스라엘' 기록은 성경 외에서 가장 오래된 언급으로, 이 유물의 역사적 의의를 더합니다.",
    "이집트 카이로 박물관에 소장된 메르넵타 비석의 '이스라엘' 기록처럼, 고대 이집트 유물들은 성경 시대의 역사를 살피는 귀중한 고고학적 배경을 제공합니다.",
    "Merneptah Stele clarification",
)

# Add Egypt route (was null!)
get_room("egypt")["route"] = {
    "title": "파피루스 기둥 → 나일강의 신 하피 → 람세스 2세 → 아피스 황소 숭배 → 마술을 연습하는 사제 → 암소 여신 하토르 → 세크메트 여신상 → 이집트의 대표 삼신들",
    "icon": "🗺️",
    "blocks": [
        {"type": "callout", "text": [], "color": "blue_background", "icon": "ℹ️", "children": [
            {"type": "text", "text": [{"t": "이집트 유물은 모두 대영박물관 1층 Room 4(Egyptian Sculpture Gallery)에 전시되어 있습니다. 남쪽에서 북쪽으로 이동하며 출애굽 배경과 열 가지 재앙과 연결된 신들을 순서대로 살펴보세요."}]}
        ]},
        {"type": "sub_sub_header", "text": [{"t": "1. 파피루스 기둥 (EA 64) · 나일강의 신 하피 (EA 8)"}]},
        {"type": "text", "text": [{"t": "나일강과 습지의 파피루스 문화를 바탕으로, 첫 번째 재앙(나일강이 피로 변함)의 배경을 살펴봅니다."}]},
        {"type": "sub_sub_header", "text": [{"t": "2. 람세스 2세 (EA 19) · 마술을 연습하는 사제 (EA 947)"}]},
        {"type": "text", "text": [{"t": "출애굽기 속 바로의 권위와 애굽 요술사들의 문화를 보여줍니다."}]},
        {"type": "sub_sub_header", "text": [{"t": "3. 아피스 황소(EA 709) · 하토르(EA 948) · 세크메트(EA 76) · 이집트 삼신(EA 1377)"}]},
        {"type": "text", "text": [{"t": "가축·태양·다산 등 이집트인들이 섬기던 우상들을 심판하신 여호와의 주권을 묵상합니다."}]}
    ]
}

# ---------------------------------------------------------
# 3. ASSYRIA fixes
# ---------------------------------------------------------
ar = get_room("assyria")["route"]
ar["title"] = "디글랏빌레셀 3세 → 살만에셀 5세 → 사르곤 2세 → 산헤립 → 아슈르바니팔"
must_replace(
    ar["blocks"],
    "= 형 살만에셀 5세를 폐위시키고 스스로 왕이된 사르곤 2세 (북이스라엘 실제 멸망)",
    "= 살만에셀 5세 사후 왕위에 오른 사르곤 2세 (왕위 찬탈자이자 동생 설이 있으나 정확한 혈연은 불확실 · 북이스라엘 멸망 완료)",
    "Assyria route Sargon II",
)
must_replace(ar["blocks"], "박물관 설명 : 오스납발의 사자 사냥", "박물관 설명 : 아슈르바니팔(성경명 오스납발)의 사자 사냥", "Assyria route Ashurbanipal")
fix_callout_verses(ar["blocks"], "열왕기하 18:13-15", [13, 14, 15])
fix_callout_verses(ar["blocks"], "열왕기하 19:36-37", [36, 37])
fix_callout_verses(ar["blocks"], "나훔 3:1-3", [1, 2, 3])
fix_callout_verses(ar["blocks"], "이사야 30:31-33", [31, 32, 33])
fix_callout_verses(ar["blocks"], "열왕기하 10:31-32", [31, 32])

# Black Obelisk (f0cb43ca7b)
a = get_art("assyria", "f0cb43ca7b")
fix_callout_verses(a["blocks"], "열왕기하 10:31-32", [31, 32])

# Balawat Gates (152745c95e) - replace empty template!
a = get_art("assyria", "152745c95e")
a["title"] = "발라왓 성문 (The Balawat Gates)"
a["loc"] = {"room": "6", "case": None, "number": None}
a["importance"] = "Important"
a["blocks"] = [
    {"type": "sub_sub_header", "text": [{"t": "살만에셀 3세의 발라왓 성문 청동 장식띠"}]},
    {"type": "text", "text": [{"t": "방 : 6 / 케이스 : 없음 / 번호 : 다수 파편 (발라왓 출토)"}]},
    {"type": "callout", "text": [], "color": "pink_background", "icon": None, "children": [
        {"type": "text", "text": [{"t": "(열왕기상 16:31 / 열왕기하 10:32 참조)", "b": 1, "h": "blue"}, {"t": "\n아시리아 왕 살만에셀 3세는 북이스라엘(아합·예후 시대)과 아람·두로·시돈 등 레반트 지역에 영향력을 행사했습니다."}]}
    ]},
    {"type": "text", "text": [{"t": "1878년 고고학자 호르무즈드 라삼(Hormuzd Rassam)이 이라크 발라왓(고대 임구르-엔릴)에서 발굴한 높이 약 6.8m 규모의 거대한 백향목 성문 복원 전시물입니다. 나무 문짝은 세월이 지나 썩어 사라졌지만, 문을 가로질러 두르던 정교한 청동 장식띠가 살아남아 있습니다."}]},
    {"type": "text", "text": [{"t": "청동 장식띠에는 살만에셀 3세의 군사 원정, 정복한 도시들의 공성전, 두로와 시돈 등 주변 지역으로부터 조공을 받는 장면이 세밀하게 새겨져 있습니다. 같은 6번 방에 전시된 '검은 오벨리스크'와 함께 아시리아 제국이 이스라엘과 레반트 일대를 압박하던 기원전 9세기의 국제 정세를 생생히 보여줍니다."}]}
]

# Assyrian Cruelty (dc81f04d9a)
a = get_art("assyria", "dc81f04d9a")
fix_callout_verses(a["blocks"], "나훔 3:1-3", [1, 2, 3])

# Lion Hunt Reliefs (49637ac695)
a = get_art("assyria", "49637ac695")
a["loc"]["number"] = "WA 124855-7, 124874-7"
must_replace(a["blocks"], "박물관 설명 : 오스납발의 사자 사냥", "박물관 설명 : 아슈르바니팔(성경명 오스납발)의 사자 사냥", "Lion hunt header")
must_replace(a["blocks"], "번호 : WA 124874-7", "번호 : WA 124855-7, 124874-7", "Lion hunt number")
must_replace(a["blocks"], "오스납발의 도서관과 궁전", "아슈르바니팔(오스납발)의 도서관과 궁전", "Lion hunt Ashurbanipal")

# Siege of Lachish (ceb301f9bd)
a = get_art("assyria", "ceb301f9bd")
must_replace(
    a["blocks"],
    "박물관 설명 : 라기스 성의 공격 시작     방 : 10 / 케이스 : 없음 / 번호 : WA 124904-5",
    "박물관 설명 : 라기스 성의 공격 시작",
    "Siege of Lachish header cleanup",
)

# Booty from Lachish (b53e5c984d)
a = get_art("assyria", "b53e5c984d")
fix_callout_verses(a["blocks"], "열왕기하 18:13-15", [13, 14, 15])

# Sennacherib (9bb5eeaf47)
a = get_art("assyria", "9bb5eeaf47")
fix_callout_verses(a["blocks"], "열왕기하 18:13-15", [13, 14, 15])
fix_callout_verses(a["blocks"], "열왕기하 19:36-37", [36, 37])

# Sargon II and Sennacherib (af8e9e979c)
a = get_art("assyria", "af8e9e979c")
a["loc"]["number"] = "ME 118822"
must_replace(a["blocks"], "번호: ME 18822", "번호 : ME 118822", "Sargon Sennacherib number fix")

# Burnt Nineveh Reliefs (1c73e75055)
a = get_art("assyria", "1c73e75055")
fix_callout_verses(a["blocks"], "이사야 30:31-33", [31, 32, 33])
replace_block_by_substr(
    a["blocks"],
    "여호와의 숨결이 유황의 개천처럼",
    [
        {"t": "이 부조(도시 공격 - 알라무)는 산헤립이 정복한 성읍 알라무(Alammu) 공성전을 새긴 석판입니다. 이후 기원전 612년 니느웨가 바빌론·메대 연합군에 의해 함락될 당시 궁전 전체가 불타면서, 이 돌 부조에도 당시 화재로 검게 그을린 흔적이 남아 있습니다."},
        {"t": " 이는 앗수르와 니느웨가 불로 멸망할 것이라던 선지자들의 예언과 맞물려 역사적 현장감을 전해 줍니다."}
    ],
    "Burnt Nineveh Alammu explanation",
)

# ---------------------------------------------------------
# 4. BABYLON fixes
# ---------------------------------------------------------
br = get_room("babylon")["route"]
br["title"] = "이슈타르 · 밤의 여왕 → 길가메시 서사시 & 아트라하시스 전설 → 테일러 프리즘 → 바빌론 연대기 → 나보니두스 실린더 → 나보니두스 연대기 → 바빌론의 사자"
must_replace(
    br["blocks"],
    "기원전 13세기경 (아시리아)",
    "기원전 7세기 사본 (아시리아 니느웨 · 원형은 기원전 2천년기)",
    "Babylon route Gilgamesh date",
)
must_replace(
    br["blocks"],
    "수메르어, 아카드어",
    "아카드어 (원형은 수메르 전승)",
    "Babylon route Gilgamesh lang",
)
replace_block_by_substr(
    br["blocks"],
    "나보니두스 연대기에는 바빌로니아인들에 의해 예루살렘이 파괴되고 70년 후에 돌아온",
    [{"t": "나보니두스 연대기(BM 35382)는 바빌론 마지막 왕 나보니두스의 치세와 페르시아 고레스의 바빌론 함락을 기록한 중요 점토판으로, 성경의 바빌론 멸망 예언의 역사적 배경을 뒷받침합니다."}],
    "Babylon route Nabonidus Chronicle fix",
)
# Insert Taylor Prism (before 3. 바빌론 연대기) and Lion of Babylon (at end) into babylon route
br_blocks = br["blocks"]
idx_bc = next(i for i, b in enumerate(br_blocks) if "3. 바빌론 연대기" in "".join(s.get("t", "") for s in b.get("text", [])))
taylor_img = get_art("babylon", "0816e7021b")["blocks"][0]["src"]
lion_img = get_art("babylon", "c5fc71fa1b")["blocks"][0]["src"]
br_blocks[idx_bc:idx_bc] = [
    {"type": "sub_sub_header", "text": [{"t": "3. 테일러 프리즘 (산헤립 육각 비문 · Room 55 / Case 3)"}]},
    {"type": "image", "src": taylor_img},
    {"type": "text", "text": [{"t": "아시리아 왕 산헤립이 유다의 46개 성읍을 치고 히스기야를 예루살렘에 가두었으나 함락하지 못했던(왕하 18-19장) 기록을 담고 있습니다."}]},
    {"type": "spacer"},
]
must_replace(br_blocks, "3. 바빌론 연대기", "4. 바빌론 연대기", "Babylon route renum 4")
must_replace(br_blocks, "4. 나보니두스 실린더", "5. 나보니두스 실린더", "Babylon route renum 5")
must_replace(br_blocks, "5. 나보니두스 연대기", "6. 나보니두스 연대기", "Babylon route renum 6")
br_blocks.extend([
    {"type": "spacer"},
    {"type": "sub_sub_header", "text": [{"t": "7. 바빌론의 사자 (Room 55)"}]},
    {"type": "image", "src": lion_img},
    {"type": "text", "text": [{"t": "느부갓네살 시기 바빌론 이슈타르 성문 행렬길을 장식했던 유약 벽돌 사자 부조로, 다니엘과 세 친구가 보았을 바빌론의 모습을 보여줍니다."}]},
])

# Nabonidus Chronicle (8ee0a5e4c0)
a = get_art("babylon", "8ee0a5e4c0")
replace_block_by_substr(
    a["blocks"],
    "네 가지 설형문자 명판 중 하나입니다",
    [
        {"t": "나보니두스 연대기(BM 35382)는 바빌론 마지막 왕 나보니두스의 치세와 고레스의 바빌론 함락을 기록한 대표적인 설형문자 연대기 점토판입니다. "},
        {"t": "(예루살렘 파괴나 70년 귀환이 직접 적혀 있는 문서는 아니지만, 바빌론 멸망과 고레스 등장이라는 성경 예언의 역사적 시점을 정확히 뒷받침합니다.)"},
    ],
    "Nabonidus Chronicle false 70yr fix",
)
must_replace(
    a["blocks"],
    "이 명판은 불행히도 손상되어 고레스가 바빌론을 정복한 연도를 알 수는 없지만, 놀랍게도 정확한 날짜와 달을 알려줍니다.",
    "이 명판은 일부가 파손되어 있으나, 인용된 것처럼 '나보니두스 제17년'(기원전 539년)이라는 통치 연도와 정확한 월·일(타슈리투월 16일)을 기록하고 있습니다.",
    "Nabonidus Chronicle year fix",
)

# Babylonian Chronicle (c5ffacd6bd)
a = get_art("babylon", "c5ffacd6bd")
fix_callout_verses(a["blocks"], "열왕기하 24:11-17", [11, 12, 13, 14, 15, 16, 17])
must_replace(a["blocks"], '일부 내용은 다음과 같습니다: "', "일부 내용은 다음과 같습니다:", "Babylonian Chronicle stray quote")
must_replace(
    a["blocks"],
    "(시드기야)을 그곳에 임명하고",
    "(성경 열왕기하 24:17에 따르면 시드기야)를 그곳에 임명하고",
    "Babylonian Chronicle Zedekiah note",
)

# Taylor Prism (0816e7021b)
a = get_art("babylon", "0816e7021b")
fix_callout_verses(a["blocks"], "이사야 37:34-36", [34, 35, 36])

# Gilgamesh (23c75335e4)
a = get_art("babylon", "23c75335e4")
fix_callout_verses(a["blocks"], "창세기 7:17-20", [17, 18, 19, 20])
must_replace(
    a["blocks"],
    "길가메시 서사시는 성경의 노아의 홍수 이야기 (창세기 6-9장)과 흡사한 이야기를 담고 있어 중요한 사료가 되었습니다. ",
    "전시된 점토판(K 3375)은 기원전 7세기 신아시리아 아슈르바니팔 왕의 니느웨 도서관에서 발견된 아카드어 사본으로, 성경의 노아의 홍수 이야기(창세기 6-9장)와 흡사한 이야기를 담고 있어 중요한 비교 사료가 되었습니다.",
    "Gilgamesh date clarification",
)

# Atrahasis (7e0f62c3e1)
a = get_art("babylon", "7e0f62c3e1")
fix_callout_verses(a["blocks"], "창세기 8:21-22", [21, 22])
must_replace(
    a["blocks"],
    "기원전 13세기경 (아시리아)",
    "기원전 7세기 사본 (아시리아 니느웨 · 원형은 기원전 2천년기)",
    "Atrahasis table Gilgamesh date",
)
must_replace(
    a["blocks"],
    "수메르어, 아카드어",
    "아카드어 (원형은 수메르 전승)",
    "Atrahasis table Gilgamesh lang",
)

# Lion of Babylon (c5fc71fa1b)
a = get_art("babylon", "c5fc71fa1b")
fix_callout_verses(a["blocks"], "다니엘 1:3-6", [3, 4, 5, 6])

# Ishtar & Queen of the Night (0625747be9)
a = get_art("babylon", "0625747be9")
a["title"] = "여신 이슈타르 & 밤의 여왕 (Goddess Ishtar & Queen of the Night)"

# ---------------------------------------------------------
# 5. PERSIA fixes
# ---------------------------------------------------------
pr = get_room("persia")["route"]
pr["title"] = "고레스 원통 → 수산 유약벽돌 → 메디아인과 페르시아인 부조 → 다리우스 1세 인장 → 아하수에로 왕 부조"
must_replace(pr["blocks"], "메디오의 속국에 불과했던", "메대(메디아)의 속국에 불과했던", "Persia route Media typo 1")
must_replace(pr["blocks"], "메디오 왕을 상대로", "메대 왕을 상대로", "Persia route Media typo 2")
must_replace(
    pr["blocks"],
    "예루살렘 성전 재건을 적극적으로 지원하고, 유대인들의 귀환을 도움.",
    "중단되었던 예루살렘 성전 재건을 조서로 적극 지원함(유대인 1차 귀환은 고레스, 2차 귀환은 아닥사스다 시대).",
    "Persia route Darius return clarification",
)

# Cyrus Cylinder (de6c4a968b)
a = get_art("persia", "de6c4a968b")
fix_callout_verses(a["blocks"], "이사야 44:28", [28])
must_replace(
    a["blocks"],
    "이것은 성경을 뒷바침하는 가장 중요한 4개의 설형문자 점토판 중 하나입니다. 고레스 원통은 바빌로니아인들의 예루살렘 파괴와 70년 후 귀환의 이야기를 실제 역사로서 생생히 전합니다. ",
    "고레스 원통은 대영박물관이 소장한 가장 중요한 설형문자 유물 중 하나로, 고레스가 바빌론을 점령한 뒤 펼친 통치 정책을 기록하고 있습니다.",
    "Cyrus Cylinder false 70yr fix",
)
must_replace(
    a["blocks"],
    "더욱이 실린더에 기록된 내용을 보면, 고레스가 “포로들을 고향으로 돌려보내고 성전 재건을 허락했다”는 사실을 발견할 수 있는데, 이는 성경의 기록과 정확히 일치합니다. ",
    "실린더 자체에는 예루살렘이나 유다인이 직접 언급되어 있지는 않지만, 이전 왕이 강제로 옮겨 놓았던 신상과 백성들을 원래의 성소와 고향으로 돌려보냈다는 내용이 기록되어 있습니다. 이는 에스라 1장에 나오는 고레스의 유다인 귀환 및 예루살렘 성전 재건 조서가 당시 페르시아 제국의 실제 정책과 일치함을 잘 뒷받침합니다.",
    "Cyrus Cylinder quote accuracy fix",
)

# Ahasuerus Relief (179cd5957f)
a = get_art("persia", "179cd5957f")
fix_callout_verses(a["blocks"], "에스더 5:1-3", [1, 2, 3])

# Darius I Seal (05a33fc449)
a = get_art("persia", "05a33fc449")
fix_callout_verses(a["blocks"], "에스라 6:1-5", [1, 2, 3, 4, 5])
must_replace(
    a["blocks"],
    "개혁주의 신학은 하나님의 섭리 속에서 이방 왕들이 하나님의 뜻을 수행하도록 사용되었음을 강조합니다 (예: 고레스, 다리우스 1세, 아닥사스다).",
    "성경은 하나님의 섭리 속에서 고레스, 다리우스 1세, 아닥사스다 같은 이방 왕들까지도 하나님의 구속 역사와 성전 재건의 뜻을 이루는 도구로 사용되었음을 보여줍니다.",
    "Darius Reformed tone",
)

# Medes and Persians Relief (5ab63c7052)
a = get_art("persia", "5ab63c7052")
a["title"] = "메디아인과 페르시아인 부조 (Medes and Persians Relief)"
must_replace(
    a["blocks"],
    "그 두 국가는 성경의 기록과 일치하는, 진정한 동시 세계 최강국이었습니다!",
    "고레스가 메대를 통합한 뒤에도 메대인과 페르시아인은 제국의 핵심 지배층으로서 함께 활동했으며, 부조에서도 두 민족의 관리들이 나란히 묘사되어 있습니다.",
    "Medes Persians logical consistency",
)

# Shushan Glazed Bricks (93409ae345)
a = get_art("persia", "93409ae345")
fix_callout_verses(a["blocks"], "에스더 1:2-3", [2, 3])
must_replace(
    a["blocks"],
    "페르시아인들은 특히 뛰어난 궁수로 유명했습니다. 그들은 심지어 '파르티안 샷'을 발명했는데, 이는 말을 전속력으로 달리면서 뒤로 돌아 추격자들을 향해 화살을 쏘는 기술입니다. ",
    "페르시아의 궁수 부대는 고대 세계에서 명성이 높았습니다. (참고로 말 위에서 뒤돌아 활을 쏘는 '파르티안 샷'이라는 명칭은 후대의 파르티아 제국 기병 전술에서 유래한 것입니다.)",
    "Parthian shot anachronism",
)

# ---------------------------------------------------------
# 6. GREECE fixes
# ---------------------------------------------------------
gr = get_room("greece")["route"]
fix_callout_verses(gr["blocks"], "사도행전 17:24", [24])
fix_callout_verses(gr["blocks"], "사도행전 17:22-25", [22, 23, 24, 25])
fix_callout_verses(gr["blocks"], "다니엘 11:3-4", [3, 4])

# Model of the Parthenon (9ebdd10e51)
a = get_art("greece", "9ebdd10e51")
fix_callout_verses(a["blocks"], "사도행전 17:24", [24])

# Areopagus (12f28ba5f6)
a = get_art("greece", "12f28ba5f6")
fix_callout_verses(a["blocks"], "사도행전 17:22-25", [22, 23, 24, 25])
must_replace(
    a["blocks"],
    "아크로폴리스 모형                  ",
    "아크로폴리스 모형 (아레오바고 인접)",
    "Areopagus header",
)
must_replace(
    a["blocks"],
    "아크로폴리스는 파르테논 신전, 에렉테이온, 아테나 니케 신전 등 여러 신전이 포함된 매우 중요한 도시였습니다.",
    "Room 18a에 전시된 이 모형은 파르테논 신전, 에렉테이온, 아테나 니케 신전 등이 세워진 아테네의 성채 언덕 '아크로폴리스'입니다. 바울이 복음을 전했던 '아레오바고'(아레스의 언덕, 아테네 최고 평의회·법정이 열리던 곳)는 바로 이 아크로폴리스 북서쪽 아래에 맞닿아 있었습니다.",
    "Areopagus vs Acropolis",
)
must_replace(
    a["blocks"],
    "아크로폴리스는 도시 전체가 고대 그리스인의 세계관과 신앙을 반영하는 중요한 장소였습니다.",
    "아크로폴리스 전체가 고대 그리스인의 세계관과 신앙을 반영하는 중요한 성소 구역이었습니다.",
    "Areopagus city wording 2",
)
must_replace(
    a["blocks"],
    "“내가 언제 너희에게 성전을 지으라고 했느냐?”(삼하 7:5-7)라고 말씀하셨습니다.",
    "“내가 어느 백성에게든지 내 백성 이스라엘을 먹이라 명령한 이스라엘 어느 지파 가운데 하나에게 내가 말하기를 너희가 어찌하여 나를 위하여 백향목 집을 건축하지 아니하였느냐고 말하였느냐”(삼하 7:7)라고 말씀하셨습니다.",
    "2 Samuel 7:7 accurate wording",
)
replace_block_by_substr(
    a["blocks"],
    "개혁주의적 신앙에서는, 아크로폴리스",
    [{"t": "📌 "}, {"t": "성경은 하나님께서 사람이 손으로 지은 신전이나 건물에 갇히시는 분이 아니며, 예수 그리스도와 성도들의 공동체를 통해 참된 성전을 이루신다고 가르칩니다.", "b": 1}],
    "Areopagus Reformed tone",
)

# Temple of Artemis Treasure (a27a2e85bf)
a = get_art("greece", "a27a2e85bf")
must_replace(a["blocks"], "방: 13 / 케이스 : 5 /N 번호 : GR 1907.12-1.686", "방 : 13 / 케이스 : 5 / 번호 : GR 1907.12-1.686", "Artemis N typo")

# Mother and Child (931b33c0a9)
a = get_art("greece", "931b33c0a9")
fix_callout_verses(a["blocks"], "누가복음 1:34-35", [34, 35])
must_replace(
    a["blocks"],
    "개혁주의적 신앙에서는 이를 경계해야 합니다.",
    "성경적 신앙에서는 이러한 우상적 모자 숭배로 변질되는 것을 경계합니다.",
    "Mother and child Reformed tone",
)

# Bust of Alexander the Great (600209361a)
a = get_art("greece", "600209361a")
must_replace(
    a["blocks"],
    "이는 그가 단 32세의 나이로 바빌론에서 말라리아 열병으로 사망했기 때문입니다.",
    "이는 그가 단 32세의 나이로 바빌론에서 갑작스러운 열병(말라리아·장티푸스 등 여러 설이 있음)으로 요절했기 때문입니다.",
    "Alexander cause of death",
)

# Inscription of Alexander the Great (1a9320ce02)
a = get_art("greece", "1a9320ce02")
a["loc"]["number"] = "GR 1870.3-20.88"
must_replace(a["blocks"], "아테네 신전의 대리석 벽", "프리에네 아테나 신전의 대리석 벽", "Priene Athena fix")
must_replace(a["blocks"], "번호 : GR 1879.3-20.88", "번호 : GR 1870.3-20.88", "Alexander inscription number")
fix_callout_verses(a["blocks"], "다니엘 11:3-4", [3, 4])

# ---------------------------------------------------------
# 7. ROME fixes
# ---------------------------------------------------------
rr = get_room("rome")["route"]
rr["title"] = "디베료의 데나리온 → 헤롯 왕가와 빌라도 동전 → 가이사 가문 (베스파시안과 티투스 → 글라우디오 → 디베료 → 아구스도)"
fix_callout_verses(rr["blocks"], "마태복음 22:19-22", [19, 20, 21])
must_replace(rr["blocks"], "5. 글라우디오와 네로 ", "5. 글라우디오 ", "Rome route Nero missing fix")

# Augustus (d4e665e051)
a = get_art("rome", "d4e665e051")
must_replace(
    a["blocks"],
    "그는 악티움 해전에서 크게 승전한 후에 스스로 로마의 첫 번째 황제가 됩니다. 살해 당한 아버지 율리우스 가이사 (시저)의 이름을 따라서, 이후의 모든 로마 황제들의 이름에는 가이사 (시저)라는 별칭이 붙게 됩니다. ",
    "그는 악티움 해전(B.C. 31)에서 승리한 뒤, B.C. 27년 원로원으로부터 '아우구스투스' 칭호를 받으며 로마의 첫 번째 황제(원수)가 됩니다. 살해 당한 양아버지 율리우스 가이사(시저)의 이름을 따라서, 이후의 모든 로마 황제들의 이름에는 가이사(시저)라는 별칭이 붙게 됩니다. ",
    "Augustus adoptive father and 27 BC",
)
must_replace(a["blocks"], "율리우스의 아들인 옥타비아누스가 초대 황제가 되자 사람들은 모두 환호하였는데, 그것은 가이사의 아들,", "율리우스의 양아들인 옥타비아누스가 초대 황제가 되자 사람들은 모두 환호하였는데, 그것은 가이사의 아들,", "Augustus adoptive son")

# Claudius (138c18f2c1)
a = get_art("rome", "138c18f2c1")
must_replace(
    a["blocks"],
    "그는 아구스도, 디베료와 함께 성경에 이름이 언급된 세 명의 가이사 중 마지막 황제입니다.  ",
    "그는 아구스도, 디베료와 함께 성경에 고유 이름이 직접 언급된 세 명의 가이사 중 마지막 황제입니다(이후 네로 등은 본문에 '가이사'라는 칭호로만 등장합니다).",
    "Claudius 3 named Caesars nuance",
)

# Vespasian (726b0a1e00)
a = get_art("rome", "726b0a1e00")
must_replace(
    a["blocks"],
    "베스파시아누스는 예루살렘 성전에서 약탈한 보물과 돌들을 자금으로 로마의 상징적 건축물인 콜로세움을 건설했습니다.",
    "베스파시아누스는 유대 전쟁 당시 예루살렘 성전 등에서 약탈한 전리품(보물)을 자금으로 삼아 로마의 상징적 건축물인 콜로세움을 건설했습니다.",
    "Vespasian Colosseum stones fix",
)

# Herod the Great Coin (7519c284c9)
a = get_art("rome", "7519c284c9")
a["title"] = "헤롯 대왕의 동전 (Herod the Great Coin)"

# Philip, Son of Herod Coin (02a35d9f34)
a = get_art("rome", "02a35d9f34")
must_replace(a["blocks"], "추청할 수 있었던", "추정할 수 있었던", "Philip typo")
must_replace(
    a["blocks"],
    "→ 디베료 황제 즉위: AD 14년 → 디베료 15년 되던 해에 분봉왕들 세워짐 AD 29년 경",
    "→ 디베료 황제 즉위(AD 14년) 후 통치 15년째(AD 28~29년경)에 빌라도·헤롯·빌립 등이 각각 총독과 분봉왕으로 재임하고 있었음을 보여줍니다(빌립과 안티파스는 헤롯 대왕 사후 B.C. 4년부터 이미 분봉왕이었습니다).",
    "Philip Luke 3:1 chronology fix",
)

# Herod Agrippa Coin (c893744af3)
a = get_art("rome", "c893744af3")
a["title"] = "헤롯 아그립바의 동전 (Herod Agrippa I Coin)"

# Pontius Pilate Coin (1019de7222)
a = get_art("rome", "1019de7222")
a["title"] = "본디오 빌라도의 동전 (Pontius Pilate Coin)"
must_replace(
    a["blocks"],
    "본디오 빌라도에 의해 예루살렘에서 주조된 청동 동전 \n방 : 70 / 케이스 : 27 / 번호 : cm 1908.1-10.530",
    "본디오 빌라도에 의해 예루살렘에서 주조된 청동 동전",
    "Pilate header cleanup",
)
must_replace(
    a["blocks"],
    "하지만 1961년, 가이사랴에서 기원전 26~36년 로마 유대 지방의 총독이었던 본디오 빌라도의 이름이 새겨진 비문이 발견되었습니다.",
    "하지만 1961년, 가이사랴에서 기원후(AD) 26~36년 로마 유대 지방의 총독이었던 본디오 빌라도의 이름이 새겨진 비문이 발견되었습니다.",
    "Pilate BC->AD fix",
)

# Tribute Penny (4493d029f0)
a = get_art("rome", "4493d029f0")
fix_callout_verses(a["blocks"], "마태복음 22:19-22", [19, 20, 21, 22])
replace_block_by_substr(
    a["blocks"],
    "여신 리비아",
    [{"t": "2) 뒷면(Reverse)에는 평화의 여신 팍스(Pax) 또는 그 모습으로 묘사된 디베료의 어머니 리비아(Livia) 황후로 해석되는 좌상이 있습니다.", "b": 1, "h": "yellow"}],
    "Denarius Livia clarification",
)
must_replace(
    a["blocks"],
    "3) 개혁주의 전통에서는 정부와 교회가 각각 다른 영역을 주관하고 있음을 강조합니다.\n",
    "3) 성경적 관점에서는 세상 권력과 하나님의 주권이 각각 구별된 영역을 가지며, 궁극적인 주권은 하나님께 있음을 강조합니다.\n",
    "Denarius Reformed tone",
)

# ---------------------------------------------------------
# 8. Global cleanup of remaining numbered_lists in Bible callouts
# ---------------------------------------------------------
# Let's check remaining numbered_list items anywhere!
remaining = []
def check_nl(blocks, path):
    for i, b in enumerate(blocks or []):
        if b.get("type") == "numbered_list":
            remaining.append((path, i, "".join(s.get("t", "") for s in b.get("text", []))))
        if b.get("children"):
            check_nl(b["children"], f"{path}.{i}")

for r in data["rooms"]:
    if r.get("route"):
        check_nl(r["route"]["blocks"], f"{r['id']}.route")
    for a in r["artefacts"]:
        check_nl(a["blocks"], f"{r['id']}.{a['id']}")

assert not remaining, f"Still has numbered_list blocks: {remaining}"

a = get_art("assyria", "49637ac695")
a["title"] = "사로잡힌 사자 부조 & 사자 사냥 부조 (Captured Lion & Lion Hunt Reliefs)"

# 위에서 "한국어 (English)" 형태로 바꾼 제목을 화면 형식(제목 + 영어 부제)으로 나눕니다.
for r in data["rooms"]:
    for a in r["artefacts"]:
        m = re.match(r"^([^()]+?)\s*\(([^()]*[A-Za-z][^()]*)\)$", a["title"])
        if m:
            a["title"], a["sub"] = m.group(1).strip(), m.group(2).strip()


with open(TOUR_PATH, "w", encoding="utf-8") as f:
    f.write("window.TOUR = " + json.dumps(full, ensure_ascii=False, indent=1) + ";\n")

print("Successfully updated tour.js! Total rooms:", len(data["rooms"]), "Total artefacts:", sum(len(r["artefacts"]) for r in data["rooms"]))
