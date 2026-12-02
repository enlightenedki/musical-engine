"""Music profile: music_probe.py file ... -> duration, RMS dB per 10 s, centroid, onsets/s, low-band (<200Hz) share, spectral flux."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sfxlib import *


def prof(f):
    a = decode(f)
    m = a.mean(1)
    d = len(m) / SR
    steps = []
    for i in range(0, len(m), 10 * SR):
        s = m[i:i + 10 * SR]
        if len(s) > SR:
            steps.append(round(db(np.sqrt((s ** 2).mean()))))
    n, _ = onsets(m, 0.01)
    sp = np.abs(np.fft.rfft(m[: min(len(m), 60 * SR)]))
    fr = np.fft.rfftfreq(min(len(m), 60 * SR), 1 / SR)
    low = float((sp[fr < 200] ** 2).sum() / (sp ** 2).sum())
    return d, steps, centroid(m[: 30 * SR]), n / d, low, np.corrcoef(a[:, 0], a[:, 1])[0, 1]


if __name__ == "__main__":
    for f in sys.argv[1:]:
        d, st, c, od, low, corr = prof(f)
        print(f.split("/")[-1], f"dur {d:.0f}s centroid {c:.0f} onsets/s {od:.2f} low<200Hz {low:.2f} stereo-corr {corr:.2f}")
        print("   rms/10s:", " ".join(map(str, st[:26])))
