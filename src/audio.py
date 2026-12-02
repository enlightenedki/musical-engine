"""Soundtrack: the voice edit, recorded ambiences and foley (assets/sfx, CC0 / public domain), synthesized
phone tones and score. Writes build/audio.wav and build/env.npy (speech envelope for lip sync).

Every recorded sound has a synthesized stand-in, so the mix still builds if a file is missing.
Levels are in dBFS relative to the narrator at about -19 dB RMS.
"""
import glob
import json
import os
import subprocess
import wave

import numpy as np
from scipy.signal import butter, fftconvolve, resample_poly, sosfiltfilt

from timeline import TL, ROOT, BUILD, EP, ENV_FPS, BEEP_LEN

SR = 48000
SFX_DIR = os.path.join(ROOT, "assets", "sfx")
MUSIC_TENSE, MUSIC_CALM = "music_1", "music_3"  # «Trepidation» (Tsorthan Grove) and «Abandon Hope» (cinameng), both CC0
rng = np.random.default_rng(7)
at, end = TL.at, TL.end


# ------------------------------------------------------------------ basics
def db(x):
    return 10 ** (x / 20)


def tt(d):
    return np.arange(int(d * SR)) / SR


def noise(d):
    return rng.standard_normal(int(d * SR)).astype(np.float32)


def filt(x, kind, f, order=2):
    sos = butter(order, f, kind, fs=SR, output="sos")
    return sosfiltfilt(sos, x, axis=0).astype(np.float32)


def fade(x, a=0.008, r=0.008):
    x = x.copy()
    na, nr = min(int(a * SR), len(x) // 2), min(int(r * SR), len(x) // 2)
    if na:
        x[:na] = (x[:na].T * np.linspace(0, 1, na)).T
    if nr:
        x[-nr:] = (x[-nr:].T * np.linspace(1, 0, nr)).T
    return x


def mono(x):
    return x if x.ndim == 1 else x.mean(axis=1)


def stereo(x):
    return x if x.ndim == 2 else np.stack([x, x], axis=1)


def peak(x):
    return float(np.abs(x).max()) + 1e-9


def loud(x, win=0.2):
    """RMS of the loudest stretch — a level measure that works for both beds and short hits."""
    m = mono(x)
    n = max(int(win * SR), 1)
    if len(m) <= n:
        return float(np.sqrt((m ** 2).mean())) + 1e-9
    c = np.cumsum(np.concatenate([[0.0], m.astype(np.float64) ** 2]))
    return float(np.sqrt((c[n:] - c[:-n]).max() / n)) + 1e-9


def at_level(x, level, mode="rms"):
    """Scale to a target level in dBFS: 'rms' = loudest 200 ms, 'peak' = sample peak."""
    return x * (db(level) / (loud(x) if mode == "rms" else peak(x)))


def rate(x, r):
    """Play faster (r > 1) or slower, pitch following speed."""
    if abs(r - 1) < 1e-3:
        return x
    return resample_poly(x, 1000, int(round(1000 * r)), axis=0).astype(np.float32)


def loop_to(x, dur, xf=0.6):
    """Repeat a bed to the wanted length with crossfades."""
    n, nx = int(dur * SR), int(xf * SR)
    if len(x) >= n:
        return fade(x[:n], 0.3, 0.3)
    if len(x) < 2 * nx + SR // 2:
        nx = len(x) // 4
    out = np.zeros((n + len(x),) + x.shape[1:], np.float32)
    ramp = np.linspace(0, 1, nx)
    seg = x.copy()
    seg[:nx] = (seg[:nx].T * ramp).T
    seg[-nx:] = (seg[-nx:].T * ramp[::-1]).T
    i = 0
    while i < n:
        out[i:i + len(seg)] += seg
        i += len(seg) - nx
    return fade(out[:n], 0.3, 0.3)


def curve(d, pts):
    """Piecewise-linear automation, pts = [(t, value), ...]."""
    ts, vs = zip(*sorted(pts))
    return np.interp(tt(d), ts, vs).astype(np.float32)


def make_ir(decay, lp=6000, hp=200, predelay=0.012, seed=1):
    r = np.random.default_rng(seed)
    n = int(decay * 1.6 * SR)
    t = np.arange(n) / SR
    ir = np.stack([r.standard_normal(n), r.standard_normal(n)], axis=1) * np.exp(-t / (decay / 6.9))[:, None]
    ir = filt(filt(ir.astype(np.float32), "lowpass", lp), "highpass", hp)
    ir = np.concatenate([np.zeros((int(predelay * SR), 2), np.float32), ir])
    return ir / np.sqrt((ir ** 2).sum(axis=0)).mean()


IRS = {"room": make_ir(0.35, 5000, 250, 0.006, 1), "hall": make_ir(1.5, 4200, 180, 0.02, 2), "big": make_ir(3.2, 3200, 90, 0.03, 3)}


def reverb(x, kind="hall", wet=0.35, dry=1.0):
    ir = IRS[kind]
    m = mono(x)
    w = np.stack([fftconvolve(m, ir[:, 0]), fftconvolve(m, ir[:, 1])], axis=1).astype(np.float32)
    out = w * wet
    d = stereo(x) * dry
    out[:len(d)] += d
    return out


class Bus:
    def __init__(self, dur):
        self.b = np.zeros((int(dur * SR) + 6 * SR, 2), np.float32)

    def add(self, x, t, gain=1.0, pan=0.0):
        """pan: -1 left … +1 right, a number or a per-sample array."""
        if x is None or len(x) == 0:
            return
        x = stereo(x) * gain
        i = int(t * SR)
        if i < 0:
            x, i = x[-i:], 0
        x = x[:len(self.b) - i]
        if isinstance(pan, np.ndarray):
            p = pan[:len(x)]
            if len(p) < len(x):
                p = np.concatenate([p, np.full(len(x) - len(p), p[-1])])
            x = np.stack([x[:, 0] * (1 - np.maximum(p, 0)), x[:, 1] * (1 + np.minimum(p, 0))], axis=1)
        elif pan:
            x = np.stack([x[:, 0] * (1 - max(pan, 0)), x[:, 1] * (1 + min(pan, 0))], axis=1)
        self.b[i:i + len(x)] += x


# ------------------------------------------------------------------ recorded library
def _decode(path):
    ch = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels", "-of", "csv=p=0", path],
                            capture_output=True, text=True).stdout.strip() or 1)
    ch = min(ch, 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    return a.reshape(-1, 2).copy() if ch == 2 else a.copy()


class Library:
    def __init__(self):
        self.meta, self.cache, self.used, self.missing = {}, {}, set(), set()
        mf = os.path.join(SFX_DIR, "manifest.json")
        if os.path.exists(mf):
            for e in json.load(open(mf)):
                self.meta[os.path.splitext(os.path.basename(e["file"]))[0]] = e

    def names(self, role):
        out = []
        for ext in ("wav", "flac", "ogg", "mp3"):
            out += [os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(SFX_DIR, f"{role}.{ext}"))]
            out += [os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(SFX_DIR, f"{role}_[0-9]*.{ext}"))]
        out = sorted(set(out))
        return [n for n in out if self.meta.get(n, {}).get("confidence", "high") != "low"]

    def get(self, role, idx=0):
        """A recorded sound for the role, or None (the caller then synthesizes one)."""
        names = self.names(role)
        if not names:
            self.missing.add(role)
            return None
        name = names[idx % len(names)]
        if name not in self.cache:
            path = next(p for p in glob.glob(os.path.join(SFX_DIR, name + ".*")) if not p.endswith(".json"))
            self.cache[name] = _decode(path)
        self.used.add(name)
        return self.cache[name]


