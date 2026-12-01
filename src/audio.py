"""Assemble the voice edit, synthesize beeps / ambience / SFX and write build/audio.wav."""
import os
import wave

import numpy as np
from scipy.signal import butter, sosfiltfilt

from timeline import TL, ROOT, FPS, BEEP_LEN

SR = 48000
rng = np.random.default_rng(7)
at, end = TL.at, TL.end


def load(clip):
    w = wave.open(os.path.join(ROOT, "build", f"{clip}.wav"))
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def filt(x, kind, f):
    return sosfiltfilt(butter(2, f, kind, fs=SR, output="sos"), x).astype(np.float32)


def tt(d):
    return np.arange(int(d * SR)) / SR


def fade(x, a=0.008, r=0.008):
    x = x.copy()
    na, nr = int(a * SR), int(r * SR)
    if na:
        x[:na] *= np.linspace(0, 1, na)
    if nr:
        x[-nr:] *= np.linspace(1, 0, nr)
    return x


def noise(d):
    return rng.standard_normal(int(d * SR)).astype(np.float32)


class Mix:
    def __init__(self, dur):
        self.b = np.zeros((int(dur * SR) + SR, 2), np.float32)

    def add(self, x, t, gain=1.0, pan=0.0):
        i = int(t * SR)
        if i < 0:
            x, i = x[-i:], 0
        x = x[:len(self.b) - i]
        self.b[i:i + len(x), 0] += x * gain * (1 - max(pan, 0))
        self.b[i:i + len(x), 1] += x * gain * (1 + min(pan, 0))


# ---------- SFX ----------
def beep():
    t = tt(BEEP_LEN)
    x = np.sin(2 * np.pi * 770 * t) + np.sin(2 * np.pi * 1336 * t)
    x = np.tanh(x * 1.4) + 0.03 * noise(BEEP_LEN)
    return fade(filt(x.astype(np.float32), "bandpass", [300, 3400]), 0.004, 0.02) * 0.5


def thud(f0=95, d=0.45, click=0.3):
    t = tt(d)
    f = f0 * (1 + 1.2 * np.exp(-t / 0.03))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (d / 4))
    x += 0.5 * np.sin(2 * np.pi * 2 * np.cumsum(f) / SR) * np.exp(-t / (d / 7))
    x[:int(0.05 * SR)] += click * filt(noise(0.05), "bandpass", [800, 4000]) * np.exp(-tt(0.05) / 0.01)
    return fade(x.astype(np.float32), 0.001, 0.05)


def boom(d=2.2):
    t = tt(d)
    f = 48 * (1 + 0.9 * np.exp(-t / 0.08))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.6)
    x += 0.35 * np.sin(2 * np.pi * 3 * np.cumsum(f) / SR) * np.exp(-t / 0.35)
    x += 0.25 * filt(noise(d), "lowpass", 500) * np.exp(-t / 0.25)
    return fade(x.astype(np.float32), 0.002, 0.3)


def bell(freqs, d=0.9, tau=0.22):
    t = tt(d)
    x = sum(np.sin(2 * np.pi * f * t) / (i + 1) for i, f in enumerate(freqs)) * np.exp(-t / tau)
    return fade(x.astype(np.float32), 0.003, 0.05)


def tick():
    t = tt(0.05)
    x = np.sin(2 * np.pi * 1700 * t) * np.exp(-t / 0.006) + 0.6 * filt(noise(0.05), "highpass", 3000) * np.exp(-t / 0.003)
    return x.astype(np.float32)


def alarm(d=1.2):
    t = tt(d)
    f = np.where((t * 6).astype(int) % 2 == 0, 960, 770)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 6 * t)))
    return fade(filt(x.astype(np.float32), "lowpass", 3500), 0.01, 0.25)


def trill(d=0.45):
    t = tt(d)
    x = (np.sin(2 * np.pi * 1400 * t) + np.sin(2 * np.pi * 1880 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * t)))
    return fade(x.astype(np.float32), 0.01, 0.05) * 0.5


def breaths(d, period=0.78, strength=1.0):
    """Fast shallow breathing heard through a phone line."""
    out = np.zeros(int(d * SR), np.float32)
    n = noise(d)
    hi, lo = filt(n, "bandpass", [900, 3200]), filt(n, "bandpass", [350, 1400])
    t = tt(d) if len(tt(d)) == len(out) else np.arange(len(out)) / SR
    ph = (t / period) % 1.0
    inh = np.where(ph < 0.38, np.sin(np.pi * ph / 0.38) ** 2, 0)
    exh = np.where((ph > 0.48) & (ph < 0.95), np.sin(np.pi * (ph - 0.48) / 0.47) ** 2, 0)
    out = hi * inh * 0.9 + lo * exh * 0.7
    return fade(out.astype(np.float32), 0.3, 0.3) * strength


