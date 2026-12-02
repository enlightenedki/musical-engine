"""Collect title/author/licence for OGA slugs into /tmp/sfx_raw/oga_meta.json"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oga import page

OUT = "/tmp/sfx_raw/oga_meta.json"
meta = json.load(open(OUT)) if os.path.exists(OUT) else {}
for s in sys.argv[1:]:
    if s in meta:
        continue
    t, a, l, f = page(s)
    meta[s] = {"title": t, "author": a, "license": l, "url": "https://opengameart.org/content/" + s}
    print(s, "|", t, "|", a, "|", l, flush=True)
    time.sleep(1.5)
json.dump(meta, open(OUT, "w"), indent=1, ensure_ascii=False)
