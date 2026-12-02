"""Build assets/sfx/*.wav from specs and write manifest.json + CREDITS.md.
usage: build.py [role ...]   (no args = all roles in specs)
"""
import sys, os, re, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from sfxlib import *
import specs_kenney, specs_other
try:
    import specs_music
    MUSIC = specs_music.SPECS
except ImportError:
    MUSIC = []

OUT = "/tmp/hoplite/workspace/assets/sfx/"
SPECS = specs_other.SPECS + specs_kenney.SPECS


def lufs(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    return float(m[-1]) if m else None


def make_loop(x, xf=1.0):
    n = int(xf * SR)
    if len(x) < 4 * n:
        return x
    t = np.linspace(0, np.pi / 2, n)[:, None]
    tail = x[-n:] * np.cos(t) + x[:n] * np.sin(t)
    return np.concatenate([x[n:-n], tail])


def render(sp):
    src = sp.get("src_fn") or sp["src"]
    if callable(src):
        a = src()
    else:
        if not os.path.exists(src):
            return None
        a = decode(src)
        s = int(sp.get("start", 0) * SR)
        e = int(sp["end"] * SR) if sp.get("end") else len(a)
        a = a[s:e]
    stereo = sp.get("stereo", False)
    if stereo:
        c = np.corrcoef(a[:, 0], a[:, 1])[0, 1] if a[:, 0].std() > 0 and a[:, 1].std() > 0 else 1
        stereo = c < 0.98
    if not stereo:
        a = a.mean(1, keepdims=True)
    if sp.get("loop"):
        a = make_loop(a)
        return normalise(a)
    m = np.abs(a).max(1)
    idx = np.where(m > m.max() * 10 ** (-50 / 20))[0]
    if len(idx):
        a = a[max(0, idx[0] - 240): min(len(a), idx[-1] + 240)]
    return normalise(fade(a, 10))


def main(only):
    entries = []
    for sp in SPECS:
        if only and sp["role"] not in only:
            continue
        a = render(sp)
        if a is None:
            print("SKIP (source missing)", sp["role"])
            continue
        path = OUT + sp["role"] + ".wav"
        write_wav(path, a)
        an = analyse(a)
        an["lufs_integrated"] = lufs(path)
        entries.append(dict(role=sp["role"], file=sp["role"] + ".wav", duration_s=an["duration_s"], channels=a.shape[1],
                            title=sp["title"], source_page=sp["source_page"], download_url=sp["download_url"], author=sp["author"],
                            license=sp["license"], confidence=sp["confidence"], analysis=an, notes=sp["notes"]))
        print(sp["role"], an["duration_s"], a.shape[1], an["rms_dbfs"], an["centroid_hz"], an["onsets"], an["period_s"])
    mp = OUT + "manifest.json"
    old = json.load(open(mp)) if os.path.exists(mp) else []
    new_roles = {e["role"] for e in entries}
    merged = [e for e in old if e["role"] not in new_roles] + entries
    keep = {sp["role"] for sp in SPECS} | {e["role"] for e in merged if e["role"].startswith("music_")}
    merged = [e for e in merged if e["role"] in keep]
    for fn in os.listdir(OUT):
        if fn.endswith(".wav") and fn[:-4] not in keep:
            os.remove(OUT + fn)
    merged.sort(key=lambda e: e["role"])
    json.dump(merged, open(mp, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main(set(sys.argv[1:]))
