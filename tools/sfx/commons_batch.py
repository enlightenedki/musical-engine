"""Run many Commons audio searches/categories, append free-licence hits to /tmp/sfx_raw/cands.tsv.
usage: commons_batch.py query1 query2 ...   (prefix 'cat:' for a category)
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from commons_search import get, OK

OUT = "/tmp/sfx_raw/cands.tsv"
seen = set()
if os.path.exists(OUT):
    seen = {l.split("\t")[0] for l in open(OUT, encoding="utf8")}
rows = []
for q in sys.argv[1:]:
    if q.startswith("cat:"):
        d = get({"action": "query", "generator": "categorymembers", "gcmtitle": q[4:], "gcmtype": "file",
                 "gcmlimit": 80, "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "format": "json"})
    else:
        d = get({"action": "query", "generator": "search", "gsrsearch": "filetype:audio " + q,
                 "gsrnamespace": 6, "gsrlimit": 40, "prop": "imageinfo",
                 "iiprop": "url|extmetadata|size|mime", "format": "json"})
    n = 0
    for p in d.get("query", {}).get("pages", {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {})
        lic = em.get("LicenseShortName", {}).get("value", "?")
        if not any(lic.lower().startswith(o) for o in OK):
            continue
        t = p["title"]
        if t in seen:
            continue
        seen.add(t)
        desc = em.get("ImageDescription", {}).get("value", "").replace("\n", " ").replace("\t", " ")
        desc = __import__("re").sub("<[^>]+>", "", desc)[:160]
        auth = __import__("re").sub("<[^>]+>", "", em.get("Artist", {}).get("value", "?"))[:60]
        rows.append("\t".join([t, lic, ii.get("url", ""), str(ii.get("size", 0) // 1000), auth, desc]))
        n += 1
    print(f"{q}: {n} new free hits"); import time; time.sleep(2)
with open(OUT, "a", encoding="utf8") as f:
    for r in rows:
        f.write(r + "\n")
        print(r.split("\t")[0][5:], "|", r.split("\t")[1], "|", r.split("\t")[3] + "KB")
