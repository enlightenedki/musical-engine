"""Download OGA file names (relative to /sites/default/files/) to /tmp/sfx_raw/oga/. usage: oga_dl.py name ..."""
import sys, os, time, urllib.request, urllib.parse

os.makedirs("/tmp/sfx_raw/oga", exist_ok=True)
for n in sys.argv[1:]:
    out = "/tmp/sfx_raw/oga/" + n.replace("%20", "_").replace("/", "_")
    if os.path.exists(out):
        continue
    url = "https://opengameart.org/sites/default/files/" + (n if "%" in n else urllib.parse.quote(n))
    for i in range(4):
        try:
            d = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "sbros-video-build/1.0"}), timeout=120).read()
            open(out, "wb").write(d)
            print("ok", n, len(d) // 1000, "KB", flush=True)
            break
        except Exception as e:
            print("retry", n, e, flush=True)
            time.sleep(8 * (i + 1))
    time.sleep(1)