LIB = Library()


def hits(x, n, win=0.34, gap=0.22):
    """Cut a recording of repeated sounds (steps, ticks) into its n clearest single events."""
    m = mono(x)
    hop = 240
    env = np.sqrt((m[:len(m) // hop * hop].reshape(-1, hop) ** 2).mean(axis=1))
    order, picked = np.argsort(env)[::-1], []
    for i in order:
        if all(abs(i - j) * hop / SR >= gap for j in picked):
            picked.append(int(i))
        if len(picked) >= n:
            break
    out = []
    for i in sorted(picked):
        s = max(i * hop - int(0.03 * SR), 0)
        out.append(fade(x[s:s + int(win * SR)], 0.004, 0.08))
    return out


# ------------------------------------------------------------------ synthesized sounds
def beep():
    """DTMF '5' as a push-button phone sends it."""
    t = tt(BEEP_LEN)
    x = np.sin(2 * np.pi * 770 * t) + np.sin(2 * np.pi * 1336 * t)
    x = np.tanh(x * 1.4) + 0.03 * noise(BEEP_LEN)
    return fade(filt(x.astype(np.float32), "bandpass", [300, 3400]), 0.004, 0.02) * 0.5


def thud(f0=95, d=0.45, click=0.3):
    t = tt(d)
    f = f0 * (1 + 1.2 * np.exp(-t / 0.03))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (d / 4))
    x += 0.5 * np.sin(2 * np.pi * 2 * np.cumsum(f) / SR) * np.exp(-t / (d / 7))
    n = int(0.05 * SR)
    x[:n] += click * filt(noise(0.05), "bandpass", [800, 4000]) * np.exp(-tt(0.05) / 0.01)
    return fade(x.astype(np.float32), 0.001, 0.05)


def boom(d=2.2, f0=48):
    t = tt(d)
    f = f0 * (1 + 0.9 * np.exp(-t / 0.08))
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


def trill(d=0.45):
    t = tt(d)
    x = (np.sin(2 * np.pi * 1400 * t) + np.sin(2 * np.pi * 1880 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * t)))
    return fade(x.astype(np.float32), 0.01, 0.05) * 0.5


def syn_breaths(d, period=0.78):
    n = noise(d)
    hi, lo = filt(n, "bandpass", [900, 3200]), filt(n, "bandpass", [350, 1400])
    ph = (tt(d) / period) % 1.0
    inh = np.where(ph < 0.38, np.sin(np.pi * ph / 0.38) ** 2, 0)
    exh = np.where((ph > 0.48) & (ph < 0.95), np.sin(np.pi * (ph - 0.48) / 0.47) ** 2, 0)
    return fade((hi * inh * 0.9 + lo * exh * 0.7).astype(np.float32), 0.3, 0.3)


def syn_gasp(d=0.7):
    t = tt(d)
    x = filt(noise(d), "bandpass", [700, 3300]) * (t / d) ** 1.6 * np.exp(-np.maximum(t - d * 0.85, 0) / 0.02)
    return fade(x.astype(np.float32), 0.02, 0.04)


def syn_siren(d):
    ph = (tt(d) / 2.6) % 1.0
    f = 620 + 640 * np.where(ph < 0.5, ph * 2, 2 - ph * 2) ** 1.3
    p = 2 * np.pi * np.cumsum(f) / SR
    return (0.6 * np.sin(p) + 0.4 * np.tanh(3 * np.sin(p))).astype(np.float32)


def syn_heartbeat(d, bpm=66):
    out = np.zeros(int(d * SR), np.float32)
    lub, dub = thud(70, 0.3, 0.0), thud(62, 0.26, 0.0) * 0.7
    k = 0.0
    while k < d - 0.7:
        for x, o in ((lub, 0), (dub, 0.27)):
            i = int((k + o) * SR)
            out[i:i + len(x)] += x[:len(out) - i]
        k += 60 / bpm
    return out


def syn_whoosh(d=0.5, up=True):
    t = tt(d)
    n = noise(d)
    env = np.sin(np.pi * t / d) ** 2
    lo, hi = filt(n, "bandpass", [200, 900]), filt(n, "bandpass", [1200, 6000])
    mixr = (t / d) if up else (1 - t / d)
    return fade(((lo * (1 - mixr) + hi * mixr) * env).astype(np.float32), 0.02, 0.05)


def syn_riser(d=2.5):
    t = tt(d)
    f = 80 * 2 ** (t / d * 2.2)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + filt(noise(d), "bandpass", [400, 5000]) * 0.5 * (t / d)
    return fade((x * (t / d) ** 2).astype(np.float32), 0.05, 0.02)


def zap(d=0.28):
    """Digital tear for the glitch cuts."""
    t = tt(d)
    f = 2400 * np.exp(-t / 0.07) + 90
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + noise(d) * 0.6
    step = 18
    x = np.repeat(x[::step], step)[:len(t)]  # sample-and-hold crunch
    gate = (np.sin(2 * np.pi * 31 * t) > -0.2).astype(np.float32)
    return fade((x * gate * np.exp(-t / 0.12)).astype(np.float32), 0.002, 0.03)


def blip(f=1250, d=0.07):
    t = tt(d)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.02) + 0.3 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 0.01)
    return fade(x.astype(np.float32), 0.002, 0.01)


