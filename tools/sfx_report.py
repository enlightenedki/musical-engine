"""Print what the manifest says about some roles and measure the music candidates (level over time, L/R correlation)."""
import glob
import json
import os
import subprocess
import sys

import numpy as np

m = json.load(open("assets/sfx/manifest.json"))
for e in m:
    if e["role"] in sys.argv[1:]:
        print(f"## {e['role']} | {e.get('duration_s')} s | {e.get('license')} | {e.get('author')} | {e.get('title')} | {e.get('source_page')}")
        print("   ", (e.get("notes") or "")[:330])
for name in sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob("assets/sfx/music_*.flac")):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"assets/sfx/{name}.flac", "-ac", "2", "-ar", "24000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
    mid, side = a.mean(1), (a[:, 0] - a[:, 1]) / 2
    r = float(np.corrcoef(a[:, 0], a[:, 1])[0, 1])
    win = 24000 * 10
    lv = [20 * np.log10(np.sqrt((mid[i:i + win] ** 2).mean()) + 1e-9) for i in range(0, len(mid) - win, win)]
    sp = np.abs(np.fft.rfft(mid[:24000 * 60] * np.hanning(min(len(mid), 24000 * 60))))
    fr = np.fft.rfftfreq(min(len(mid), 24000 * 60), 1 / 24000)
    cen = float((sp * fr).sum() / sp.sum())
    bands = [(0, 60), (60, 150), (150, 400), (400, 1000), (1000, 3000), (3000, 12000)]
    e = [float((sp[(fr >= lo) & (fr < hi)] ** 2).sum()) for lo, hi in bands]
    tot = sum(e)
    print(f"{name}: {len(a) / 24000:.0f}s  L/R corr {r:+.2f}  mid {20 * np.log10(np.sqrt((mid ** 2).mean())):.1f} dB  side {20 * np.log10(np.sqrt((side ** 2).mean()) + 1e-9):.1f} dB  centroid {cen:.0f} Hz")
    print("   level per 10 s:", " ".join(f"{x:.0f}" for x in lv))
    print("   energy share by band (<60, 60-150, 150-400, 400-1k, 1-3k, 3k+):", " ".join(f"{100 * x / tot:.0f}%" for x in e))