def gasp(d=0.7):
    n = noise(d)
    t = tt(d)
    x = filt(n, "bandpass", [700, 3300]) * (t / d) ** 1.6 * np.exp(-np.maximum(t - d * 0.85, 0) / 0.02)
    return fade(x.astype(np.float32), 0.02, 0.04)


def siren(d):
    t = tt(d)
    ph = (t / 2.6) % 1.0
    f = 620 + 640 * np.where(ph < 0.5, ph * 2, 2 - ph * 2) ** 1.3
    p = 2 * np.pi * np.cumsum(f) / SR
    x = 0.6 * np.sin(p) + 0.4 * np.tanh(3 * np.sin(p))
    return x.astype(np.float32)


def heartbeat(d, bpm=66):
    out = np.zeros(int(d * SR), np.float32)
    lub, dub = thud(70, 0.3, 0.0), thud(62, 0.26, 0.0) * 0.7
    k = 0.0
    while k < d - 0.7:
        for x, o in ((lub, 0), (dub, 0.27)):
            i = int((k + o) * SR)
            out[i:i + len(x)] += x[:len(out) - i]
        k += 60 / bpm
    return fade(out, 0.5, 0.5)


def drone(d):
    t = tt(d)
    x = np.zeros(len(t))
    for f, g, lf, ph in ((55, .5, .05, 0), (55.3, .35, .03, 1), (82.41, .3, .07, 2), (110, .28, .04, 3),
                         (130.81, .16, .06, 4), (164.81, .12, .045, 5), (220.4, .07, .08, 1.5), (261.6, .05, .033, 2.5)):
        x += g * np.sin(2 * np.pi * f * t + ph) * (0.6 + 0.4 * np.sin(2 * np.pi * lf * t + ph))
    air = filt(noise(d), "bandpass", [250, 900]) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.021 * t))
    return (x * 0.55 + air * 0.12).astype(np.float32)


def curve(d, pts):
    """Piecewise-linear automation, pts = [(t, value), ...]."""
    ts, vs = zip(*sorted(pts))
    return np.interp(tt(d), ts, vs).astype(np.float32)