def brown(d, cut=400):
    x = np.cumsum(noise(d)) * 0.02
    return filt(filt(x.astype(np.float32), "highpass", 30), "lowpass", cut)


def drone(d):
    """Fallback score: a low detuned pad in A minor."""
    t = tt(d)
    x = np.zeros(len(t))
    for f, g, lf, ph in ((55, .5, .05, 0), (55.3, .35, .03, 1), (82.41, .3, .07, 2), (110, .28, .04, 3),
                         (130.81, .16, .06, 4), (164.81, .12, .045, 5), (220.4, .07, .08, 1.5), (261.6, .05, .033, 2.5)):
        x += g * np.sin(2 * np.pi * f * t + ph) * (0.6 + 0.4 * np.sin(2 * np.pi * lf * t + ph))
    air = filt(noise(d), "bandpass", [250, 900]) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.021 * t))
    return (x * 0.55 + air * 0.12).astype(np.float32)


def get(role, fallback, idx=0):
    x = LIB.get(role, idx)
    return fallback() if x is None else x


# ------------------------------------------------------------------ where each shot is
def location(name):
    if name in ("s_alert", "s_search", "s_patrol", "s_curtain", "s_tower", "s_playground"):
        return "street"
    if name.startswith("s_boy") or name in ("s_keys6", "s_scream", "s_boots", "s_lightout"):
        return "closet"
    if name in ("s_lift", "s_floors"):
        return "lift"
    if name in ("s_doors", "s_bell", "s_door_open", "s_gap_face", "s_stairs", "s_radio"):
        return "landing"
    if name in ("s_man_door", "s_man_talk", "s_man_six", "s_man_hall", "s_thinks", "s_report", "s_serg_spit", "s_serg_ask",
                "s_nursery", "s_son", "s_nightstand"):
        return "flat"
    if name in ("s_split1", "s_split2"):
        return "split"
    if name == "s_pocket":
        return "pocket"
    if name == "s_endcard":
        return "none"
    return "ops"


def save(path, x):
    w = wave.open(path, "wb")
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()


# ------------------------------------------------------------------ steps every episode's mix goes through
def voice_edit(N, treat=None):
    """Lay the voice segments of the edit list on one mono track. treat(item, segment) may colour a segment (same length)."""
    clips, gains = {}, {}
    vo = np.zeros(N + SR, np.float32)
    for id in TL.order:
        it = TL.items[id]
        cn = it["clip"]
        if cn not in clips:
            w = wave.open(os.path.join(BUILD, f"{cn}.wav"))
            a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
            fr = a[:len(a) // 480 * 480].reshape(-1, 480)
            rms = np.sqrt((fr ** 2).mean(1))
            gains[cn] = 0.11 / np.sqrt((rms[rms > rms.max() * 0.1] ** 2).mean())
            clips[cn] = filt(a, "highpass", 70)
        a = clips[cn]
        seg = a[int(it["s"] * SR):min(int(it["e"] * SR), len(a))]
        edge = [20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-7) for s in (seg[:960], seg[-960:])]
        if max(edge[0] if it["s"] > 0 else -99, edge[1]) > -32:
            print(f"LOUD EDGE {id} {cn} {it['s']:.2f}-{it['e']:.2f} {edge[0]:.0f}/{edge[1]:.0f} dB")
        seg = fade(seg, 0.012, 0.02) * gains[cn]
        if treat is not None:
            seg = treat(it, seg)
        j = int(it["t0"] * SR)
        vo[j:j + len(seg)] += seg
    return vo


def save_env(vo, L):
    """Speech envelope for lip sync -> env.npy."""
    nfr = int(L * ENV_FPS) + 1
    hop = SR // ENV_FPS
    env = np.zeros(nfr, np.float32)
    for id in TL.order:
        it = TL.items[id]
        for f in range(int(it["t0"] * ENV_FPS), min(int(it["t1"] * ENV_FPS) + 1, nfr)):
            env[f] = np.sqrt((vo[f * hop:(f + 1) * hop] ** 2).mean())
    np.save(os.path.join(BUILD, "env.npy"), np.clip(env / 0.16, 0, 1))


