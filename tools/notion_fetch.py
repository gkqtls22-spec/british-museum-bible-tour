#!/usr/bin/env python3
"""공개된 노션 사이트에서 투어 페이지 원본을 내려받아 .notion-cache/ 에 저장합니다.

사용법: python3 tools/notion_fetch.py [캐시 폴더]

주의: 노션 API 중 loadCachedPageChunkV2 는 오래된 캐시를 돌려줄 수 있어서(새로 게시한 페이지가 안 보임)
최신 내용을 주는 loadPageChunk 를 씁니다.
"""
import json
import os
import re
import sys
import urllib.request

from notion_ids import SITE, ROOT, KO_PAGE, EN_PAGE, KO_ROOMS, EN_ROOMS

CACHE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", ".notion-cache")
HEADERS = {"content-type": "application/json", "user-agent": "Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/120 Safari/537.36"}


def post(endpoint, body):
    req = urllib.request.Request(f"{SITE}/api/v3/{endpoint}", data=json.dumps(body).encode(), headers=HEADERS)
    return json.load(urllib.request.urlopen(req, timeout=60))


def unwrap(v):
    while isinstance(v, dict) and "value" in v and isinstance(v["value"], dict):
        v = v["value"]
    return v


def full_id(s):
    s = s.replace("-", "")
    return f"{s[:8]}-{s[8:12]}-{s[12:16]}-{s[16:20]}-{s[20:]}"


class Store:
    def __init__(self):
        self.r = {"block": {}, "collection": {}, "collection_view": {}}

    def absorb(self, d):
        for t in self.r:
            for k, v in d.get("recordMap", {}).get(t, {}).items():
                self.r[t][k] = unwrap(v)

    def load_page(self, page_id):
        cursor, chunk = {"stack": []}, 0
        while True:
            d = post("loadPageChunk", {"pageId": page_id, "limit": 100, "cursor": cursor, "chunkNumber": chunk, "verticalColumns": False})
            self.absorb(d)
            cur = d.get("cursor") or {}
            if not cur.get("stack"):
                break
            cursor, chunk = cur, chunk + 1
        # 한 번에 안 온 하위 블록 채우기
        for _ in range(30):
            missing = list({c for b in list(self.r["block"].values()) for c in (b.get("content") or []) if c not in self.r["block"]})
            if not missing:
                break
            self.absorb(post("syncRecordValuesMain", {"requests": [{"pointer": {"table": "block", "id": i}, "version": -1} for i in missing[:100]]}))
        if not self.r["block"].get(page_id):
            raise SystemExit(f"페이지를 읽을 수 없습니다(노션에서 게시되지 않았을 수 있음): {page_id}")


def fetch_top(page_id):
    s = Store()
    s.load_page(page_id)
    return s.r["block"]


def fetch_rooms(db_ids):
    s = Store()
    for db in db_ids:
        s.load_page(db)
        b = s.r["block"][db]
        rows = []
        for vid in b.get("view_ids", []):
            for r in s.r["collection_view"].get(vid, {}).get("page_sort", []):
                if r not in rows:
                    rows.append(r)
        name = "".join(x[0] for x in s.r["collection"].get(b.get("collection_id"), {}).get("name", [["?"]]))
        print(f"  {name}: {len(rows)} rows")
        for r in rows:
            s.load_page(r)
    return s.r


os.makedirs(CACHE, exist_ok=True)
for name, data in (
    ("ko_top.json", lambda: {**fetch_top(ROOT), **fetch_top(KO_PAGE)}),
    ("en_top.json", lambda: fetch_top(EN_PAGE)),
    ("ko_rooms.json", lambda: fetch_rooms(KO_ROOMS)),
    ("en_rooms.json", lambda: fetch_rooms(EN_ROOMS)),
):
    print("fetching", name)
    json.dump(data(), open(os.path.join(CACHE, name), "w"), ensure_ascii=False)
print("done →", os.path.abspath(CACHE))
