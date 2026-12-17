#!/usr/bin/env python3
"""build_tour.py 가 만든 media.json 목록의 이미지·음성을 media/ 폴더로 내려받습니다(이미 있으면 건너뜀).

사용법: python3 tools/download_media.py <사이트 폴더> [캐시 폴더]
"""
import json
import os
import sys
import urllib.parse
import urllib.request

from notion_ids import SITE

OUT = sys.argv[1]
CACHE = sys.argv[2] if len(sys.argv) > 2 else os.path.join(OUT, ".notion-cache")
HEADERS = {"user-agent": "Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/120 Safari/537.36"}


def get(url, data=None, headers=HEADERS):
    return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=120).read()


def download(m):
    path = os.path.join(OUT, m["out"])
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return False
    if m["kind"] == "image":
        url = f"{SITE}/image/{urllib.parse.quote(m['src'], safe='')}?table=block&id={m['id']}&spaceId={m['space']}&width=1400&cache=v2"
    else:
        body = {"urls": [{"url": m["src"], "permissionRecord": {"table": "block", "id": m["id"], "spaceId": m["space"]}}]}
        signed = json.loads(get(f"{SITE}/api/v3/getSignedFileUrls", json.dumps(body).encode(), {**HEADERS, "content-type": "application/json"}))
        url = urllib.parse.quote(signed["signedUrls"][0], safe=":/?&=%+")  # 한글 파일명 대응
    data = get(url)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return True


media = json.load(open(os.path.join(CACHE, "media.json")))
new, fails = 0, []
for m in media:
    try:
        new += download(m)
    except Exception as e:  # 하나가 실패해도 나머지는 계속
        fails.append((m["out"], str(e)))
print(f"media: {len(media)} total, {new} downloaded, {len(fails)} failed")
for f in fails:
    print("  FAILED", *f)
sys.exit(1 if fails else 0)
