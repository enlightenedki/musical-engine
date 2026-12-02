"""Frame compositor and encoder.

  python src/render.py                    # full video -> out/sbros_part1_60fps_hq.mp4, plus a zip that fits the upload limit
  python src/render.py --mux              # keep the rendered picture, redo sound, small encode and zip
  python src/render.py --sheet DIR        # one still per shot, for review (film time)
  python src/render.py --still 12.5,40    # single frames to build/still_*.jpg (output time, so the ad break is included)
  python src/render.py --bench            # per-shot render cost

Each frame: shot → scene surface (identity transform, so cached sprites blit 1:1) → camera (zoom, drift,
transition) → bloom, grade, vignette, grain → HUD (label pill, question plate, captions).
"""
import argparse
import math
import os
import subprocess
import sys
import time
import zipfile

import skia

import adbreak

import scenes_a  # noqa: F401  (registers the shots)
import scenes_b  # noqa: F401
from gfx import *
from stage import (SHOTS, TL, FPS, at, end, call_seconds, mmss, plate, T_CONSOLE, T_LABEL, T_CALL, T_ENDED,
                   RED, YEL, CYAN, INK)

CAP_Y, CAP_SIZE = 1232, 62
T_END = at("endcard")
T_AGO0, T_AGO1 = at("n31") - 0.05, at("n32") - 0.03
T_Q0, T_Q1 = at("n32", "крик") + 0.9, at("n34") - 0.05
T_QH0, T_QH1 = at("n32", "полиция") - 0.05, at("n33") - 0.03
WHIP_PRE, WHIP_POST = 0.10, 0.14

