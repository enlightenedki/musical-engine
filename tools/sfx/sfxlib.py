"""Shared helpers: decode, analyse, process, write."""
import re, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import find_peaks

SR = 48000


def decode(path, ch=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ar", str(SR)]
    if src_channels(path) == 1:
        cmd += ["-af", "pan=stereo|c0=c0|c1=c0"]
    if ch:
        cmd += ["-ac", str(ch)]
    else:
        cmd += ["-ac", "2"]
    cmd += ["-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).reshape(-1, ch or 2)
    return a


def src_channels(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                          "stream=channels", "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return int(re.match(r"\d+", out.strip()).group())


def db(x):
    return 20 * np.log10(max(float(x), 1e-9))


def envelope(m, win=0.01):
    n = int(SR * win)
    k = len(m) // n
    return np.sqrt((m[: k * n].reshape(k, n) ** 2).mean(1))


def centroid(m):
    if len(m) < 1024:
        return 0.0
    sp = np.abs(np.fft.rfft(m * np.hanning(len(m))))
    f = np.fft.rfftfreq(len(m), 1 / SR)
    return float((sp * f).sum() / (sp.sum() + 1e-12))


def onsets(m, win=0.01):
    e = envelope(m, win)
    if len(e) < 5:
        return 0, []
    ed = np.log(e + 1e-6)
    sm = np.convolve(ed, np.ones(3) / 3, "same")
    d = np.diff(sm, prepend=sm[0])
    thr = max(0.35, d.std() * 1.5)
    pk, _ = find_peaks(d, height=thr, distance=int(0.08 / win))
    return len(pk), (pk * win).tolist()


def period(m):
    """Estimate repetition period (s) from envelope autocorrelation, 0.15..3s."""
    e = envelope(m, 0.01)
    e = e - e.mean()
    if len(e) < 100 or e.std() < 1e-9:
        return 0.0
    ac = np.correlate(e, e, "full")[len(e) - 1:]
    ac /= ac[0] + 1e-12
    lo, hi = 15, min(300, len(ac) - 1)
    if hi <= lo:
        return 0.0
    k = int(np.argmax(ac[lo:hi])) + lo
    return round(k * 0.01, 2)


def analyse(a):
    m = a.mean(1)
    n, ons = onsets(m)
    ioi = round(float(np.median(np.diff(ons))), 2) if len(ons) >= 4 else 0.0
    pk = float(np.abs(a).max())
    return {
        "duration_s": round(len(a) / SR, 2),
        "peak_dbfs": round(db(pk), 1),
        "rms_dbfs": round(db(np.sqrt((m ** 2).mean())), 1),
        "centroid_hz": round(centroid(m)),
        "onsets": n,
        "period_s": period(m),
        "median_onset_gap_s": ioi,
    }


def trim_silence(a, thr_db=-50, pad=0.005):
    m = np.abs(a).max(1)
    pkv = m.max()
    idx = np.where(m > pkv * 10 ** (thr_db / 20))[0]
    if len(idx) == 0:
        return a
    s = max(0, idx[0] - int(pad * SR))
    e = min(len(a), idx[-1] + int(pad * SR))
    return a[s:e]


def fade(a, ms=10):
    n = min(int(SR * ms / 1000), len(a) // 2)
    a = a.copy()
    r = np.linspace(0, 1, n)[:, None]
    a[:n] *= r
    a[-n:] *= r[::-1]
    return a


def normalise(a, peak_db=-3.0):
    pk = np.abs(a).max()
    return a * (10 ** (peak_db / 20) / max(pk, 1e-9))


def write_wav(path, a):
    wavfile.write(path, SR, (np.clip(a, -1, 1) * 32767).astype(np.int16))


def process(src, out, start=0.0, end=None, stereo=False, trim=True, fade_ms=10, ch_src=None):
    a = decode(src, 2)
    s = int(start * SR)
    e = int(end * SR) if end else len(a)
    a = a[s:e]
    if not stereo:
        a = a.mean(1, keepdims=True)
    if trim:
        a = trim_silence(a if a.shape[1] > 1 else np.repeat(a, 2, 1))[:, : a.shape[1]] if False else _trim(a)
    a = normalise(fade(a, fade_ms))
    write_wav(out, a)
    return a


def _trim(a):
    m = np.abs(a).max(1)
    idx = np.where(m > m.max() * 10 ** (-50 / 20))[0]
    if len(idx) == 0:
        return a
    return a[max(0, idx[0] - 240): min(len(a), idx[-1] + 240)]
