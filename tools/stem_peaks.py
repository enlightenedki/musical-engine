"""Where are the highest sample peaks in a stem? (python tools/stem_peaks.py fx)"""
import sys
import wave

import numpy as np

w = wave.open(f"build/stem_{sys.argv[1]}.wav")
x = np.abs(np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, 2)).max(1) / 32768
n = 4800
fr = x[:len(x) // n * n].reshape(-1, n).max(1)
top = np.argsort(fr)[::-1]
seen = []
for i in top:
    if all(abs(i - j) > 10 for j in seen):
        seen.append(i)
    if len(seen) >= 14:
        break
print("  ".join(f"{i * 0.1:.1f}s:{20 * np.log10(fr[i] + 1e-9):.1f}" for i in sorted(seen)))