_A, _B, _SCR = skia.Surface(W, H), skia.Surface(W, H), skia.Surface(W, H)
_Q1, _Q2 = skia.Surface(W // 4, H // 4), skia.Surface(W // 4, H // 4)
DITHER = dither_image()
NAME = "sbros_part1_60fps"
ZIP_LIMIT = 49.0e6  # bytes; the chat accepts files up to 50 MB


def _matrix(sat=1.0, con=1.0, gain=(1, 1, 1), lift=(0, 0, 0)):
    lr, lg, lb = 0.2126, 0.7152, 0.0722
    rows = []
    for i in range(3):
        row = [lr * (1 - sat), lg * (1 - sat), lb * (1 - sat)]
        row[i] += sat
        rows += [x * con * gain[i] for x in row] + [0, 0.5 * (1 - con) * gain[i] + lift[i]]
    return skia.ColorFilters.Matrix(rows + [0, 0, 0, 1, 0])


GRADES = {
    None: _matrix(1.12, 1.07, (1.02, 1.0, 1.03), (0.0, 0.004, 0.014)),
    "flashback": _matrix(0.5, 1.12, (1.05, 1.0, 0.93), (0.01, 0.006, 0.0)),
}
BLOOM = skia.ColorFilters.Matrix([2.2, 0, 0, 0, -1.05, 0, 2.2, 0, 0, -1.05, 0, 0, 2.2, 0, -1.05, 0, 0, 0, 1, 0])


def _vignette(c):
    sh = skia.GradientShader.MakeRadial((W / 2, H * 0.46), H * 0.74, [col("#000000", 0), col("#000000", 0), col("#02030a", 185)], [0.0, 0.55, 1.0])
    c.drawPaint(skia.Paint(Shader=sh))
    for y in range(0, H, 4):
        c.drawRect(skia.Rect.MakeXYWH(0, y, W, 1), P("#000000", 16))


# ---------------------------------------------------------------- scene + camera
def shot_index(t):
    for i in range(len(SHOTS) - 1, -1, -1):
        if SHOTS[i]["t0"] <= t:
            return i
    return 0


def render_shot(surface, i, t):
    sh = SHOTS[i]
    tt = clamp(t, sh["t0"], sh["t1"] - 1e-3)
    c = surface.getCanvas()
    n = c.save()
    c.clear(col("#000000"))
    sh["fn"](c, tt, tt - sh["t0"], sh["t1"] - sh["t0"])
    c.restoreToCount(n)
    return surface.makeImageSnapshot()


def camera(i, t):
    sh = SHOTS[i]
    u, d = t - sh["t0"], sh["t1"] - sh["t0"]
    z = lerp(sh["zoom"][0], sh["zoom"][1], clamp(u / d)) * 1.012
    if not sh["tr"].startswith("whip"):
        z *= 1 + 0.04 * math.exp(-max(u, 0) / 0.07)  # punch-in on a hard cut
    return z, 5 * noise1(t * 0.7, i * 1.3), 4 * noise1(t * 0.6, i * 2.1 + 5)


def place(c, img, cam, dx=0.0, dy=0.0, blur=None):
    z, ox, oy = cam
    c.save()
    c.translate(W / 2 + ox + dx, H / 2 + oy + dy)
    c.scale(z, z)
    c.translate(-W / 2, -H / 2)
    p = skia.Paint()
    if blur:
        p.setImageFilter(skia.ImageFilters.Blur(blur[0], blur[1], skia.TileMode.kClamp))
    c.drawImage(img, 0, 0, LIN, p)
    c.restore()


def whip_state(t):
    """If t is inside a whip transition → (outgoing index, incoming index, progress 0..1, direction)."""
    i = shot_index(t)
    for j in (i, i + 1):
        if 0 < j < len(SHOTS) and SHOTS[j]["tr"].startswith("whip"):
            tc = SHOTS[j]["t0"]
            if tc - WHIP_PRE <= t < tc + WHIP_POST:
                return j - 1, j, (t - tc + WHIP_PRE) / (WHIP_PRE + WHIP_POST), SHOTS[j]["tr"][4]
    return None


def glitch(c, k, seed):
    """Tear the frame into shifted strips; k = strength 0..1."""
    img = c.getSurface().makeImageSnapshot()
    for s in range(9):
        y = int(rnd01(seed + s * 3.1) * H)
        h = int(30 + 140 * rnd01(seed + s * 5.7))
        dx = int(rnd(seed + s * 9.3) * 90 * k)
        c.drawImageRect(img, skia.Rect.MakeXYWH(0, y, W, h), skia.Rect.MakeXYWH(dx, y, W, h), NEAREST, skia.Paint())
        c.drawRect(skia.Rect.MakeXYWH(0, y + h - 3, W, 3), P("#ffffff", 70 * k))
    c.drawPaint(P("#4fd0ff", 26 * k))


# ---------------------------------------------------------------- HUD
def draw_pill(c, t):
    if t >= T_END:
        return
    if T_LABEL <= t < T_CALL:  # the countdown plate
        rem = max(1, int(math.ceil(30 - call_seconds(t))))
        hot = rem <= 5
        k = pop(t - T_LABEL, 0.25) * (1 + (0.05 * pulse(t, 0.5) if hot else 0))
        with xf(c, 540, 252, k):
            rr(c, -284, -54, 580, 124, 22, "#000000", a=110)
            rr(c, -290, -62, 580, 124, 22, "#d3202b" if hot else INK, a=245, outline=OUT if hot else RED, ow=6)
            text(c, "ДО СБРОСА", -262, 14, 40, "#ffffff", "mono", "l", ls=2)
            text(c, f"0:{rem:02d}", 262, 32, 92, "#ffffff" if hot else RED, "black", "r")
            frac = clamp(1 - call_seconds(t) / 30)
            rr(c, -262, 34, 300, 8, 4, "#ffffff", a=50)
            rr(c, -262, 34, 300 * frac, 8, 4, "#ffffff" if hot else RED)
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
    rr(c, 540 - w / 2 + 3, 195, w, 56, 14, "#000000", a=90)
    rr(c, 540 - w / 2, 190, w, 56, 14, INK, a=232, outline="#2a3350", ow=3)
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
        rr(c, -w / 2 - 24, -38, w + 60, 92, 18, "#000000", a=110)
        rr(c, -w / 2 - 30, -46, w + 60, 92, 18, INK, a=245, outline="#ffffff", ow=5)
        x = -w / 2
        for s, colr in parts:
            text(c, s, x, 21, size, colr, "black", "l")
            x += tw(s, size)


def wrap(words, size, maxw=920):
    line_w = lambda ws: tw(" ".join(w for w, _, _ in ws), size)
    if line_w(words) <= maxw or len(words) < 2:
        return [words]
    best = min(range(1, len(words)), key=lambda i: max(line_w(words[:i]), line_w(words[i:])))
    return [words[:best], words[best:]]


CAP_COL = {"y": YEL, "r": "#ff5252", None: "#ffffff"}


def draw_caption(c, t):
    cap = next((x for x in TL.caps if x["t0"] <= t < x["t1"]), None)
    if cap is None:
        return
    words = [(w.upper(), colr, wt) for (w, colr), wt in zip(cap["words"], cap["wt"])]
    size = CAP_SIZE
    lines = wrap(words, size)
    while max(tw(" ".join(w for w, _, _ in ln), size) for ln in lines) > 940:
        size -= 3
    lh = size * 1.22
    widths = [tw(" ".join(w for w, _, _ in ln), size) for ln in lines]
    bw, bh = max(widths) + 64, lh * len(lines) + 32
    k = 0.9 + 0.1 * pop(t - cap["t0"], 0.12)
    marina = cap["who"] == "marina"
    with xf(c, 540, CAP_Y, k):
        rr(c, -bw / 2 + 5, -bh / 2 + 9, bw, bh, 20, "#000000", a=120)
        rr(c, -bw / 2, -bh / 2, bw, bh, 20, "#0c0e16", a=240, outline=CYAN if marina else "#30344a", ow=4)
        if marina:
            plate(c, "МАРИНА", -bw / 2 + 76, -bh / 2 - 22, 24, INK, CYAN, "mono", pad=12, r=8)
        for i, ln in enumerate(lines):
            x = -widths[i] / 2
            y = -bh / 2 + 16 + lh * i + size * 0.92
            for j, (w, colr, wt) in enumerate(ln):
                since = t - wt + 0.04
                ww = tw(w, size)
                if since < 0:  # not spoken yet
                    text(c, w, x, y, size, CAP_COL[colr], "black", "l", a=90)
                else:  # spoken: full colour, the word pops as it lands
                    k2 = math.exp(-since / 0.07)  # a small hop, not wide enough to eat the word spaces
                    with xf(c, x + ww / 2, y - size * 0.34 - 7 * k2, 1 + 0.045 * k2):
                        text(c, w, -ww / 2, size * 0.34, size, CAP_COL[colr], "black", "l")
                x += ww + tw(" ", size)


# ---------------------------------------------------------------- frame
def draw_frame(c, t):
    """One frame of the film at film time t."""
    i = shot_index(t)
    sh = SHOTS[i]
    u = t - sh["t0"]
    c.clear(col("#000000"))
    ws = whip_state(t)
    if ws:
        a, b, p, direction = ws
        e = ease_io(p)
        horiz = direction in "LR"
        sgn = -1 if direction in "LU" else 1
        span = (W if horiz else H) * 1.02
        sig = 80 * math.sin(math.pi * p) + 0.1
        blur = (sig, 0.1) if horiz else (0.1, sig * 1.6)
        for idx, surf, off in ((a, _A, sgn * e * span), (b, _B, -sgn * (1 - e) * span)):
            img = render_shot(surf, idx, t)
            place(c, img, camera(idx, clamp(t, SHOTS[idx]["t0"], SHOTS[idx]["t1"])), off if horiz else 0, 0 if horiz else off, blur)
    else:
        place(c, render_shot(_A, i, t), camera(i, t))
    # --- bloom: blurred highlights added back
    img = c.getSurface().makeImageSnapshot()
    _Q1.getCanvas().drawImageRect(img, skia.Rect.MakeWH(W / 4, H / 4), LIN, skia.Paint(BlendMode=skia.BlendMode.kSrc))
    q2 = _Q2.getCanvas()
    q2.clear(0)
    q2.drawImage(_Q1.makeImageSnapshot(), 0, 0, NEAREST, skia.Paint(ColorFilter=BLOOM, ImageFilter=skia.ImageFilters.Blur(7, 7, skia.TileMode.kClamp)))
    sc = _SCR.getCanvas()
    sc.clear(0)
    sc.drawImageRect(_Q2.makeImageSnapshot(), skia.Rect.MakeWH(W, H), LIN, skia.Paint())
    c.drawImage(_SCR.makeImageSnapshot(), 0, 0, NEAREST, skia.Paint(BlendMode=PLUS, Alphaf=0.34))
    # --- grade
    c.drawImage(c.getSurface().makeImageSnapshot(), 0, 0, NEAREST, skia.Paint(ColorFilter=GRADES[sh["grade"]], BlendMode=skia.BlendMode.kSrc))
    blit(c, cached("vignette", _vignette))
    blit(c, DITHER)
    # --- cut effects
    tr = sh["tr"]
    if tr == "flash" and u < 0.4:
        c.drawPaint(P("#ffffff", 150 * math.exp(-u / 0.08)))
    if tr == "glitch" and u < 0.22:
        glitch(c, 1 - u / 0.22, int(t * 30) * 1.7)
    nxt = SHOTS[i + 1] if i + 1 < len(SHOTS) else None
    if nxt and nxt["tr"] == "glitch" and sh["t1"] - t < 0.07:
        glitch(c, 0.7, int(t * 30) * 1.7)
    din = 0.16 if i == 0 else 0.35  # the very first image has to be there at once
    if tr == "dip" and u < din:
        c.drawPaint(P("#000000", 255 * (1 - ss(u, 0.0, din))))
    if nxt and nxt["tr"] == "dip" and sh["t1"] - t < 0.3:
        c.drawPaint(P("#000000", 255 * ss(t, sh["t1"] - 0.3, sh["t1"] - 0.03)))
    if t > TL.total - 0.5:
        c.drawPaint(P("#000000", 255 * ss(t, TL.total - 0.5, TL.total - 0.05)))
    # --- HUD
    draw_pill(c, t)
    draw_question(c, t)
    draw_caption(c, t)


_FRZ = {}


def frozen():
    """The film frame the break pauses on: as it was, and blurred and darkened to sit behind the banner."""
    if not _FRZ:
        s = skia.Surface(W, H)
        draw_frame(s.getCanvas(), adbreak.T_PAUSE)
        img = s.makeImageSnapshot()
        s2 = skia.Surface(W, H)
        cv = s2.getCanvas()
        cv.drawImage(blur_image(img, 13), 0, 0)
        cv.drawPaint(P("#04050a", 168))
        _FRZ["img"], _FRZ["dim"] = img, s2.makeImageSnapshot()
    return _FRZ["img"], _FRZ["dim"]


def draw_output(c, T):
    """One frame of the finished video at output time T (film + ad break)."""
    t, b = adbreak.to_film(T)
    if b is None:
        draw_frame(c, t)
    else:
        adbreak.draw(c, b, *frozen())


def frame_bytes(surface, f):
    draw_output(surface.getCanvas(), f / FPS)
    return surface.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()


def render_range(f0, f1, out):
    surface = skia.Surface(W, H)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-maxrate", "7500k", "-bufsize", "15M",
                           "-g", str(FPS * 2), "-pix_fmt", "yuv420p", "-threads", "1", out], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(f0, f1):
        ff.stdin.write(frame_bytes(surface, f))
        if (f - f0) % 300 == 0:
            print(f"[{f0}-{f1}] frame {f}  {time.time() - t0:.0f}s", flush=True)
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit("ffmpeg failed")