def envelope(x, att=0.02, rel=0.3):
    e = np.sqrt(np.convolve(mono(x) ** 2, np.ones(480) / 480, mode="same"))
    hop_ = 480
    f = e[::hop_]
    out = np.zeros_like(f)
    a, r = np.exp(-hop_ / SR / att), np.exp(-hop_ / SR / rel)
    v = 0.0
    for i, s in enumerate(f):
        v = a * v + (1 - a) * s if s > v else r * v + (1 - r) * s
        out[i] = v
    return np.interp(np.arange(len(e)), np.arange(len(f)) * hop_, out)


def mix(voice, amb, fx, mus, N):
    """Sum the buses; everything ducks a little under speech. -> (mix before the limiter, speech envelope 0..1)."""
    ve = np.clip(envelope(voice.b[:N]) / 0.08, 0, 1)
    duck = lambda depth: (1 - (1 - db(-depth)) * ve)[:, None].astype(np.float32)
    out = voice.b[:N] + amb.b[:N] * duck(3) + fx.b[:N] * duck(5) + mus.b[:N] * duck(6)
    return out, ve


def finish(out, vo, ve, buses, N, src):
    """Limiter, level report, the ad break spliced in, files written."""
    import adbreak
    voice, amb, fx, mus = buses
    out = np.tanh(out * 1.05) / 1.05
    out[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))[:, None]

    def lv(x, sel=None):
        m = mono(x[:N])
        if sel is not None:
            m = m[sel]
        return 20 * np.log10(np.sqrt((m ** 2).mean()) + 1e-9)

    talking = ve > 0.5
    print(f"score: {src}")
    print(f"levels while speaking (dB RMS): voice {lv(voice.b, talking):.1f}  ambience {lv(amb.b, talking):.1f}  "
          f"effects {lv(fx.b, talking):.1f}  score {lv(mus.b, talking) - 6:.1f} (ducked)")
    print(f"levels in the pauses  (dB RMS): ambience {lv(amb.b, ~talking):.1f}  effects {lv(fx.b, ~talking):.1f}  score {lv(mus.b, ~talking):.1f}")
    print(f"peak {np.abs(out).max():.2f}, length {len(out) / SR:.2f}s")
    if os.environ.get("STEMS"):  # per-bus files for checking the balance
        for name, b in (("voice", voice), ("amb", amb), ("fx", fx), ("music", mus)):
            w = wave.open(os.path.join(BUILD, f"stem_{name}.wav"), "wb")
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((np.clip(b.b[:N], -1, 1) * 32767).astype(np.int16).tobytes())
            w.close()
    open(os.path.join(BUILD, "sfx_used.txt"), "w").write("\n".join(sorted(LIB.used)))
    print("recorded sounds used:", ", ".join(sorted(LIB.used)) or "none")
    print("synthesized instead:", ", ".join(sorted(LIB.missing)) or "none")
    save(os.path.join(BUILD, "audio_main.wav"), out)  # the film alone: loudness is measured on this
    if adbreak.ENABLED:
        ip = int(round(adbreak.T_PAUSE * SR))
        head, tail = out[:ip].copy(), out[ip:].copy()
        nf = int(0.05 * SR)
        head[-nf:] *= np.linspace(1, 0, nf)[:, None]  # the film's sound stops with the picture
        tail[:nf] *= np.linspace(0, 1, nf)[:, None]
        gap = Bus(adbreak.D)
        ad = adbreak.audio(SR)
        ad = fade(ad * (loud(vo) * db(-3) / loud(ad)), 0.01, 0.03)  # a little under the narrator
        gap.add(ad, adbreak.PRE)
        tk_ = LIB.get("mouse_click")
        if tk_ is not None:  # pause / play, as a player sounds
            ck = fade(mono(tk_)[:int(0.1 * SR)], 0.001, 0.03)
            gap.add(at_level(ck, -22, "peak"), 0.0)
            gap.add(at_level(ck, -22, "peak"), adbreak.D - 0.3)
        out = np.concatenate([head, gap.b[:int(round(adbreak.D * SR))], tail])
        print(f"ad break at {adbreak.T_PAUSE:.2f}s, {adbreak.D:.2f}s long (banner {adbreak.AD_LEN:.2f}s, "
              f"its sound at {20 * np.log10(loud(ad)):.1f} dB vs narrator {20 * np.log10(loud(vo)):.1f} dB)")
    save(os.path.join(BUILD, "audio.wav"), out)
    print(f"final length {len(out) / SR:.2f}s")


