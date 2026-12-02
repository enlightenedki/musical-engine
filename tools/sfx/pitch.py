"""Dominant-frequency track: pitch.py file [step_s] [fmin] [fmax]"""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sfxlib import *

f = sys.argv[1]
st = float(sys.argv[2]) if len(sys.argv) > 2 else 0.25
fmin = float(sys.argv[3]) if len(sys.argv) > 3 else 200
fmax = float(sys.argv[4]) if len(sys.argv) > 4 else 3000
m = decode(f).mean(1)
n = int(0.2 * SR)
out = []
for i in range(0, len(m) - n, int(st * SR)):
    s = m[i:i + n]
    sp = np.abs(np.fft.rfft(s * np.hanning(n), 8 * n))
    fr = np.fft.rfftfreq(8 * n, 1 / SR)
    k = (fr > fmin) & (fr < fmax)
    out.append(int(fr[k][np.argmax(sp[k])]))
print(f.split("/")[-1], "step", st)
print(" ".join(map(str, out)))