def build():
    L = TL.total
    mx = Mix(L)

    # ---- voice edit ----
    clips, gains = {}, {}
    voice = np.zeros(int(L * SR) + SR, np.float32)
    for id in TL.order:
        it = TL.items[id]
        c = it["clip"]
        if c not in clips:
            a = load(c)
            fr = a[:len(a) // 480 * 480].reshape(-1, 480)
            rms = np.sqrt((fr ** 2).mean(1))
            gains[c] = 0.11 / np.sqrt((rms[rms > rms.max() * 0.1] ** 2).mean())
            clips[c] = a
        a = clips[c]
        i0, i1 = int(it["s"] * SR), min(int(it["e"] * SR), len(a))
        seg = a[i0:i1]
        edge = [20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-7) for s in (seg[:960], seg[-960:])]
        flag = "  <-- LOUD EDGE" if max(edge[0] if it["s"] > 0 else -99, edge[1]) > -32 else ""
        print(f"{id} {c} {it['s']:.2f}-{it['e']:.2f} edges {edge[0]:.0f}/{edge[1]:.0f} dB{flag}")
        seg = fade(seg, 0.012, 0.02) * gains[c]
        j = int(it["t0"] * SR)
        voice[j:j + len(seg)] += seg
    mx.add(voice, 0, 1.0)
    # per-frame speech envelope of Marina's lines for lip sync
    nfr = int(L * FPS) + 1
    env = np.zeros(nfr, np.float32)
    hop = SR // FPS
    for id in TL.order:
        it = TL.items[id]
        for f in range(int(it["t0"] * FPS), min(int(it["t1"] * FPS) + 1, nfr)):
            env[f] = np.sqrt((voice[f * hop:(f + 1) * hop] ** 2).mean())
    env = np.clip(env / 0.16, 0, 1)
    np.save(os.path.join(ROOT, "build", "env.npy"), env)

    # ---- beeps + stamps ----
    bp = beep()
    for id, ts in TL.beeps.items():
        for t in ts:
            mx.add(bp, t, 0.85)
    for id in ("b_help", "b_home", "b_name", "b_lock", "b_where", "b_floor", "b_door", "b_misha"):
        mx.add(thud(110, 0.35, 0.5), TL.beeps[id][-1] + BEEP_LEN + 0.12, 0.3)
    mx.add(thud(110, 0.35, 0.5), TL.beeps["b_age"][-1] + BEEP_LEN + 0.2, 0.3)
    for id in ("b_s1", "b_s2", "b_s3"):
        mx.add(thud(140, 0.25, 0.3), TL.beeps[id][0] + BEEP_LEN + 0.05, 0.2)

    # ---- scene SFX ----
    mx.add(boom(), 0.0, 0.5)
    mx.add(alarm(1.3), 0.15, 0.07)
    t_console = at("n01", "сказать")
    mx.add(boom(1.6), t_console - 0.03, 0.4)
    for k in range(3):
        mx.add(trill(), t_console + 0.1 + k * 0.75, 0.05)
    # countdown ticks while the timer runs
    t28, t29 = at("n02", "28"), at("n02", "29")
    k = t29
    while k > at("n02") - 0.2:
        mx.add(tick(), k, 0.16)
        k -= (t29 - t28)
    # breathing on the line
    b0 = at("n02", "здесь")
    mx.add(filt(breaths(end("m03") - b0 + 1.0), "bandpass", [300, 3400]), b0, 0.085)
    b1 = at("m29")
    mx.add(filt(breaths(at("n31") - b1, 0.74), "bandpass", [300, 3400]), b1, 0.1)
    mx.add(filt(gasp(), "bandpass", [300, 3400]), at("n36", "вдох") + 0.25, 0.3)
    # siren circling the block, louder after each beep
    s0, s1 = at("n12", "патруль"), end("n18") + 0.6
    d = s1 - s0
    g = curve(d, [(0, 0), (1.0, .018), (at("b_s1") - s0, .022), (at("b_s1") - s0 + .8, .036),
                  (at("b_s2") - s0, .036), (at("b_s2") - s0 + .8, .052), (at("b_s3") - s0, .052),
                  (at("b_s3") - s0 + .8, .07), (d - 2.2, .06), (d, 0)])
    sir = filt(siren(d), "lowpass", 1900) * g
    pan = 0.5 * np.sin(2 * np.pi * tt(d) / 9.0)
    mx.b[int(s0 * SR):int(s0 * SR) + len(sir), 0] += sir * (1 - np.maximum(pan, 0))
    mx.b[int(s0 * SR):int(s0 * SR) + len(sir), 1] += sir * (1 + np.minimum(pan, 0))
    # elevator dings and doorbells
    for w in ("пятый", "восьмой", "одиннадцатый"):
        mx.add(bell([1318.5, 1975.5], 1.0, 0.25), at("n21", w) - 0.22, 0.05)
    for w in ("первая", "вторая", "третья"):
        t = at("n22", w) - 0.3
        mx.add(bell([784, 1568], 0.5, 0.12), t, 0.04)
        mx.add(bell([622, 1244], 0.6, 0.16), t + 0.17, 0.04)
    mx.add(thud(80, 0.5, 0.6), at("n23", "дверь") + 0.15, 0.35)
    # boots passing the storage room
    t9 = at("n31", "сержант")
    for k in range(7):
        mx.add(thud(75, 0.3, 0.8), t9 + k * 0.56, 0.2 * (1 - abs(k - 3) / 5), pan=(k - 3) / 4)
    mx.add(boom(1.8), at("n31") - 0.05, 0.35)
    mx.add(boom(1.8), at("n32", "крик") - 0.02, 0.3)
    mx.add(boom(2.0), at("n34", "гаснет"), 0.45)
    # busy tone, then nothing
    t_busy = at("n36", "гудки") + 0.55
    bt = fade(np.sin(2 * np.pi * 425 * tt(0.35)).astype(np.float32), 0.005, 0.005)
    k = t_busy
    while k < end("n36") + 0.55:
        mx.add(bt, k, 0.06)
        k += 0.7
    t_dead = k
    mx.add(boom(2.5), at("endcard"), 0.5)

    # ---- bed: drone + heartbeat ----
    dr = drone(L)
    g = curve(L, [(0, 0), (0.6, .09), (at("n02", "в", 2), .07), (at("m03"), .05), (at("n09"), .06),
                  (at("n18"), .08), (at("n25"), .06), (at("m29"), .09), (at("n32"), .1),
                  (at("n34"), .12), (at("n36", "вдох"), .1), (t_dead, .0), (at("endcard"), 0),
                  (at("endcard") + 0.4, .09), (L - 0.8, .07), (L, 0)])
    dr = dr * g
    mx.b[:len(dr), 0] += dr
    mx.b[:len(dr), 1] += np.roll(dr, 480)
    for a0, a1, bpm, gn in ((at("n02", "в", 2), at("m03"), 62, .22), (at("m29"), at("n31"), 70, .22),
                            (at("n32", "вернуть"), end("n33"), 76, .2), (end("n33"), at("n36", "вдох"), 92, .26)):
        mx.add(heartbeat(a1 - a0, bpm), a0, gn)

    out = mx.b[:int(L * SR)]
    out = np.tanh(out * 1.1) / 1.1
    print(f"peak {np.abs(out).max():.2f}, len {len(out) / SR:.2f}s, dead air from {t_dead:.2f}")
    w = wave.open(os.path.join(ROOT, "build", "audio.wav"), "wb")
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()


if __name__ == "__main__":
    build()