def build():
    import adbreak
    import scenes_a  # noqa: F401  (registers the shots)
    import scenes_b  # noqa: F401  (… and sorts them)
    from stage import SHOTS, T_CONSOLE, T_LABEL, T_CALL, T_ENDED, T_BR0, T_BR0E, T_BR1, T_BR1E, T_GASP, T_BUSY, T_DEAD, T28, T29

    L = TL.total
    N = int(L * SR)
    voice, amb, fx, mus = Bus(L), Bus(L), Bus(L), Bus(L)
    shot = {s["name"]: s for s in SHOTS}

    def where(*locs, ramp=0.12):
        """0/1 envelope of the time spent in the given locations, with short ramps at the cuts."""
        g = np.zeros(N + 6 * SR, np.float32)
        for s in SHOTS:
            if location(s["name"]) in locs:
                g[int(s["t0"] * SR):int(s["t1"] * SR)] = 1
        k = int(ramp * SR)
        return np.convolve(g, np.ones(k) / k, mode="same").astype(np.float32)

    # ---------------- voice edit
    vo = voice_edit(N)
    voice.add(vo, 0)
    shout = TL.items["m35"]  # Marina's «Кричи!» rings in the room
    j0, j1 = int(shout["t0"] * SR), int(shout["t1"] * SR)
    fx.add(reverb(vo[j0:j1], "hall", wet=0.5, dry=0.0), shout["t0"], db(-3))
    save_env(vo, L)

    def bed(role, fallback, level, g, lp=None, hp=None, idx=0):
        x = get(role, fallback, idx)
        x = loop_to(x, L)
        if lp:
            x = filt(x, "lowpass", lp)
        if hp:
            x = filt(x, "highpass", hp)
        x = stereo(at_level(x, level))
        x[:N] = (x[:N].T * g[:N]).T
        amb.add(x[:N], 0)

    # ---------------- ambience per location
    g_ops, g_closet, g_street = where("ops"), where("closet"), where("street")
    g_lift, g_landing, g_flat, g_split, g_pocket = where("lift"), where("landing"), where("flat"), where("split"), where("pocket")
    bed("amb_office", lambda: brown(30, 500) + 0.02 * np.sin(2 * np.pi * 100 * tt(30)), -39, g_ops + 0.25 * g_pocket)
    bed("amb_office", lambda: brown(30, 500), -42, g_pocket, lp=500)
    bed("amb_room_quiet", lambda: brown(30, 250), -44, g_closet + g_flat + 0.7 * g_split, lp=1800)
    bed("amb_night_city", lambda: brown(30, 700), -36, g_street + 0.5 * g_split, lp=1500)  # busy traffic, pushed into the distance
    if LIB.names("amb_wind_night") or os.path.exists(os.path.join(SFX_DIR, "amb_wind_night.wav")):
        w = _decode(os.path.join(SFX_DIR, "amb_wind_night.wav"))
        LIB.used.add("amb_wind_night")
        w = stereo(at_level(loop_to(w, L), -40))
        w[:N] = (w[:N].T * g_street[:N]).T
        amb.add(w[:N], 0)
    bed("amb_stairwell" if LIB.names("amb_stairwell") else "amb_room_quiet", lambda: brown(30, 300), -40, g_landing + 0.5 * g_split, lp=2500)
    hum = lambda: (0.6 * np.sin(2 * np.pi * 98 * tt(12)) + 0.3 * np.sin(2 * np.pi * 196 * tt(12)) + brown(12, 900) * 2).astype(np.float32)
    bed("elevator_hum", hum, -30, g_lift)
    # typing here and there in the control room
    kb = LIB.get("keyboard_typing")
    if kb is not None:
        kb = at_level(mono(kb), -34)
        for (t0, d) in ((at("m04") + 1.2, 2.0), (at("n06") - 0.03, 1.6), (at("n26", "шесть"), 1.8), (at("n12") + 0.4, 1.8), (T_CONSOLE + 2.6, 1.5)):
            o = int(rng.uniform(0, max(len(kb) / SR - d, 0.01)) * SR)
            amb.add(fade(kb[o:o + int(d * SR)], 0.05, 0.25), t0, 1.0, pan=-0.3)
    # the wall clock in the flat
    ct = LIB.get("clock_tick")
    if ct is not None:
        x = stereo(at_level(reverb(filt(loop_to(mono(ct), L), "lowpass", 4000), "room", wet=0.25), -33))
    else:
        x = np.zeros(N, np.float32)
        tk = tick()
        for k in range(int(L)):
            x[k * SR:k * SR + len(tk)] += tk * (1.0 if k % 2 == 0 else 0.7)
        x = stereo(at_level(reverb(x, "room", wet=0.25), -33))
    gf = g_flat + 0.6 * g_split
    x[:N] = (x[:N].T * gf[:N]).T
    amb.add(x[:N], 0)

    # ---------------- cuts
    swooshes = [n for n in LIB.names("whoosh") if n != "whoosh_3"]
    k = 0
    for s in SHOTS:
        tr, tc = s["tr"], s["t0"]
        if tr.startswith("whip"):
            w = LIB.get(swooshes[k % len(swooshes)]) if swooshes else syn_whoosh(0.45, k % 2 == 0)
            w = fade(w[:int(0.9 * SR)], 0.01, 0.2)
            fx.add(at_level(w, -27), tc - 0.14, pan={"L": -0.4, "R": 0.4}.get(tr[4], 0.0))
            k += 1
        elif tr == "flash":
            fx.add(at_level(reverb(get("impact_low", boom, 0), "big", wet=0.3), -23), tc - 0.02)
        elif tr == "glitch":
            fx.add(at_level(zap(), -25), tc - 0.07)
            fx.add(at_level(boom(1.6), -24), tc)

    # ---------------- phone beeps (and the key under Misha's thumb when we are with him)
    bp = beep()
    click = LIB.get("mouse_click")
    for id, ts in TL.beeps.items():
        for tb in ts:
            fx.add(bp, tb, 0.62)
            if click is not None:
                fx.add(at_level(fade(mono(click)[:int(0.12 * SR)], 0.001, 0.03), -30, "peak"), tb - 0.035, float(g_closet[int(tb * SR)]))
    st = lambda: get("stamp_thud", lambda: thud(110, 0.35, 0.5))
    stamps = [at(b, n=len(TL.beeps[b])) + BEEP_LEN + 0.12 for b in ("b_help", "b_home", "b_name", "b_lock", "b_where", "b_misha")]
    stamps += [TL.beeps["b_age"][-1] + BEEP_LEN + 0.2, at("b_floor") + BEEP_LEN + 0.1, at("b_door") + BEEP_LEN + 0.1, at("n26", "всё") + 0.25]
    for tb in stamps:
        fx.add(at_level(st(), -22), tb)
        fx.add(at_level(syn_whoosh(0.16, False), -34), tb - 0.14)
    for b in ("b_s1", "b_s2", "b_s3"):
        fx.add(at_level(blip(880, 0.12), -30), at(b) + BEEP_LEN + 0.06)
        fx.add(at_level(thud(140, 0.25, 0.3), -27), at(b) + BEEP_LEN + 0.06)

    # ---------------- interface sounds on Marina's screen
    ui_n = max(len(LIB.names("ui_blip")), 1)
    def ui(t0, i=0, level=-31):
        fx.add(at_level(get("ui_blip", lambda: blip(1250 + 180 * (i % 3)), i % ui_n), level, "peak"), t0, 1.0, pan=0.15)
    for i, w in enumerate(("номера", "имени", "в")):
        ui(at("n02", w) - 0.1, i)
    fx.add(at_level(np.concatenate([blip(330, 0.09), blip(262, 0.14)]), -28, "peak"), at("n02", "не"))  # «callback impossible»
    ui(at("n06") - 0.03, 1)
    ui(at("n06", "не"), 2)
    ui(at("n07", "ориентировка") + 0.1, 3, -29)
    for i in range(3):
        ui(at("n26", "шесть") + i * 0.35, i)
    for i, w in enumerate(("полиция", "его", "значит")):
        ui(at("n32", w), i + 2, -32)
    ui(at("n12", "40") - 0.05, 4, -29)

    # ---------------- 1. hook
    fx.add(at_level(reverb(get("impact_low", boom, 1), "big", wet=0.35), -25), 0.05)
    fx.add(at_level(get("riser", syn_riser)[-int(1.6 * SR):], -30), max(T_CONSOLE - 1.6, 0))
    ring = np.concatenate([trill(), np.zeros(int(0.3 * SR), np.float32)] * 3)
    fx.add(at_level(reverb(ring, "room", wet=0.2), -30), T_CONSOLE + 0.1)

    # ---------------- 2. the countdown: a real clock, a heartbeat, breath on the line
    tk = hits(ct, 2, 0.12, 0.3) if ct is not None else [tick(), tick() * 0.8]
    step = T29 - T28
    k, i = T29, 0
    while k > at("n02") - 0.2:
        fx.add(at_level(tk[i % len(tk)], -19 if i < 2 else -24, "peak"), k)
        k -= step
        i += 1
    hb = LIB.get("heartbeat")

    def heart(t0, t1, level, bpm=66):
        d = t1 - t0
        if hb is not None:  # the recording beats at about 61 bpm; play it faster for a racing pulse
            x = filt(loop_to(rate(mono(hb), bpm / 61), d + 1.0), "lowpass", 220)[:int(d * SR)]
        else:
            x = syn_heartbeat(d, bpm)
        amb.add(fade(at_level(x, level), 0.6, 0.6), t0)

    heart(at("n02", "в", 2), T_CALL, -26, 64)
    br = LIB.get("breath_fast")
    line_breath = lambda d: filt(loop_to(mono(br), d + 0.5)[:int(d * SR)] if br is not None else syn_breaths(d), "bandpass", [300, 3400])
    for (t0, t1, lev) in ((T_BR0, T_BR0E, -31), (T_BR1, T_BR1E, -29)):
        x = fade(at_level(line_breath(t1 - t0), lev), 0.4, 0.4)
        g = (1 - 0.6 * g_closet)[int(t0 * SR):int(t0 * SR) + len(x)]
        fx.add(x * g[:len(x)], t0)
    # with Misha in the dark: his own breathing, close and unfiltered
    x = filt(loop_to(mono(br), L), "highpass", 150) if br is not None else syn_breaths(L, 0.74)
    x = stereo(at_level(x, -31))
    gc = g_closet.copy()
    for (t0, t1) in ((at("n31", "миша") - 0.05, at("n32") - 0.03), (at("n34") - 0.05, at("n34", "марина"))):  # he holds his breath
        gc[int(t0 * SR):int(t1 * SR)] *= 0.15
    x[:N] = (x[:N].T * gc[:N]).T
    amb.add(x[:N], 0)
    cl = LIB.get("cloth_rustle")
    if cl is not None:
        fx.add(at_level(filt(mono(cl)[:int(1.4 * SR)], "lowpass", 1500), -32), at("n02", "так"))
        fx.add(at_level(mono(cl)[:int(1.2 * SR)], -30), at("n18", "отодвигает") - 0.1, pan=0.2)

    # ---------------- 4. playground, search
    sc = LIB.get("swing_creak")
    if sc is None and os.path.exists(os.path.join(SFX_DIR, "door_creak.wav")):
        sc = rate(_decode(os.path.join(SFX_DIR, "door_creak.wav")), 1.25)
        LIB.used.add("door_creak")
    if sc is not None:
        c1 = fade(mono(sc)[:int(1.2 * SR)], 0.01, 0.3)
        s0 = shot["s_playground"]
        k = s0["t0"] + 0.2
        while k < s0["t1"] - 0.5:
            fx.add(at_level(c1, -31), k, pan=0.2)
            k += 1.31
    fx.add(at_level(boom(2.0), -24), at("n09") + 0.9)

    # ---------------- 5. the siren circling the block
    s0, s1 = at("n12", "патруль"), end("n18") + 0.6
    d = s1 - s0
    sir = LIB.get("siren_police")
    sir = loop_to(mono(sir), d) if sir is not None else syn_siren(d)
    sir = at_level(sir[:int(d * SR)], -20)
    g = curve(d, [(0, 0), (1.0, .10), (at("b_s1") - s0, .12), (at("b_s1") - s0 + .8, .2),
                  (at("b_s2") - s0, .2), (at("b_s2") - s0 + .8, .3), (at("b_s3") - s0, .3),
                  (at("b_s3") - s0 + .8, .42), (d - 2.2, .34), (d, 0)])
    i0 = int(s0 * SR)
    near = (g_street[i0:i0 + len(sir)] * 1.0)[:len(sir)]  # on the street we hear it full range and louder
    far = filt(sir, "lowpass", 1700)
    x = far * g[:len(sir)] * (1 - near) + reverb(sir, "hall", wet=0.25)[:len(sir), 0] * np.maximum(g[:len(sir)], 0.22) * near * 1.6
    fx.add(x, s0, 1.0, pan=0.5 * np.sin(2 * np.pi * tt(d) / 9.0).astype(np.float32))
    cp = LIB.get("car_pass")
    if cp is not None:
        m_ = mono(cp)
        cs = np.cumsum(np.concatenate([[0.0], m_.astype(np.float64) ** 2]))
        pk = int(np.argmax(cs[SR // 2:] - cs[:-SR // 2])) + SR // 4  # where the car is closest
        a = m_[max(pk - int(2.5 * SR), 0):pk + int(2.5 * SR)]  # approach and pass
        b = m_[pk:pk + int(4 * SR)]  # driving away
        fx.add(at_level(fade(a, 0.3, 1.0), -29), shot["s_patrol"]["t0"] - 0.2, pan=np.linspace(-0.6, 0.5, len(a)).astype(np.float32))
        fx.add(at_level(fade(b, 0.2, 1.5), -31), at("n33", "наряд"), pan=np.linspace(-0.2, -0.8, len(b)).astype(np.float32))
    fx.add(at_level(reverb(boom(2.2, 42), "big", wet=0.3), -22), at("n18", "в", 1) - 0.1)
    if os.path.exists(os.path.join(SFX_DIR, "car_idle.wav")):
        ci = _decode(os.path.join(SFX_DIR, "car_idle.wav"))
        LIB.used.add("car_idle")
        d = shot["s_lift"]["t0"] - shot["s_tower"]["t0"]
        fx.add(fade(at_level(loop_to(mono(ci), d + 0.3)[:int(d * SR)], -34), 0.2, 0.3), shot["s_tower"]["t0"])

    # ---------------- 6. lift, doorbells, the door
    ding = lambda: get("elevator_ding", lambda: bell([1318.5, 1975.5], 1.0, 0.25))
    for w in ("пятый", "восьмой", "одиннадцатый"):
        fx.add(at_level(reverb(mono(ding())[:int(1.5 * SR)], "room", wet=0.3), -27), at("n21", w) - 0.25)
    ed = LIB.get("elevator_door")
    if ed is not None:
        fx.add(at_level(fade(mono(ed)[:int(2.2 * SR)], 0.02, 0.4), -31), shot["s_doors"]["t0"] - 0.5)
    steps = LIB.get("footsteps_hard")
    step_hits = hits(steps, 8) if steps is not None else [thud(75, 0.3, 0.8)] * 8
    db_n = max(len(LIB.names("doorbell")), 1)
    for i, w in enumerate(("первая", "вторая", "третья")):
        tb = at("n22", w) - 0.3
        syn_bell = lambda: np.concatenate([bell([784, 1568], 0.5, 0.12)[:int(0.17 * SR)], bell([622, 1244], 0.6, 0.16)])
        b = get("doorbell", syn_bell, 0)
        fx.add(at_level(reverb(fade(mono(b)[:int(1.6 * SR)], 0.002, 0.3), "hall", wet=0.3), -25), tb, pan=0.25)
        for j in range(2):  # the sergeant moving on to the next door
            fx.add(at_level(reverb(step_hits[(i * 2 + j) % len(step_hits)], "hall", wet=0.4), -17, "peak"), tb - 0.75 + j * 0.34, pan=-0.2)
    td = at("n23", "дверь") + 0.05
    lk = LIB.get("lock_turn")
    if lk is not None:
        fx.add(at_level(fade(mono(lk)[:int(0.7 * SR)], 0.002, 0.1), -26, "peak"), td - 0.25)
    do = get("door_open", lambda: thud(80, 0.5, 0.6))
    fx.add(at_level(reverb(fade(mono(do)[:int(2.0 * SR)], 0.002, 0.4), "hall", wet=0.25), -23), td + 0.1)
    fx.add(at_level(boom(2.0, 44), -24), at("n24") + 0.05)

    # ---------------- 7–8. the flat, the report
    rs = lambda: get("radio_static", lambda: filt(noise(0.35), "bandpass", [900, 3600]) * np.exp(-tt(0.35) / 0.2))
    for t0 in (at("n26") - 0.18, at("n26", "баловался") - 0.3, at("n28") - 0.2, end("n28") + 0.05, shot["s_radio"]["t0"] + 0.05):
        fx.add(at_level(fade(mono(rs())[:int(0.4 * SR)], 0.005, 0.08), -30), t0, pan=0.2)
    sting = bell([220, 329.6, 440, 554.4], 3.0, 0.9)  # a quiet question mark over the empty charger
    fx.add(at_level(reverb(sting, "big", wet=0.5), -31), shot["s_nightstand"]["t0"] + 0.5)
    heart(T_BR1, at("n31"), -25, 70)
    for k in range(int(at("n31") - at("m29"))):  # the call timer still counting
        fx.add(at_level(tk[k % len(tk)], -27, "peak"), at("m29") + k + 0.3, float(g_ops[int((at("m29") + k + 0.3) * SR)]))
    fx.add(at_level(reverb(get("impact_low", boom, 0), "big", wet=0.35), -21), at("b_misha") + BEEP_LEN + 0.12)

    # ---------------- 9. a minute ago: boots past the door
    t9 = at("n31", "сержант")
    for k in range(7):
        h = filt(mono(step_hits[k % len(step_hits)]), "lowpass", 1400)  # heard through the door
        fx.add(at_level(reverb(h, "hall", wet=0.35), -9 - 1.5 * abs(k - 3), "peak"), t9 - 0.3 + k * 0.56, pan=(k - 3) / 4)
    heart(at("n31", "миша"), at("n32") - 0.03, -24, 84)

    # ---------------- 10. the choice
    fs = LIB.get("footsteps_stairs")
    for (t0, t1, lev) in ((shot["s_stairs"]["t0"], shot["s_radio"]["t0"], -13), (shot["s_split1"]["t0"], shot["s_split2"]["t0"], -18)):
        d = t1 - t0
        if fs is not None:
            x = loop_to(mono(fs), d + 0.5)[:int(d * SR)]
        else:
            x = np.zeros(int(d * SR), np.float32)
            for k in range(int(d / 0.667)):
                h = mono(step_hits[(k * 3) % len(step_hits)]) * (1.0 if k % 2 else 0.8)
                i = int((k * 0.667 + 0.1) * SR)
                h = h[:len(x) - i]
                x[i:i + len(h)] += h
        fx.add(fade(at_level(reverb(x, "hall", wet=0.4), lev, "peak"), 0.1, 0.4), t0, pan=-0.35)
    fx.add(at_level(reverb(get("impact_low", boom, 0), "big", wet=0.4), -20), at("n32", "крик") + 0.3)  # after the word, not on it
    mh = LIB.get("impact_metal")
    fx.add(at_level(reverb(mono(mh)[:int(1.2 * SR)] if mh is not None else bell([310, 517, 830, 1210], 1.2, 0.3), "hall", wet=0.4), -25), at("n33", "стальная"))
    for k in range(2):
        fx.add(at_level(thud(70, 0.3, 0.5), -24), at("n33", "два") - 0.3 + k * 0.25, pan=0.4)
    heart(at("n32", "вернуть"), end("n33"), -25, 76)
    heart(end("n33"), at("n34", "гаснет"), -24, 96)
    fx.add(at_level(get("riser", syn_riser, 1)[-int(2.4 * SR):], -27), at("n34", "гаснет") - 2.4)

    # ---------------- 11. the cut
    tg = at("n34", "гаснет")
    sw = LIB.get("light_switch")
    fx.add(at_level(fade(mono(sw)[:int(0.3 * SR)], 0.001, 0.05) if sw is not None else tick(), -20, "peak"), tg - 0.02)
    fx.add(at_level(boom(2.6, 38), -19), tg)
    gs = LIB.get("breath_gasp")
    if gs is None and br is not None:
        one = rate(hits(br, 1, 0.5, 0.3)[0], 0.8)
        gs = one * np.linspace(0.25, 1.0, len(one)) ** 1.5
    gasp = filt(mono(gs)[:int(1.0 * SR)] if gs is not None else syn_gasp(), "bandpass", [300, 3400])
    fx.add(at_level(fade(gasp, 0.01, 0.05), -24), T_GASP)
    bt = fade(np.sin(2 * np.pi * 425 * tt(0.35)).astype(np.float32), 0.005, 0.005)
    k = T_BUSY
    while k < T_DEAD - 0.01:
        fx.add(bt, k, db(-25))
        k += 0.7
    fx.add(at_level(reverb(get("impact_low", boom, 1), "big", wet=0.5), -18), at("endcard") + 0.1)

    # ---------------- score
    def track(name, level, cut_lows):
        x = LIB.get(name)
        if x is None:
            return None
        x = filt(loop_to(stereo(x), L, xf=4.0), "highpass", 35)
        if cut_lows:  # bass-heavy: -6 dB below 150 Hz so its mids carry on small speakers
            x = x - 0.5 * filt(x, "lowpass", 150)
        return x[:N] * (db(level) / (np.sqrt((mono(x) ** 2).mean()) + 1e-9))

    tense, calm = track(MUSIC_TENSE, -29.5, True), track(MUSIC_CALM, -33.5, False)
    if tense is not None and calm is not None:
        # the pulsing track carries the hook, the countdown and the last act; the flat pad sits under the search in between
        w = curve(L, [(0, 1), (T_CALL - 2.5, 1), (T_CALL + 2.5, 0), (at("m29") - 5, 0), (at("m29") - 0.5, 1), (T_DEAD, 1), (at("endcard"), 0), (L, 0)])
        m = (tense.T * np.sqrt(w[:N])).T + (calm.T * np.sqrt(1 - w[:N])).T
        src = f"{MUSIC_TENSE} + {MUSIC_CALM}"
    elif tense is not None or calm is not None:
        m = tense if tense is not None else calm
        src = MUSIC_TENSE if tense is not None else MUSIC_CALM
    else:
        dr = drone(L)
        m = np.stack([dr, np.roll(dr, 480)], axis=1)
        m = at_level(reverb(m, "big", wet=0.25)[:len(dr)], -27)
        src = "synthesized drone"
    g = curve(L, [(0, 0), (0.6, 1.0), (at("n02", "в", 2), .8), (at("m03"), .55), (at("n09"), .65),
                  (at("n18"), .85), (at("n19"), .7), (at("n25"), .6), (at("m29"), .9), (at("n32"), 1.0),
                  (end("n33"), 1.25), (tg - 0.05, 1.3), (tg + 0.02, 0.0), (at("m35"), 0.0), (at("n36"), .5), (at("n36", "вдох"), .55),
                  (T_DEAD - 0.3, .5), (T_DEAD, .0), (at("endcard"), 0), (at("endcard") + 0.5, 1.0), (L - 1.0, .8), (L, 0)])
    m = m[:N]
    m = (m.T * g[:len(m)]).T
    mus.add(m, 0)

    # ---------------- mix
    out, ve = mix(voice, amb, fx, mus, N)
    out[int(T_DEAD * SR):int(at("endcard") * SR)] *= np.linspace(1, 0.15, int(at("endcard") * SR) - int(T_DEAD * SR))[:, None]  # dead air
    finish(out, vo, ve, (voice, amb, fx, mus), N, src)


if __name__ == "__main__":
    if EP == "1":
        build()
    else:
        import importlib
        importlib.import_module("audio" + EP).build()
