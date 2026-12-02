"""usage: oga_get.py slug ... : download every audio/zip file of OGA pages to /tmp/sfx_raw/oga/<slug>/"""
import sys, os, time, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oga import page, UA


def dl(slug):
    t, a, l, files = page(slug)
    d = f"/tmp/sfx_raw/oga/{slug}"
    os.makedirs(d, exist_ok=True)
    print(f"## {slug} | {t} | {a} | {l}")
    for u in files:
        ext = u.rsplit(".", 1)[-1].lower()
        if ext not in ("ogg", "wav", "mp3", "flac", "zip", "oga"):
            continue
        out = d + "/" + urllib.parse.unquote(u.rsplit("/", 1)[-1]).replace(" ", "_")
        if os.path.exists(out):
            continue
        try:
            open(out, "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read())
        except Exception as e:
            print("  fail", u, e)
        time.sleep(1)
    os.system(f"ls -S {d} | head -12 | tr '\\n' ' '; echo")


for s in sys.argv[1:]:
    dl(s)
