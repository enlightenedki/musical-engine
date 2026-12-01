"""Frame compositor and encoder.

  python src/render.py                 # full video -> out/sbros_part1.mp4
  python src/render.py --sheet DIR     # one still per shot, for review
  python src/render.py --still 12.5,40 # single frames to build/still_*.png
"""
import argparse
import math
import os
import subprocess
import sys

import skia

import scenes_b  # noqa: F401  (registers all shots)
from gfx import *
from scenes_a import (SHOTS, TL, FPS, at, end, call_seconds, mmss, plate, T_CONSOLE, T_LABEL, T_CALL, T_ENDED,
                      RED, YEL, CYAN, INK)

CAP_Y, CAP_SIZE = 1215, 64
GRAIN = grain_images()
T_END = at("endcard")
T_AGO0, T_AGO1 = at("n31") - 0.05, at("n32") - 0.03
T_Q0, T_Q1 = at("n32", "крик") + 0.9, at("n34") - 0.05
T_QH0, T_QH1 = at("n32", "полиция") - 0.05, at("n33") - 0.03


def _vignette(c):
    sh = skia.GradientShader.MakeRadial((W / 2, H * 0.45), H * 0.72, [col("#000000", 0), col("#000000", 0), col("#000000", 190)], [0.0, 0.55, 1.0])
    c.drawPaint(skia.Paint(Shader=sh))
    for y in range(0, H, 6):
        c.drawRect(skia.Rect.MakeXYWH(0, y, W, 2), P("#000000", 22))


def draw_pill(c, t):
    if t >= T_END:
        return
    if T_LABEL <= t < T_CALL:  # the countdown plate
        rem = max(1, int(math.ceil(30 - call_seconds(t))))
        hot = rem <= 5
        k = pop(t - T_LABEL, 0.25) * (1 + (0.05 * pulse(t, 0.5) if hot else 0))
        with xf(c, 540, 252, k):
            rr(c, -290, -62, 580, 124, 22, "#d3202b" if hot else INK, a=245, outline=OUT if hot else RED, ow=6)
            text(c, "ДО СБРОСА", -262, 14, 40, "#ffffff", "mono", "l", ls=2)
            text(c, f"0:{rem:02d}", 262, 32, 92, "#ffffff" if hot else RED, "black", "r")
        return
    dot, fg = RED, "#e8eefc"
    if t < T_CONSOLE:
        s = "РОЗЫСК · С ВЕЧЕРА"
    elif t < T_LABEL:
        s = "112 · ВХОДЯЩИЙ ВЫЗОВ"
    elif T_AGO0 <= t < T_AGO1:
        s, dot, fg = "МИНУТУ НАЗАД", YEL, YEL
    elif t < T_ENDED:
        s = "112 · ВЫЗОВ " + mmss(call_seconds(t))
    else:
        s, fg = "ВЫЗОВ ЗАВЕРШЁН · " + mmss(call_seconds(t)), RED
    w = tw(s, 30, "mono", 2) + 86
    rr(c, 540 - w / 2, 190, w, 56, 14, INK, a=225, outline="#2a3350", ow=3)
    if t >= T_ENDED or (t * 1.2) % 1.0 < 0.6:
        circ(c, 540 - w / 2 + 30, 218, 9, dot)
    text(c, s, 540 - w / 2 + 54, 229, 30, fg, "mono", "l", ls=2)


def draw_question(c, t):
    if not (T_Q0 <= t < T_Q1) or T_QH0 <= t < T_QH1:
        return
    k = pop(t - (T_Q0 if t < T_QH0 else T_QH1), 0.25)
    parts = (("КРИКНУТЬ", YEL), (" ИЛИ ", "#ffffff"), ("МОЛЧАТЬ?", RED))
    size = 56
    w = sum(tw(s, size) for s, _ in parts)
    with xf(c, 540, 316, k * (1 + 0.012 * math.sin(t * 5))):
        rr(c, -w / 2 - 30, -46, w + 60, 92, 18, INK, a=245, outline="#ffffff", ow=5)
        x = -w / 2
        for s, colr in parts:
            text(c, s, x, 21, size, colr, "black", "l")
            x += tw(s, size)


def wrap(words, size, maxw=930):
    line_w = lambda ws: tw(" ".join(w for w, _ in ws), size)
    if line_w(words) <= maxw or len(words) < 2:
        return [words]
    best = min(range(1, len(words)), key=lambda i: max(line_w(words[:i]), line_w(words[i:])))
    return [words[:best], words[best:]]


