#!/bin/sh
# Download Kenney CC0 audio packs into /tmp/sfx_raw
cd /tmp/sfx_raw || exit 1
UA="Mozilla/5.0 (X11; Linux x86_64) sbros-video-build/1.0"
for s in rpg-audio impact-sounds interface-sounds ui-audio digital-audio sci-fi-sounds; do
  id=$(/tmp/venv/bin/python -c "print('assets/$s'.encode().hex())")
  rm -f cj
  curl -sL -A "$UA" -c cj https://kenney.nl/assets/$s -o /dev/null
  u=$(curl -s -A "$UA" -b cj -e https://kenney.nl/assets/$s -H "Accept: application/json" https://kenney.nl/download-link/$id | /tmp/venv/bin/python -c "import json,sys;print(json.load(sys.stdin)['url'])")
  curl -sL -A "$UA" -b cj -e https://kenney.nl/assets/$s "$u" -o k_$s.zip
  mkdir -p k_$s
  unzip -qo k_$s.zip -d k_$s
  echo $s $(find k_$s -type f | wc -l) $(du -sh k_$s.zip | cut -f1)
done
