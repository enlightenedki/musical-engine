"""Print the energy envelope of a clip window to pick a clean cut point."""
import json, sys, wave
import numpy as np

clip, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
T = json.load(open("build/transcripts.json"))
w = wave.open(f"build/{clip}.wav")
a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
print([tuple(x) for x in T[clip]["words"] if t0 - 0.6 <= x[0] <= t1 + 0.3])
hop = 240
seg = a[int(t0 * 48000):int(t1 * 48000)]
fr = seg[:len(seg) // hop * hop].reshape(-1, hop)
db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-7)
for i in range(0, len(db), 20):
    print(f"{t0 + i * 0.005:.2f}:", " ".join(str(int(x)) for x in db[i:i + 20]))