def draw_caption(c, t):
    cap = next((x for x in TL.caps if x["t0"] <= t < x["t1"]), None)
    if cap is None:
        return
    words = [(w.upper(), colr) for w, colr in cap["words"]]
    size = CAP_SIZE
    lines = wrap(words, size)
    while max(tw(" ".join(w for w, _ in ln), size) for ln in lines) > 950:
        size -= 3
    lh = size * 1.22
    widths = [tw(" ".join(w for w, _ in ln), size) for ln in lines]
    bw, bh = max(widths) + 60, lh * len(lines) + 30
    k = 0.88 + 0.12 * pop(t - cap["t0"], 0.12)
    marina = cap["who"] == "marina"
    with xf(c, 540, CAP_Y, k):
        rr(c, -bw / 2 + 5, -bh / 2 + 8, bw, bh, 18, "#000000", a=110)
        rr(c, -bw / 2, -bh / 2, bw, bh, 18, "#0d0f17", a=238, outline=CYAN if marina else "#2a2d3a", ow=4)
        if marina:
            plate(c, "МАРИНА", -bw / 2 + 74, -bh / 2 - 22, 24, INK, CYAN, "mono", pad=12, r=8)
        for i, ln in enumerate(lines):
            x = -widths[i] / 2
            y = -bh / 2 + 15 + lh * i + size * 0.92
            for j, (w, colr) in enumerate(ln):
                s = w + (" " if j < len(ln) - 1 else "")
                text(c, w, x, y, size, {"y": YEL, "r": "#ff5252", None: "#ffffff"}[colr], "black", "l")
                x += tw(s, size)


def draw_frame(c, t, f=0):
    sh = next((s for s in reversed(SHOTS) if s["t0"] <= t), SHOTS[0])
    u, d = t - sh["t0"], sh["t1"] - sh["t0"]
    z = lerp(sh["zoom"][0], sh["zoom"][1], clamp(u / d)) * (1 + 0.035 * math.exp(-u / 0.07))
    c.clear(col("#000000"))
    c.save()
    c.translate(W / 2, H / 2)
    c.scale(z, z)
    c.translate(-W / 2, -H / 2)
    sh["fn"](c, t, u, d)
    c.restore()
    blit(c, cached("vignette", _vignette))
    blit(c, GRAIN[(f // 3) % len(GRAIN)], scale=3.0)  # grain held 3 frames: far cheaper to encode
    draw_pill(c, t)
    draw_question(c, t)
    draw_caption(c, t)


def frame_bytes(surface, f):
    draw_frame(surface.getCanvas(), f / FPS, f)
    return surface.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()


def render_range(f0, f1, out):
    surface = skia.Surface(W, H)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p",
                           "-threads", "1", out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        ff.stdin.write(frame_bytes(surface, f))
        if (f - f0) % 300 == 0:
            print(f"[{f0}-{f1}] frame {f}", flush=True)
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit("ffmpeg failed")


def still(t, path, scale=1.0):
    surface = skia.Surface(W, H)
    draw_frame(surface.getCanvas(), t, int(t * FPS))
    img = surface.makeImageSnapshot()
    if scale != 1.0:
        s2 = skia.Surface(int(W * scale), int(H * scale))
        s2.getCanvas().drawImageRect(img, skia.Rect.MakeWH(W * scale, H * scale), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        img = s2.makeImageSnapshot()
    img.save(path, skia.kJPEG if path.endswith(".jpg") else skia.kPNG)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--range", nargs=3, metavar=("F0", "F1", "OUT"))
    ap.add_argument("--still")
    ap.add_argument("--sheet")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    build = os.path.join(ROOT, "build")
    if a.range:
        return render_range(int(a.range[0]), int(a.range[1]), a.range[2])
    if a.still:
        for x in a.still.split(","):
            still(float(x), os.path.join(build, f"still_{float(x):07.2f}.png"))
        return
    if a.sheet:
        os.makedirs(a.sheet, exist_ok=True)
        for i, s in enumerate(SHOTS):
            t = s["t0"] + (s["t1"] - s["t0"]) * 0.72
            still(t, os.path.join(a.sheet, f"{i:02d}_{s['fn'].__name__}.jpg"), 0.25)
        print(len(SHOTS), "shots")
        return
    n = int(TL.total * FPS)
    cuts = [n * k // a.workers for k in range(a.workers + 1)]
    parts = [os.path.join(build, f"part{k}.mp4") for k in range(a.workers)]
    procs = [subprocess.Popen([sys.executable, __file__, "--range", str(cuts[k]), str(cuts[k + 1]), parts[k]]) for k in range(a.workers)]
    if any(p.wait() for p in procs):
        sys.exit("render worker failed")
    lst = os.path.join(build, "parts.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    out = os.path.join(ROOT, "out", "sbros_part1.mp4")
    wav = os.path.join(build, "audio.wav")
    # normalise to -14 LUFS with a measured static gain (keeps the mix dynamics intact)
    rep = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(rep.rsplit("I:", 1)[1].split("LUFS")[0])
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                           "-c:v", "copy", "-af", f"volume={-14 - lufs:.2f}dB,alimiter=limit=0.84:level=disabled", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                           "-movflags", "+faststart", "-shortest", out])
    print("wrote", out)


if __name__ == "__main__":
    main()
