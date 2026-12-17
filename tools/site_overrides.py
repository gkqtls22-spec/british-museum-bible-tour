#!/usr/bin/env python3
"""노션 원본과 다르게 사이트에서만 바꿔 쓰는 설정.

- 상단 로고: 노션 표지(검은 배경의 넓은 배너) 대신 잘라 낸 로고 이미지 사용

사용법: python3 tools/site_overrides.py data/tour.js
"""
import os
import sys

from fixlib import load_tour, save_tour

path = sys.argv[1] if len(sys.argv) > 1 else "data/tour.js"
site = os.path.dirname(os.path.dirname(os.path.abspath(path)))
tour = load_tour(path)

LOGO = "media/hanbeet-church-logo.png"
if os.path.exists(os.path.join(site, LOGO)):
    tour["cover"] = LOGO

save_tour(path, tour)
print("site overrides applied.")
