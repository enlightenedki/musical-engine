"""Print onset times: onsets_cli.py file [start] [dur]"""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sfxlib import *

a = decode(sys.argv[1]).mean(1)
s = float(sys.argv[2]) if len(sys.argv) > 2 else 0
d = float(sys.argv[3]) if len(sys.argv) > 3 else 12
seg = a[int(s * SR):int((s + d) * SR)]
n, t = onsets(seg, 0.005)
print(sys.argv[1].split("/")[-1], "dur", round(len(a) / SR, 1), "onsets", n)
print(" ".join(f"{x + s:.2f}" for x in t))
