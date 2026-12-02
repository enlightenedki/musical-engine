"""Search Wikimedia Commons audio; print only CC0 / public-domain hits.
usage: commons_search.py "terms" [more terms...]   or   commons_search.py --cat "Category:Name"
"""
import json, sys, urllib.parse, urllib.request

UA = {"User-Agent": "sbros-video-build/1.0 (sfx sourcing)"}
API = "https://commons.wikimedia.org/w/api.php"
OK = ("cc0", "public domain", "cc-zero", "pd")


def get(params):
    import time
    for i in range(6):
        try:
            return _get(params)
        except Exception as e:
            print("retry", e, file=sys.stderr); time.sleep(8 * (i + 1))
    raise SystemExit("giving up")


def _get(params):
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=30))


def show(pages, only_free=True):
    for p in sorted(pages.values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {})
        lic = em.get("LicenseShortName", {}).get("value", "?")
        if only_free and not any(lic.lower().startswith(o) for o in OK):
            continue
        desc = em.get("ImageDescription", {}).get("value", "")[:110].replace("\n", " ")
        print(f"{p['title']} | {lic} | {ii.get('size',0)//1000}KB | {desc}")


def search(q):
    d = get({"action": "query", "generator": "search", "gsrsearch": "filetype:audio " + q,
             "gsrnamespace": 6, "gsrlimit": 40, "prop": "imageinfo",
             "iiprop": "url|extmetadata|size|mime", "format": "json"})
    show(d.get("query", {}).get("pages", {}))


def cat(c):
    d = get({"action": "query", "generator": "categorymembers", "gcmtitle": c, "gcmtype": "file",
             "gcmlimit": 60, "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "format": "json"})
    show(d.get("query", {}).get("pages", {}))


if __name__ == "__main__":
    if sys.argv[1] == "--cat":
        cat(sys.argv[2])
    else:
        for q in sys.argv[1:]:
            print("##", q)
            search(q)
