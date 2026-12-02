"""Balance check on the stems written by `STEMS=1 python src/audio.py`: loudest moments per bus, level against the voice."""
import wave

import numpy as np

SR = 48000


def load(name):
    w = wave.open(f"build/stem_{name}.wav")
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, 2).mean(1) / 32768


def st(x, win=0.4):
    n = int(win * SR)
    fr = x[:len(x) // n * n].reshape(-1, n)
    return 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)


v = st(load("voice"))
for name in ("fx", "amb", "music"):
    x = load(name)
    s = st(x)
    top = np.argsort(s)[::-1][:14]
    print(f"{name}: peak sample {20 * np.log10(np.abs(x).max() + 1e-9):.1f} dBFS; loudest 0.4 s windows (time: level / voice then):")
    print("   " + "  ".join(f"{i * 0.4:.1f}s:{s[i]:.0f}/{v[i]:.0f}" for i in sorted(top)))
    over = [(i * 0.4, s[i], v[i]) for i in range(len(s)) if v[i] > -30 and s[i] > v[i] - 6]
    print(f"   windows where it comes within 6 dB of active speech: {len(over)}", " ".join(f"{t:.1f}s({a:.0f}/{b:.0f})" for t, a, b in over[:16]))
    print("   level per 10 s:", " ".join(f"{20 * np.log10(np.sqrt((x[i:i + 10 * SR] ** 2).mean()) + 1e-9):.0f}" for i in range(0, len(x) - 5 * SR, 10 * SR)))
