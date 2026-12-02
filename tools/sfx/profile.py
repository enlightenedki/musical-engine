"""Per-window profile: usage profile.py file [win_s] [dominant]   (rms dB, centroid, dominant freq, onsets per window)"""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sfxlib import *

f = sys.argv[1]
w = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
a = decode(f)
m = a.mean(1)
n = int(w * SR)
mx = np.abs(m).max()
print(f.split("/")[-1], "dur", round(len(m) / SR, 2), "peak dB", round(db(mx), 1), "stereo-corr", round(float(np.corrcoef(a[:, 0], a[:, 1])[0, 1]), 2) if a[:, 0].std() > 0 and a[:, 1].std() > 0 else 1)
for i in range(0, len(m) - n // 2, n):
    s = m[i:i + n]
    if len(s) < 512:
        continue
    sp = np.abs(np.fft.rfft(s * np.hanning(len(s))))
    fr = np.fft.rfftfreq(len(s), 1 / SR)
    dom = fr[1:][np.argmax(sp[1:])]
    on, _ = onsets(s)
    print(f"{i / SR:6.1f}s rms {db(np.sqrt((s ** 2).mean())):6.1f} cent {centroid(s):6.0f} dom {dom:6.0f} ons {on}")
