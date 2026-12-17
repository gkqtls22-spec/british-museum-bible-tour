#!/usr/bin/env python3
"""검토 문구 수정 (fixes_extra.py 다음에 실행).

Antigravity가 data/tour.js를 직접 고쳤던 문구 수정(한국어·영어 62곳)을 다시 적용합니다.
주로 "성경이 사실임을 입증한다"처럼 단정적인 표현을 "역사적 배경을 이해하는 데 도움을 준다"는 식으로
완화한 것입니다. 수정 목록은 tools/review_edits.json 에 있습니다(바꾸기 전 문구 old → 바꾼 문구 new).

노션 원문이 바뀌어 'old' 문구를 찾지 못하면 멈추고 어느 유물인지 알려 줍니다.

사용법: python3 tools/fixes_review.py data/tour.js
"""
import json
import os
import sys

from fixlib import load_tour, save_tour

path = sys.argv[1] if len(sys.argv) > 1 else "data/tour.js"
edits = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "review_edits.json"), encoding="utf-8"))
tour = load_tour(path)


def blocks_of(e):
    room = next(r for r in tour["langs"][e["lang"]]["rooms"] if r["id"] == e["room"])
    if e["artefact"] == "route":
        return room["route"]["blocks"]
    return next(a for a in room["artefacts"] if a["id"] == e["artefact"])["blocks"]


def all_spans(blocks):
    for b in blocks:
        yield from b.get("text") or []
        yield from all_spans(b.get("children") or [])


def span_at(blocks, path, idx):
    try:
        b = blocks[path[0]]
        for i in path[1:]:
            b = b["children"][i]
        return b["text"][idx]
    except (IndexError, KeyError, TypeError):
        return None


problems = []
for e in edits:
    blocks = blocks_of(e)
    span = span_at(blocks, e["path"], e["span"])
    if not span or span["t"] != e["old"]:
        # 위치가 달라졌으면 같은 문구를 본문 전체에서 찾기 (딱 하나일 때만)
        same = [s for s in all_spans(blocks) if s["t"] == e["old"]]
        span = same[0] if len(same) == 1 else None
    if span is None:
        already = any(s["t"] == e["new"] for s in all_spans(blocks))
        if not already:
            problems.append(f"{e['lang']}/{e['room']}/{e.get('title', e['artefact'])}: {e['old'][:60]!r}")
        continue
    span["t"] = e["new"]

if problems:
    sys.exit("다음 문구를 찾지 못했습니다(노션 원문이 바뀌었을 수 있음):\n  " + "\n  ".join(problems))

save_tour(path, tour)
print(f"review edits applied: {len(edits)}")
