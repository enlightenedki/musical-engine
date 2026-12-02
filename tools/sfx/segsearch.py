"""Find the most periodic windows: segsearch.py file win_s lo_s hi_s [step_s] -> top 5 windows by envelope autocorr peak."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sfxlib import *

f, w, lo, hi = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
step = float(sys.argv[5]) if len(sys.argv) > 5 else 2.0
m = decode(f).mean(1)
res = []
for s in np.arange(0, len(m) / SR - w + 0.01, step):
    seg = m[int(s * SR):int((s + w) * SR)]
    e = envelope(seg, 0.02)
    e = np.log(e + 1e-5)
    e = e - e.mean()
    ac = np.correlate(e, e, "full")[len(e) - 1:]
    ac = ac / (ac[0] + 1e-9)
    a, b = int(lo / 0.02), int(hi / 0.02)
    k = int(np.argmax(ac[a:b])) + a
    res.append((ac[k], s, k * 0.02, db(np.sqrt((seg ** 2).mean()))))
res.sort(reverse=True)
print(f.split("/")[-1])
for r in res[:5]:
    print(f"  start {r[1]:6.1f}s  acpeak {r[0]:.2f}  period {r[2]:.2f}s  rms {r[3]:.1f}dB")
