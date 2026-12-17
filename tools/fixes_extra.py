#!/usr/bin/env python3
"""추가 정정 (fixes_ko.py · fixes_en.py 다음에 실행).

1. 람세스 2세 = 출애굽 파라오 서술을 학설 소개로 바꿈 (한국어·영어)
2. 음성 해설(오디오) 전부 제거 — 녹음이 정정 전 원문이라 고친 본문과 내용이 달라서

사용법: python3 tools/fixes_extra.py data/tour.js
"""
import sys

from fixlib import load_tour, save_tour, finder

path = sys.argv[1] if len(sys.argv) > 1 else "data/tour.js"
tour = load_tour(path)


def paragraph(artefact, contains):
    for b in artefact["blocks"]:
        if b.get("text") and contains in "".join(s.get("t", "") for s in b["text"]):
            return b
    raise AssertionError(f"'{artefact['title']}'에서 문단을 찾지 못했습니다: {contains!r}")


# ---------------------------------------------------------------- 1. 출애굽 파라오
ko = finder(tour, "ko")("egypt", "d9872d5a82")  # 람세스 2세
paragraph(ko, "출애굽 당시의 파라오")["text"] = [
    {"t": "출애굽 당시의 파라오는 성경과 이집트 기록 어디에도 이름이 나오지 않아 확정할 수 없습니다.", "b": 1, "h": "red"}
]
paragraph(ko, "람세스 2세로 추정")["text"] = [
    {"t": "후기 연대설(기원전 13세기)에서는 람세스 2세를, 전기 연대설(기원전 15세기, 왕상 6:1)에서는 투트모세 3세나 아멘호텝 2세를 꼽습니다."}
]

en = finder(tour, "en")("egypt", "233d024bfa")  # Ramses II
paragraph(en, "which Pharaoh")["text"] = [
    {"t": "The Pharaoh of the Exodus is not named in the Bible or in any Egyptian record, so he cannot be identified "
          "with certainty. Those who hold to a late date (13th century BC) point to Ramses II; those who hold to an "
          "early date (15th century BC, 1 Kings 6:1) suggest Thutmose III or Amenhotep II.", "b": 1, "h": "red"}
]
p = paragraph(en, "Ramses II, in particular")
for s in p["text"]:
    s["t"] = s["t"].replace(
        "He was, as described in the Bible, a truly stubborn king.",
        "In Exodus, Pharaoh is portrayed as a king who refused the LORD's command; this statue alone cannot tell us "
        "whether Ramses II was that Pharaoh.",
    )

# ---------------------------------------------------------------- 2. 오디오 제거
removed = 0


def strip_audio(blocks):
    global removed
    out = []
    for b in blocks or []:
        if b.get("type") == "audio":
            removed += 1
            continue
        if b.get("children"):
            b["children"] = strip_audio(b["children"])
        out.append(b)
    return out


for lang in tour["langs"].values():
    for r in lang["rooms"]:
        if r.get("route"):
            r["route"]["blocks"] = strip_audio(r["route"]["blocks"])
        for a in r["artefacts"]:
            a["blocks"] = strip_audio(a["blocks"])
            a.pop("seconds", None)  # 재생 시간(오디오 길이) 표시도 제거

save_tour(path, tour)
print(f"extra fixes applied (audio blocks removed: {removed}).")
