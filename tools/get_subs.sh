#!/bin/bash
cd /workspace/books/trustworthy-llms
python3 -c "import json;[print(e['id']) for e in json.load(open('meta/playlist.json'))['entries']]" | while read id; do
  [ -s subs/$id.en-orig.json3 ] && continue
  for try in 1 2 3 4 5; do
    yt-dlp --skip-download --write-auto-subs --sub-langs en-orig --sub-format json3 -o "subs/%(id)s.%(ext)s" "https://youtu.be/$id" >> logs/subs.log 2>&1
    [ -s subs/$id.en-orig.json3 ] && { echo "$id ok"; break; }
    echo "$id retry $try"; sleep $((30*try))
  done
  sleep 5
done
echo SUBS_DONE
