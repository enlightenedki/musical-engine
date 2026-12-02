"""Print coarse envelope (10 buckets, dB rel. peak) for files: shows swell shape for whoosh candidates."""
import sys, glob
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sfxlib import *

for pat in sys.argv[1:]:
    for f in sorted(glob.glob(pat)):
        m = decode(f).mean(1)
        e = envelope(m, 0.01)
        if len(e) < 10:
            continue
        b = np.array_split(e, 10)
        v = np.array([x.mean() for x in b])
        v = 20 * np.log10(v / v.max() + 1e-6)
        print(f.split("/")[-1][:30].ljust(30), len(m) / SR, " ".join(f"{x:4.0f}" for x in v), "cent", round(centroid(m)))