def still(t, path, scale=1.0, film=False):
    surface = skia.Surface(W, H)
    (draw_frame if film else draw_output)(surface.getCanvas(), t)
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
    ap.add_argument("--at", type=float, default=0.72, help="where inside each shot the sheet still is taken")
    ap.add_argument("--scale", type=float, default=0.25)
    ap.add_argument("--bench", action="store_true")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--mux", action="store_true", help="keep the rendered picture, only lay the current build/audio.wav under it")
    a = ap.parse_args()
    build = os.path.join(ROOT, "build")
    if a.range:
        return render_range(int(a.range[0]), int(a.range[1]), a.range[2])
    if a.still:
        for x in a.still.split(","):
            still(float(x), os.path.join(build, f"still_{float(x):07.2f}.jpg"), a.scale if a.scale != 0.25 else 1.0)
        return
    if a.sheet:
        os.makedirs(a.sheet, exist_ok=True)
        import traceback
        bad = 0
        for i, s in enumerate(SHOTS):
            t = s["t0"] + (s["t1"] - s["t0"]) * a.at
            try:
                still(t, os.path.join(a.sheet, f"{i:02d}_{s['name']}.jpg"), a.scale, film=True)
            except Exception:
                bad += 1
                print("FAILED", s["name"], traceback.format_exc().strip().splitlines()[-3:], flush=True)
        print(len(SHOTS), "shots,", bad, "failed")
        return
    if a.bench:
        surface = skia.Surface(W, H)
        tot = 0.0
        for i, s in enumerate(SHOTS):
            ts = [s["t0"] + (s["t1"] - s["t0"]) * k for k in (0.3, 0.5, 0.7, 0.9)]
            draw_frame(surface.getCanvas(), ts[0])
            t0 = time.time()
            for x in ts[1:]:
                draw_frame(surface.getCanvas(), x)
            ms = (time.time() - t0) / 3 * 1000
            tot += ms * (s["t1"] - s["t0"]) * FPS
            print(f"{s['name']:18s} {ms:6.0f} ms")
        print(f"estimated draw time, one worker: {tot / 1000 / 60:.1f} min")
        return
    adbreak.prepare()
    n = int(round(adbreak.total() * FPS))
    cuts = [n * k // a.workers for k in range(a.workers + 1)]
    parts = [os.path.join(build, f"part{k}.mp4") for k in range(a.workers)]
    if not a.mux:
        procs = [subprocess.Popen([sys.executable, __file__, "--range", str(cuts[k]), str(cuts[k + 1]), parts[k]]) for k in range(a.workers)]
        if any(p.wait() for p in procs):
            sys.exit("render worker failed")
    lst = os.path.join(build, "parts.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    out_dir = os.path.join(ROOT, "out")
    os.makedirs(out_dir, exist_ok=True)
    hq = os.path.join(out_dir, NAME + "_hq.mp4")
    wav = os.path.join(build, "audio.wav")
    # static gain to -14 LUFS, measured on the film without the ad so the banner does not move the film's level
    rep = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", os.path.join(build, "audio_main.wav"), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    lufs = float(rep.rsplit("I:", 1)[1].split("LUFS")[0])
    af = f"volume={-14 - lufs:.2f}dB,alimiter=limit=0.84:level=disabled"
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                           "-c:v", "copy", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                           "-movflags", "+faststart", "-shortest", hq])
    print("wrote", hq, f"{os.path.getsize(hq) / 1e6:.0f} MB")
    deliver(hq, out_dir, build)


