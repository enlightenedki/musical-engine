"""Download Commons files by (substring of) title from /tmp/sfx_raw/cands.tsv.
usage: commons_dl.py "title substring" ...   -> /tmp/sfx_raw/dl/<safe name>
"""
import sys, os, re, time, urllib.request

rows = [l.rstrip("\n").split("\t") for l in open("/tmp/sfx_raw/cands.tsv", encoding="utf8")]
os.makedirs("/tmp/sfx_raw/dl", exist_ok=True)
UA = {"User-Agent": "sbros-video-build/1.0 (sfx sourcing)"}
for q in sys.argv[1:]:
    hits = [r for r in rows if len(r) > 3 and q.lower() in r[0].lower() and r[2].startswith("http")]
    if not hits:
        print("NOT FOUND", q)
        continue
    r = hits[0]
    ext = r[2].rsplit(".", 1)[-1]
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", r[0][5:])
    out = f"/tmp/sfx_raw/dl/{name}"
    if os.path.exists(out) and os.path.getsize(out) > 0:
        print("have", name)
        continue
    for i in range(5):
        try:
            data = urllib.request.urlopen(urllib.request.Request(r[2], headers=UA), timeout=120).read()
            open(out, "wb").write(data)
            print("ok", name, len(data) // 1000, "KB", r[1])
            break
        except Exception as e:
            print("retry", name, e)
            time.sleep(6 * (i + 1))
    time.sleep(1.5)
