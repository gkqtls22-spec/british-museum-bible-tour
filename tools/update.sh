#!/bin/sh
# 노션 원본을 다시 가져와 웹사이트 데이터를 만들고, 내용 정정을 다시 적용합니다.
#   sh tools/update.sh            노션에서 새로 받아서 다시 만들기
#   sh tools/update.sh --offline  받아 둔 .notion-cache 로만 다시 만들기
set -e
cd "$(dirname "$0")/.."
if [ "$1" != "--offline" ]; then
  python3 tools/notion_fetch.py .notion-cache
fi
python3 tools/build_tour.py . .notion-cache
python3 tools/fixes_ko.py data/tour.js
python3 tools/fixes_en.py data/tour.js
python3 tools/fixes_extra.py data/tour.js
python3 tools/fixes_review.py data/tour.js
python3 tools/site_overrides.py data/tour.js
python3 tools/download_media.py . .notion-cache
echo "완료: data/tour.js"
