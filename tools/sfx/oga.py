"""OpenGameArt helper (CC0 only via licence filter tid=4).
usage: oga.py search <type 13|12> <keywords>   -> slugs
       oga.py page <slug>                      -> title / author / licence field / file urls
"""
import sys, re, time, urllib.request, urllib.parse

UA = {"User-Agent": "sbros-video-build/1.0"}


def fetch(url):
    for i in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf8", "replace")
        except Exception as e:
            print("retry", e, file=sys.stderr)
            time.sleep(10 * (i + 1))
    raise SystemExit("fail")


def search(tid, kw):
    q = urllib.parse.urlencode({"keys": kw, "field_art_type_tid[]": tid, "field_art_licenses_tid[]": 4})
    h = fetch("https://opengameart.org/art-search-advanced?" + q)
    seen = []
    for m in re.finditer(r'href="/content/([^"#?]+)"', h):
        s = m.group(1)
        if s not in seen and s not in ("faq", "terms"):
            seen.append(s)
    return seen


def page(slug):
    h = fetch("https://opengameart.org/content/" + slug)
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    title = t.group(1).split("|")[0].strip() if t else "?"
    lic = re.search(r"License\(s\):.*?field-item even\">(.*?)</div>", h, re.S)
    lic = re.sub(r"<[^>]+>", " ", lic.group(1)).strip() if lic else "?"
    au = re.search(r"""class=['"]username['"][^>]*>\s*<a[^>]*>(.*?)</a>""", h, re.S) or re.search(r"Submitted by.*?>([^<>]+)</a>", h, re.S)
    au = re.sub(r"<[^>]+>", "", au.group(1)).strip() if au else "?"
    files = sorted(set(re.findall(r'https://opengameart.org/sites/default/files/(?!styles|license|audio_preview|pictures|comment)[^"\'<> ]+', h)))
    return title, au, lic, files


if __name__ == "__main__":
    if sys.argv[1] == "search":
        for kw in sys.argv[3:]:
            print("##", kw, " ".join(search(sys.argv[2], kw)))
            time.sleep(2)
    else:
        for s in sys.argv[2:]:
            t, a, l, f = page(s)
            print(f"## {s} | {t} | {a} | {l}")
            for u in f:
                print("   ", u)
            time.sleep(2)


