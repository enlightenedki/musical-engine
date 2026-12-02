"""Draw every shot of the current episode at its edges and middle, and the ad break, to catch errors before a long render."""
import sys
import time
import traceback

sys.path.insert(0, "src")
import skia

import adbreak
import render
from stage import SHOTS

s = skia.Surface(render.W, render.H)
bad, t0 = 0, time.time()
for i, sh in enumerate(SHOTS):
    d = sh["t1"] - sh["t0"]
    for t in (sh["t0"] + 0.001, sh["t0"] + 0.13, sh["t0"] + d * 0.45, sh["t1"] - 0.03):
        try:
            render.draw_frame(s.getCanvas(), t)
        except Exception:
            bad += 1
            print("FAILED", sh["name"], round(t, 2), traceback.format_exc().strip().splitlines()[-3:], flush=True)
            break
if adbreak.ENABLED:
    adbreak.prepare()
    for b in (0.05, 0.4, 3.0, adbreak.D - 0.2):
        try:
            render.draw_output(s.getCanvas(), adbreak.T_PAUSE + b)
        except Exception:
            bad += 1
            print("FAILED ad break", b, traceback.format_exc().strip().splitlines()[-3:], flush=True)
dt = time.time() - t0
n = len(SHOTS) * 4
print(f"{len(SHOTS)} shots, {bad} failed, {dt / n * 1000:.0f} ms per frame -> about {dt / n * render.FPS * adbreak.total() / 60 / 2:.0f} min on 2 workers")
