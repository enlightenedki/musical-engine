"""The ad break: the film freezes on a cliffhanger, the banner plays with its own picture and sound, the film resumes.

Film time t and output time T differ by the length of the break after the pause point; `to_film` maps one to the other.
Without assets/ad/banner.mp4 there is no break and the film plays straight through.
"""
import math
import os
import subprocess

import numpy as np
import skia

from gfx import *
from timeline import TL, FPS, AD_PAUSE, BUILD

AD_FILE = os.path.join(ROOT, "assets", "ad", "banner.mp4")
ENABLED = os.path.exists(AD_FILE) and AD_PAUSE is not None
PRE, POST = 0.45, 0.40  # freeze → banner starts, banner ends → film resumes
CARD_W, CARD_Y = 1010, 960
GOLD = "#ffc93c"

if ENABLED:
    _p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,nb_frames,r_frame_rate",
                         "-of", "csv=p=0", AD_FILE], capture_output=True, text=True).stdout.strip().split(",")
    AD_W, AD_H = int(_p[0]), int(_p[1])
    _num, _den = _p[2].split("/")
    AD_FPS = int(_num) / int(_den)
    AD_FRAMES = int(_p[3])
    AD_LEN = AD_FRAMES / AD_FPS
    CARD_H = int(round(CARD_W * AD_H / AD_W / 2)) * 2
    D = round((PRE + AD_LEN + POST) * FPS) / FPS
    # the edit list names the cliffhanger: the first moment the viewer must know the answer
    T_PAUSE = round((TL.at(AD_PAUSE[0]) + AD_PAUSE[1]) * FPS) / FPS
else:
    D, T_PAUSE, AD_LEN = 0.0, 1e9, 0.0


def total():
    return TL.total + D


def to_film(T):
    """Output time → (film time, seconds into the break or None)."""
    if T < T_PAUSE:
        return T, None
    if T < T_PAUSE + D:
        return T_PAUSE, T - T_PAUSE
    return T - D, None


def _raw_path():
    return os.path.join(BUILD, f"ad_{CARD_W}x{CARD_H}.rgba")


def prepare():
    """Decode the banner once, scaled to the card (call before starting render workers)."""
    if not ENABLED:
        return
    path, size = _raw_path(), AD_FRAMES * CARD_W * CARD_H * 4
    if not os.path.exists(path) or os.path.getsize(path) != size:
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", AD_FILE, "-vf", f"scale={CARD_W}:{CARD_H}:flags=lanczos",
                               "-frames:v", str(AD_FRAMES), "-f", "rawvideo", "-pix_fmt", "rgba", path])


_frames = None


def frame(i):
    global _frames
    if _frames is None:
        prepare()
        _frames = np.memmap(_raw_path(), dtype=np.uint8, mode="r", shape=(AD_FRAMES, CARD_H, CARD_W, 4))
    arr = np.ascontiguousarray(_frames[int(clamp(i, 0, AD_FRAMES - 1))])
    return skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kOpaque_AlphaType)


def audio(sr):
    """The banner's own soundtrack, stereo float32, exactly AD_LEN long."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", AD_FILE, "-vn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
    n = int(round(AD_LEN * sr))
    out = np.zeros((n, 2), np.float32)
    out[:min(n, len(a))] = a[:n]
    return out


def _glyph(c, kind, scale, alpha):
    """Player-style pause / play badge in the middle of the frame."""
    if alpha <= 0.01:
        return
    a = 255 * alpha
    with xf(c, W / 2, CARD_Y, scale):
        circ(c, 0, 0, 104, "#0b0e17", a=a * 0.78, outline="#ffffff", ow=5, oa=a * 0.9)
        if kind == "pause":
            for sgn in (-1, 1):
                rr(c, sgn * 26 - 15, -44, 30, 88, 9, "#ffffff", a=a)
        else:
            shape(c, "M -26 -48 L 50 0 L -26 48 Z", "#ffffff", a=a)


def draw(c, b, frozen, dimmed):
    """One frame of the break, b seconds after the freeze. frozen / dimmed = the paused film frame, sharp and blurred-dark."""
    t_out = PRE + AD_LEN  # the banner starts leaving
    k_dim = ss(b, 0.0, 0.32) * (1 - ss(b, t_out + 0.08, D - 0.03))
    c.drawImage(frozen, 0, 0)
    if k_dim > 0.003:
        c.drawImage(dimmed, 0, 0, NEAREST, skia.Paint(Alphaf=clamp(k_dim)))
    _glyph(c, "pause", 0.7 + 0.3 * pop(b, 0.16), ss(b, 0.0, 0.06) * (1 - ss(b, 0.3, 0.44)))
    # --- the banner card
    k_in, k_out = ss(b, 0.26, 0.5), ss(b, t_out, t_out + 0.24)
    alpha = k_in * (1 - k_out)
    if alpha > 0.003:
        scale = (0.86 + 0.14 * pop(b - 0.26, 0.3)) * (1 - 0.07 * k_out) if b > 0.26 else 0.86
        a_t = clamp(b - PRE, 0.0, AD_LEN - 1e-3)  # banner time
        hw, hh = CARD_W / 2, CARD_H / 2
        with layer(c, alpha, bounds=skia.Rect.MakeLTRB(0, CARD_Y - hh - 220, W, CARD_Y + hh + 220)):
            with xf(c, W / 2, CARD_Y, scale):
                shadow(c, 0, 34, hw * 1.12, hh * 1.5, 215)
                glow(c, 0, 0, hw * 1.25, "#ffb21e", 34, ry=hh * 1.7)
                with clip(c, -hw, -hh, CARD_W, CARD_H, 30):
                    c.drawImageRect(frame(int(a_t * AD_FPS)), skia.Rect.MakeXYWH(-hw, -hh, CARD_W, CARD_H), LIN)
                rr(c, -hw, -hh, CARD_W, CARD_H, 30, outline=GOLD, ow=4, oa=230)
                # label and time left, like a player's own ad chrome
                tag = "РЕКЛАМА"
                tw_ = tw(tag, 24, "mono", 3) + 28
                rr(c, -hw + 6, -hh - 54, tw_, 40, 10, GOLD)
                text(c, tag, -hw + 20, -hh - 25, 24, "#14110a", "mono", "l", ls=3)
                left = max(int(math.ceil(AD_LEN - a_t - 1e-6)), 0)
                text(c, f"0:{left:02d}", hw - 8, -hh - 24, 28, "#e9e2cf", "mono", "r", ls=1)
                rr(c, -hw + 6, hh + 20, CARD_W - 12, 6, 3, "#ffffff", a=56)
                rr(c, -hw + 6, hh + 20, max((CARD_W - 12) * a_t / AD_LEN, 6), 6, 3, GOLD)
    kp = b - (D - 0.34)
    if kp > 0:
        _glyph(c, "play", 0.7 + 0.3 * pop(kp, 0.14), ss(kp, 0.0, 0.05) * (1 - ss(kp, 0.2, 0.33)))