def deliver(hq, out_dir, build):
    """A second encode small enough to send as a zip: two-pass H.264 sized to ZIP_LIMIT."""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", hq],
                               capture_output=True, text=True).stdout)
    small, zpath = os.path.join(build, NAME + ".mp4"), os.path.join(out_dir, NAME + ".zip")
    if os.path.getsize(hq) <= ZIP_LIMIT - 4096:
        small = hq  # the full-quality file already fits
    else:
        akbps = 128
        vkbps = int((ZIP_LIMIT * 8 / dur) / 1000 - akbps - 14)  # 14 kbit/s for container overhead
        common = ["ffmpeg", "-v", "error", "-y", "-i", hq, "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-b:v", f"{vkbps}k",
                  "-maxrate", f"{vkbps * 3}k", "-bufsize", f"{vkbps * 6}k", "-g", str(FPS * 4), "-pix_fmt", "yuv420p",
                  "-x264-params", "aq-mode=3", "-passlogfile", os.path.join(build, "x264pass")]
        subprocess.check_call(common + ["-pass", "1", "-an", "-f", "null", os.devnull])
        subprocess.check_call(common + ["-pass", "2", "-c:a", "aac", "-b:a", f"{akbps}k", "-movflags", "+faststart", small])
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_STORED) as z:
        z.write(small, NAME + ".mp4")
    print("wrote", zpath, f"{os.path.getsize(zpath) / 1e6:.1f} MB (video {os.path.getsize(small) / 1e6:.1f} MB)")
    if os.path.getsize(zpath) > 50e6:
        sys.exit("zip is over 50 MB")


if __name__ == "__main__":
    main()
