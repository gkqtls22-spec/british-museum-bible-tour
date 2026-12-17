"""data/tour.js 내용 정정 스크립트(fixes_*.py)에서 함께 쓰는 도우미 함수."""
import json
import re

PREFIX = "window.TOUR = "


def load_tour(path):
    raw = open(path, encoding="utf-8").read()
    assert raw.startswith(PREFIX), f"{path} 형식이 예상과 다릅니다"
    return json.loads(raw[len(PREFIX):].rstrip().rstrip(";"))


def save_tour(path, tour):
    with open(path, "w", encoding="utf-8") as f:
        f.write(PREFIX + json.dumps(tour, ensure_ascii=False, indent=1) + ";\n")


def finder(tour, lang):
    rooms = {r["id"]: r for r in tour["langs"][lang]["rooms"]}

    def art(room_id, art_id):
        for a in rooms[room_id]["artefacts"]:
            if a["id"] == art_id:
                return a
        raise KeyError(f"{lang}/{room_id}/{art_id} 유물을 찾을 수 없습니다")

    return art


def _walk(blocks):
    for b in blocks or []:
        yield b
        yield from _walk(b.get("children"))


def _spans_of(b):
    if b.get("text"):
        yield b["text"]
    for row in b.get("rows") or []:
        yield from row


def _replace_across(spans, old, new):
    """여러 서식 조각(span)에 걸쳐 있는 문구도 바꿉니다. 바뀐 첫 조각의 서식을 따릅니다."""
    full = "".join(s.get("t", "") for s in spans)
    pos = full.find(old)
    if pos < 0:
        return False
    end, off, first = pos + len(old), 0, True
    for s in spans:
        t = s.get("t", "")
        s0, s1 = off, off + len(t)
        off = s1
        if s1 <= pos or s0 >= end:
            continue
        a, b = max(pos, s0) - s0, min(end, s1) - s0
        s["t"] = t[:a] + (new if first else "") + t[b:]
        first = False
    return True


def sub(artefact, old, new):
    """유물 본문에서 문구를 바꿉니다. 문구가 없으면 오류를 냅니다(노션 원문이 바뀐 경우 알 수 있도록)."""
    n = 0
    for b in _walk(artefact["blocks"]):
        for spans in _spans_of(b):
            while _replace_across(spans, old, new):
                n += 1
                if old in new:
                    break
    assert n, f"'{artefact['title']}'에서 바꿀 문구를 찾지 못했습니다: {old!r}"


def set_text(artefact, contains, new_text, bold=False):
    """`contains`가 들어 있는 문단 전체를 `new_text`로 바꿉니다.

    번호 목록(numbered_list)이었던 문단은 일반 문단으로 바꿉니다(성경 절 번호를 직접 적기 위해).
    """
    for b in _walk(artefact["blocks"]):
        if b.get("text") and contains in "".join(s.get("t", "") for s in b["text"]):
            b["text"] = [{"t": new_text, "b": 1} if bold else {"t": new_text}]
            if b["type"] == "numbered_list":
                b["type"] = "text"
            return
    raise AssertionError(f"'{artefact['title']}'에서 문단을 찾지 못했습니다: {contains!r}")


def drop_blocks(artefact, containing):
    """`containing` 목록의 문구가 들어 있는 문단을 지웁니다."""
    def keep(b):
        t = "".join(s.get("t", "") for s in b.get("text") or [])
        return not any(c in t for c in containing)

    def prune(blocks):
        out = []
        for b in blocks:
            if keep(b):
                if b.get("children"):
                    b["children"] = prune(b["children"])
                out.append(b)
        return out

    before = sum(1 for _ in _walk(artefact["blocks"]))
    artefact["blocks"] = prune(artefact["blocks"])
    assert sum(1 for _ in _walk(artefact["blocks"])) < before, f"'{artefact['title']}'에서 지울 문단을 찾지 못했습니다"


_REF = re.compile(r"(\d+)\s*:\s*(\d+)")
_LEADING_NUM = re.compile(r"^\s*\d+\.?\s")


def number_verses(tour, lang):
    """성경 구절 상자 안의 자동 번호 목록(1. 2. 3.)을 실제 절 번호로 바꿉니다.

    상자 첫 줄의 참조(예: '(나훔 3:1-3)', '(Nahum 3:1-3)')에서 시작 절을 읽습니다.
    """
    changed = 0

    def fix(children):
        nonlocal changed
        ref_text = "".join(s.get("t", "") for s in (children[0].get("text") or [])) if children else ""
        m = _REF.search(ref_text)
        verse = int(m.group(2)) if m else None
        for b in children:
            if b.get("type") != "numbered_list":
                continue
            b["type"] = "text"
            if verse is not None and b.get("text"):
                first = b["text"][0]
                first["t"] = f"{verse} " + _LEADING_NUM.sub("", first["t"].lstrip(), count=1)
                verse += 1
            changed += 1

    def walk(blocks):
        for b in blocks or []:
            if b.get("children"):
                if any(c.get("type") == "numbered_list" for c in b["children"]):
                    fix(b["children"])
                walk(b["children"])

    for r in tour["langs"][lang]["rooms"]:
        walk((r.get("route") or {}).get("blocks"))
        for a in r["artefacts"]:
            walk(a["blocks"])
    return changed
