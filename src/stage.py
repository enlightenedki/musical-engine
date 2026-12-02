"""Sets, lighting set-ups and reusable UI shared by the shots."""
import math
import os
import random

import numpy as np
import skia

import chars
from gfx import *
from timeline import TL, FPS, ENV_FPS, BEEP_LEN, EP, BUILD

at, end = TL.at, TL.end
_env = os.path.join(BUILD, "env.npy")
ENV = np.load(_env) if os.path.exists(_env) else np.zeros(1, np.float32)  # not there yet on the very first audio build
RED, YEL, GRN, CYAN, INK = "#ff3b3b", "#ffd23f", "#3ddc84", "#4fd0ff", "#0b0e17"

SHOTS = []


def shot(t0, zoom=(1.0, 1.045), tr="cut", grade=None, loc=None):
    """Register a shot. tr = how we cut INTO it: cut | whipL | whipR | whipU | whipD | flash | dip | glitch.

    loc = where the shot is, for the ambience (episode 1 maps shot names to places in audio.py instead).
    """
    def deco(fn):
        SHOTS.append({"t0": t0, "fn": fn, "zoom": zoom, "tr": tr, "grade": grade, "name": fn.__name__, "loc": loc})
        return fn
    return deco


def talk(t):
    x = t * ENV_FPS
    i = int(x)
    if i < 1 or i + 1 >= len(ENV):
        return 0.0
    fr = x - i  # interpolate so the mouth moves on every frame, not every other one
    cur, prev = ENV[i] * (1 - fr) + ENV[i + 1] * fr, ENV[i - 1] * (1 - fr) + ENV[i] * fr
    return float(clamp(0.55 * cur + 0.45 * prev))


def blink(t, seed=0.0):
    ph = (t + seed) % 3.6
    return clamp(1 - abs(ph - 0.1) / 0.09)


# ---------- the phone line, as one consistent signal ----------
# Each episode fills these in; clicks of the sergeant's radio (ids k_…) are not on the phone line.
B_ALL = sorted(x for k, v in TL.beeps.items() if not k.startswith("k_") for x in v)
LINE_BREATH = []  # (t0, t1, amplitude, period): somebody breathing into the phone
LINE_GASP = []  # t: a sharp breath in
LINE_BUSY = []  # (t0, t1): busy tone
LINE_DEAD = []  # (t0, t1): no line at all
LINE_TALK = []  # (t0, t1): somebody speaking into the phone, the trace follows the voice
LINE_HITS = []  # (t, amplitude): a short noise on the line — a step, a click
if EP == "1":
    T_BR0, T_BR0E = at("n02", "здесь"), end("m03") + 1.0
    T_BR1, T_BR1E = at("m29"), at("n31")
    T_GASP = at("n36", "вдох") + 0.25
    T_BUSY = at("n36", "гудки") + 0.55
    T_DEAD = T_BUSY
    while T_DEAD < end("n36") + 0.55:
        T_DEAD += 0.7
    T_CONSOLE = at("n01", "сказать")
    T_LABEL = at("n01", "а")
    T28, T29 = at("n02", "28"), at("n02", "29")
    T_CALL = at("m03")
    T_ENDED = at("n36", "вызов")
    LINE_BREATH += [(T_BR0, T_BR0E, 0.2, 0.78), (T_BR1, T_BR1E, 0.2, 0.78)]
    LINE_GASP.append(T_GASP)
    LINE_BUSY.append((T_BUSY, T_DEAD))
    LINE_DEAD.append((T_DEAD, 1e9))

    def call_seconds(t):
        """Seconds shown on the call timer (dramatic time: it stalls at 0:29 while Marina hesitates)."""
        if t < T28:
            return lerp(0, 28, clamp((t - T_LABEL) / (T28 - T_LABEL)))
        if t < T29:
            return 28
        if t < T_CALL:
            return 29
        return 30 + (min(t, T_ENDED) - T_CALL)


def line_amp(x):
    for b in B_ALL:
        if b <= x < b + BEEP_LEN:
            return 1.0
    for t0, t1 in LINE_DEAD:
        if t0 <= x < t1:
            return 0.0
    for t0, t1 in LINE_BUSY:
        if t0 <= x < t1 and (x - t0) % 0.7 < 0.35:
            return 0.6
    a = 0.025
    for t0, t1, amp, per in LINE_BREATH:
        if t0 < x < t1:
            a += amp * math.sin(math.pi * ((x / per) % 1.0)) ** 2
    for g in LINE_GASP:
        if g < x < g + 0.7:
            a += 0.55 * (x - g) / 0.7
    for t0, t1 in LINE_TALK:
        if t0 <= x < t1:
            a += 0.8 * talk(x)
    for t0, amp in LINE_HITS:
        if t0 <= x < t0 + 0.22:
            a += amp * (1 - (x - t0) / 0.22)
    return a


def wave(c, x, y, w, h, t, color=CYAN, window=3.0, n=150, lw=5, a=255):
    step = window / n
    base = math.floor(t / step)
    p = skia.Path()
    for i in range(n + 1):
        k = base - (n - i)
        yy = y + h / 2 * line_amp(k * step) * rnd(k)
        (p.moveTo if i == 0 else p.lineTo)(x + w * i / n, yy)
    c.drawPath(p, S(color, lw + 10, a * 0.16))
    c.drawPath(p, S(color, lw, a))
    circ(c, x + w, y + h / 2 * line_amp(base * step) * rnd(base), lw + 3, "#ffffff", a=a)


def mmss(s):
    s = int(s)
    return f"{s // 60:02d}:{s % 60:02d}"


# ---------- reusable UI ----------
def plate(c, s, x, y, size=54, fg="#ffffff", bg=INK, face="black", pad=26, r=14, a=255, outline=None, ow=5, ls=0.0, align="c"):
    """Label box centred on (x, y)."""
    w = tw(s, size, face, ls) + pad * 2
    h = size * 1.42
    x0 = x - w / 2 if align == "c" else x
    rr(c, x0 + 4, y - h / 2 + 7, w, h, r, "#000000", a=a * 0.35)
    rr(c, x0, y - h / 2, w, h, r, bg, a=a, outline=outline, ow=ow, oa=a)
    text(c, s, x0 + pad, y + size * 0.36, size, fg, face, "l", a=a, ls=ls)
    return w


def stamp(c, s, x, y, u, color=RED, rot=-8, size=120):
    """Slammed-on verdict stamp; u = seconds since it landed."""
    if u < 0:
        return
    k = clamp(u / 0.13)
    sc = lerp(2.3, 1.0, 1 - (1 - k) ** 3) * (1 + 0.04 * math.exp(-max(u - 0.13, 0) / 0.08) * (u > 0.13))
    if 0.13 < u < 0.45:  # shock ring
        q = (u - 0.13) / 0.32
        c.drawCircle(x, y, 120 + 260 * q, S("#ffffff", 10 * (1 - q) + 1, 150 * (1 - q)))
    with xf(c, x, y, sc, rot):
        w = tw(s, size, "black") + size * 0.7
        h = size * 1.45
        rr(c, -w / 2 + 8, -h / 2 + 14, w, h, 22, "#000000", a=120 * k)
        rr(c, -w / 2, -h / 2, w, h, 22, color, a=255 * k, outline=OUT, ow=8, oa=255 * k)
        rr(c, -w / 2 + 6, -h / 2 + 6, w - 12, h * 0.42, 16, "#ffffff", a=34 * k)
        rr(c, -w / 2 + 12, -h / 2 + 12, w - 24, h - 24, 14, outline="#ffffff", ow=5, oa=235 * k)
        text(c, s, 0, size * 0.36, size, "#ffffff", "black", a=255 * k)


def panel(c, x, y, w, h, title=None, accent=CYAN, a=235):
    rr(c, x, y, w, h, 26, "#0c1424", a=a, outline=accent, ow=4, oa=150)
    for (px, py, sx, sy) in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):  # corner ticks
        line(c, px + sx * 14, py + sy * 14, px + sx * 46, py + sy * 14, accent, 5, a=a)
        line(c, px + sx * 14, py + sy * 14, px + sx * 14, py + sy * 46, accent, 5, a=a)
    if title:
        circ(c, x + 40, y + 46, 9, accent)
        text(c, title, x + 64, y + 57, 30, accent, "mono", "l", ls=2)
        line(c, x + 24, y + 88, x + w - 24, y + 88, accent, 2, a=70)


def legend(c, a=255):
    """Tiny reminder of the rule under the top label."""
    y = 326
    w1 = tw("1 ГУДОК — ДА", 26, "mono") + 28
    w2 = tw("2 — НЕТ", 26, "mono") + 28
    x = 540 - (w1 + w2 + 12) / 2
    rr(c, x, y - 22, w1, 44, 10, INK, a=a * 0.85, outline=GRN, ow=3, oa=a * 0.7)
    text(c, "1 ГУДОК — ДА", x + 14, y + 9, 26, GRN, "mono", "l", a=a)
    rr(c, x + w1 + 12, y - 22, w2, 44, 10, INK, a=a * 0.85, outline=RED, ow=3, oa=a * 0.7)
    text(c, "2 — НЕТ", x + w1 + 26, y + 9, 26, RED, "mono", "l", a=a)


def cone(c, x, y, ang, length, spread, color="#fff2c0", a=70):
    """Flashlight / searchlight beam."""
    p = skia.Path()
    p.moveTo(x, y)
    p.lineTo(x + length * math.cos(ang - spread), y + length * math.sin(ang - spread))
    p.lineTo(x + length * math.cos(ang + spread), y + length * math.sin(ang + spread))
    p.close()
    sh = skia.GradientShader.MakeRadial((x, y), length, [col(color, a), col(color, 0)])
    c.drawPath(p, skia.Paint(Shader=sh, AntiAlias=True))


# =====================================================================
# Operations room
# =====================================================================
def _ops_wall(c):
    vgrad(c, "#111d3a", "#05070e", 100, 1500)
    for x in (120, 540, 960):  # ceiling strips
        rr(c, x - 110, 120, 220, 18, 9, "#a8c8ff", a=130)
        glow(c, x, 130, 260, "#6f9dff", 60)
    for i in range(3):  # video wall
        for j in range(2):
            x, y = 30 + i * 346, 300 + j * 216
            rr(c, x, y, 330, 204, 8, ("#0d2a52", "#0b2446", "#11305c")[(i + j) % 3], outline="#03050a", ow=8)
    rs = random.Random(2)
    for k in range(14):
        x0, y0 = rs.randint(40, 700), rs.randint(310, 700)
        line(c, x0, y0, x0 + rs.randint(-200, 200), y0 + rs.randint(-120, 120), "#3f8cff", 5, a=130)
    for k in range(18):
        circ(c, rs.randint(50, 700), rs.randint(320, 710), rs.randint(5, 10), rs.choice(["#ff4b3b", "#ffd23f", "#4fd0ff"]), a=220)
    for k in range(9):
        rr(c, 740, 322 + k * 42, rs.randint(120, 290), 16, 6, "#7fb0ff", a=150)
    rr(c, 790, 180, 250, 84, 12, "#04060a")
    text(c, "02:47", 915, 244, 60, "#ff4b3b", "mono")
    for (x, y, s, colr) in ((150, 1010, 1.0, "#2f7bff"), (470, 980, 0.9, "#2aa0c8"), (930, 1020, 1.0, "#2f7bff"),
                            (720, 1150, 1.25, "#3b6fe0"), (40, 1190, 1.3, "#2aa0c8")):  # colleagues at their desks
        rr(c, x - 105 * s, y - 150 * s, 210 * s, 130 * s, 10, colr, a=230)
        glow(c, x, y - 90 * s, 260 * s, colr, 90)
        circ(c, x + 14 * s, y + 10 * s, 50 * s, "#04060c")
        rr(c, x - 80 * s, y + 50 * s, 190 * s, 300 * s, 60 * s, "#04060c")
        arc(c, x + 14 * s, y + 10 * s, 56 * s, 190, 160, "#0e1220", 12 * s)
    c.drawRect(skia.Rect.MakeLTRB(-PAD, 1330, W + PAD, H + PAD), P("#05070d"))
    line(c, -PAD, 1330, W + PAD, 1330, "#22335a", 6)


def _ops_wall_near(c):
    c.translate(540, 760)
    c.scale(1.55, 1.55)
    c.translate(-540, -760)
    _ops_wall(c)


OPS_LIGHTS = ((190, 420, 300, "#3f8cff", 2.3), (880, 470, 260, "#4fd0ff", 3.1), (150, 960, 240, "#2f7bff", 1.7), (930, 980, 240, "#2aa0c8", 2.7))


def ops_bg(c, t, near=False, dx=0.0, dy=0.0, mood="cool"):
    if near:
        backdrop(c, "ops_near", _ops_wall_near, dx, dy, blur=22)
    else:
        backdrop(c, "ops_far", _ops_wall, dx, dy, blur=9)
    for k, (x, y, r, colr, per) in enumerate(OPS_LIGHTS):  # screens flickering behind her
        glow(c, x + dx, y + dy, r * (1.5 if near else 1.0), colr, 26 + 34 * pulse(t + k, per))
    if mood == "red":
        tint(c, "#4a060a", 50 + 40 * pulse(t, 0.8))
    elif mood == "tense":
        tint(c, "#05060c", 70)
        tint(c, "#4a060a", 14 + 14 * pulse(t, 1.6))
    elif mood == "warm":
        glow(c, 1120, 760, 760, "#fff0d0", 80)
    shadow(c, 540, 1000, 760, 900, 120)


def desk(c, t, alarm=0.0):
    """Marina's desk in her own (head-unit) coordinates."""
    shape(c, "M -1100 338 L 1100 338 L 1100 1500 L -1100 1500 Z", "#131a2b", outline=OUT)
    line(c, -1100, 348, 1100, 348, "#33405f", 5)
    oval(c, 0, 540, 430, 120, "#2f6fd8", a=36)
    shape(c, "M -150 392 L 150 392 L 174 474 L -174 474 Z", "#0b0f18", outline=OUT, ow=5)
    for r_ in range(3):
        hw = 138 + r_ * 9
        for k in range(11):
            rr(c, -hw + k * (2 * hw / 11) + 2, 402 + r_ * 23, 2 * hw / 11 - 4, 16, 4, "#1f293d")
    shape(c, "M 196 372 L 372 372 L 394 480 L 178 480 Z", "#1a2030", outline=OUT, ow=5)
    oval(c, 262, 430, 42, 29, "#3a0d12", outline=OUT, ow=4)
    oval(c, 262, 422, 35, 23, mixc("#a01a22", "#ff5a5a", alarm), outline=OUT, ow=4)
    oval(c, 254, 416, 16, 7, "#ffffff", a=70)
    for k in range(3):
        circ(c, 340, 402 + k * 26, 7, (GRN if k == 0 else "#3a4050"), outline=OUT, ow=3)
    rr(c, -334, 352, 72, 86, 12, "#d7deea", outline=OUT, ow=5)
    arc(c, -264, 394, 20, -70, 140, OUT, 7)
    oval(c, -298, 357, 30, 9, "#3a2a22", outline=OUT, ow=4)
    with xf(c, -250, 500, rot=-8):
        rr(c, -52, -34, 104, 74, 4, "#ffe9a8", outline=OUT, ow=4)
        for k in range(3):
            line(c, -36, -14 + k * 16, 30 - k * 14, -14 + k * 16, "#8a7a4a", 4)


def marina_shot(c, t, s=2.0, cy=760, cx=540, look=(0, 0.1), brow=0.0, wide=0.0, mouth="talk", mood="cool",
                reach=0.0, typing=0.0):
    near = s >= 2.7
    sx, sy = 9 * noise1(t * 0.33, 3.1), 5 * noise1(t * 0.29, 1.7)
    ops_bg(c, t, near, -sx * 1.2, -sy * 1.2, mood)
    mo = talk(t)
    bob = 2.0 * math.sin(t * 1.25) + 3.0 * mo
    tilt = 1.4 * noise1(t * 0.45, 5.0) + 2.2 * look[0] + 1.2 * mo * math.sin(t * 6.0)
    dart = 1.0 if (t * 0.9) % 1.0 < 0.5 else -1.0  # small saccades keep the eyes alive
    look = (look[0] + 0.05 * dart * (0.5 + 0.5 * noise1(t * 0.7, 2.0)), look[1] + 0.03 * noise1(t * 1.1, 8.0))
    chars.LIGHT = 1 if mood == "warm" else -1

    def fig(cv):
        with xf(cv, cx + sx * 0.5, cy + bob + sy * 0.5, s):
            if mouth == "talk":
                chars.marina(cv, look, blink(t, 1.3), brow, "open", mo, wide, tilt=tilt)
            else:
                chars.marina(cv, look, blink(t, 1.3), brow, mouth, 1.0, wide, tilt=tilt)
            desk(cv, t, alarm=pulse(t, 0.8) if mood == "red" else 0.25)
            chars.marina_arms(cv, t, reach, typing)

    key = (mood, round(cx / 40), round(cy / 40), round(s, 1))
    if mood == "red":
        lm = radial_light(("mar",) + key, cx - 140 * s, cy + 300 * s, 900 * s, "#ffe4dc", "#5a3048")
    elif mood == "tense":
        lm = radial_light(("mar",) + key, cx - 140 * s, cy + 300 * s, 820 * s, "#f6f8ff", "#2c3460")
    elif mood == "warm":
        lm = radial_light(("mar",) + key, cx + 330 * s, cy + 40 * s, 760 * s, "#fff2d8", "#4a5a90")
    else:
        lm = radial_light(("mar",) + key, cx - 140 * s, cy + 300 * s, 900 * s, "#ffffff", "#56669c")
    rimc = RED if mood == "red" else ("#ffd9a0" if mood == "warm" else ("#ff7a66" if mood == "tense" else CYAN))
    lit(c, record(fig), lm, rim=(10, -7, rimc, 0.6))
    if mood == "red":
        glow(c, cx + 262 * s, cy + 422 * s, 150 * s, RED, 70 + 80 * pulse(t, 0.8))


# =====================================================================
# Over-the-shoulder: Marina's monitor
# =====================================================================
def _ui_room(c):
    c.drawPaint(P("#04060b"))
    glow(c, 150, 230, 420, "#2f6fd8", 60)
    glow(c, 960, 190, 340, "#2aa0c8", 46)
    rr(c, 34, 256, 1012, 950, 32, "#0a0c13", outline="#1e2330", ow=6)
    rr(c, 60, 282, 960, 890, 14, "#070d1a")
    with clip(c, 60, 282, 960, 890, 14):
        grad(c, 60, 282, 960, 890, "#0b1830", "#060a14")
        for x in range(60, 1021, 60):
            line(c, x, 282, x, 1172, "#18294a", 2, a=120)
        for y in range(282, 1173, 60):
            line(c, 60, y, 1020, y, "#18294a", 2, a=120)
        rr(c, 60, 282, 960, 46, 0, "#0d1b33")
        line(c, 60, 328, 1020, 328, "#1f3660", 2)
    circ(c, 540, 1189, 5, "#3ddc84")
    rr(c, 486, 1206, 108, 120, 6, "#0a0c13", outline="#161a24", ow=4)
    rr(c, 360, 1312, 360, 30, 14, "#0c0f17", outline="#161a24", ow=4)
    c.drawRect(skia.Rect.MakeLTRB(0, 1338, W, H), P("#090c14"))
    line(c, 0, 1338, W, 1338, "#1c2437", 4)
    rr(c, 240, 1376, 600, 78, 14, "#0d111b", outline="#182033", ow=4)
    for r_ in range(3):
        for k in range(17):
            rr(c, 252 + k * 34, 1385 + r_ * 21, 28, 15, 4, "#161d2e")
    rr(c, 890, 1384, 72, 112, 34, "#0d111b", outline="#182033", ow=4)
    rr(c, 96, 1368, 84, 100, 14, "#10141f", outline="#182033", ow=4)
    arc(c, 182, 1416, 22, -70, 140, "#182033", 7)


def ui_view(c, t, accent=CYAN, slump=0.0, back=True, clock=True):
    """Dark desk, a monitor filling the upper frame, Marina's head from behind below the captions."""
    blit(c, cached("ui_room", _ui_room))
    rr(c, 60, 282, 960, 890, 14, outline=accent, ow=3, oa=90)
    glow(c, 540, 1360, 660, accent, 44, ry=120)
    if clock:
        sec = 2 * 3600 + 41 * 60 + 12 + int(t)
        text(c, "ЕДДС 112 · СМЕНА 3", 84, 315, 24, "#6f8fc0", "mono", "l", ls=1)
        text(c, f"{sec // 3600:02d}:{sec // 60 % 60:02d}:{sec % 60:02d}", 996, 315, 24, "#6f8fc0", "mono", "r", ls=1)
    if back:
        sx = 5 * noise1(t * 0.4, 2.2)

        def fig(cv):
            with xf(cv, 540 + sx, 1716 + 90 * slump + 2 * math.sin(t * 1.25), 1.9):
                chars.marina_back(cv, slump)

        lm = radial_light("uiback", 540, 1180, 1100, "#dfe6ff", "#3a4268")
        lit(c, record(fig), lm, rim=(0, -12, accent, 0.85))


# =====================================================================
# Storage room (Misha)
# =====================================================================
def _store(c):
    c.drawPaint(P("#07080d"))
    rs = random.Random(5)
    for y in (430, 840, 1280, 1720):
        rr(c, -PAD, y, W + 2 * PAD, 24, 4, "#12151f")
        x = -40
        while x < W + 20:
            w, h = rs.randint(90, 200), rs.randint(90, 250)
            if rs.random() < 0.72:
                rr(c, x, y - h, w, h, 8, mixc("#0d1018", "#1a2030", rs.random()), outline="#06070b", ow=4)
                rr(c, x + w * 0.2, y - h * 0.62, w * 0.6, h * 0.2, 4, "#2a3246", a=110)
            else:
                for k in range(2):
                    rr(c, x + k * 68, y - 120, 56, 120, 16, "#18282c", outline="#06070b", ow=4)
                    rr(c, x + k * 68 + 4, y - 132, 48, 18, 6, "#2a3246")
                w = 136
            x += w + rs.randint(14, 60)
    line(c, -PAD, 250, 330, 250, "#171b27", 12)
    for k, x in enumerate((50, 210)):
        shape(c, ["M", x, 250, "Q", x - 96, 300, x - 104, 770, "L", x + 104, 770, "Q", x + 96, 300, x, 250, "Z"], ("#11141f", "#17131c")[k], outline="#06070b", ow=4)
    line(c, 1010, 180, 956, 1760, "#171b27", 14)
    rr(c, 900, 1700, 130, 70, 10, "#141823")


def boy_shot(c, t, s=1.8, cy=640, look=(0, 0.45), wide=0.7, beeps=(), cover=0.0, light=1.0, brow=-0.7, mouth="wavy", cx=540,
             extra=None, door=False, tears=0.0):
    """Misha in the dark, lit from below by the phone. extra(cv) draws in his head units, under the same light."""
    sx, sy = 7 * noise1(t * 0.31, 7.7), 4 * noise1(t * 0.27, 4.2)
    backdrop(c, "store", _store, -sx, -sy, blur=5)
    since = min([t - b for b in beeps if t >= b], default=9.0)
    flash = math.exp(-since / 0.22)
    L = clamp(light * (1 - 0.85 * cover))
    px, py = cx, cy + s * 250
    tremble = 1.2 * math.sin(t * 29) * (0.4 + 0.6 * wide)
    chars.LIGHT = -1

    def fig(cv):
        with xf(cv, cx + tremble + sx * 0.4, cy + 1.5 * math.sin(t * 2.6), s):
            chars.misha(cv, look=look, blink=blink(t, 0.4) if wide < 0.95 else 0, brow=brow, mouth=mouth, wide=wide,
                        tilt=1.5 * noise1(t * 0.6, 9.0))
            if tears > 0:
                for sgn in (-1, 1):
                    oval(cv, sgn * 46, 34, 22, 8, "#cfe8ff", a=200 * tears)
                    oval(cv, sgn * 60 + 4, 62 + 22 * ((t * 0.5 + sgn * 0.2) % 1.0), 6, 10, "#cfe8ff", a=220 * tears)
            chars.boy_lap(cv, lit=L, pressed=since < 0.2, t=t)
            if extra:
                extra(cv)

    lv = round(L * 5)
    Lq = lv / 5
    lm = radial_light(("boy", lv, round(cx / 40), round(cy / 40), round(s, 1)), px, py - s * 40, 940 * (0.6 + 0.4 * Lq) * s / 1.8,
                      mixc("#161c24", "#eef8ea", Lq), "#10141c", mid=mixc("#12161c", "#b4d6c0", Lq), mid_at=0.6)
    lit(c, record(fig), lm, rim=(12, -2, "#ffcf80", 0.5) if door else None)
    glow(c, px, py - s * 80, 430 * s / 1.8, "#9dffb4", (34 + 70 * flash) * L)
    motes(c, t, 16, seed=cx, color="#cfffd8", a=80 * L, box=(cx - 420, cy - 260, cx + 420, cy + 620), speed=10)
    if since < 0.6:
        for k in range(2):
            r = 60 + (since + k * 0.12) * 520
            c.drawCircle(px, py, r, S("#bdf7c6", 6, 200 * (1 - since / 0.6)))
    return flash


def keyhole(c, t):
    glow(c, 930, 520, 260, "#ffcf80", 120 + 20 * math.sin(t * 3.1))
    rr(c, 900, 470, 60, 110, 14, "#0c0d12", outline="#1a1c26", ow=5)
    circ(c, 930, 505, 13, "#ffdf9a")
    shape(c, "M 922 508 L 938 508 L 944 552 L 916 552 Z", "#ffdf9a")


# =====================================================================
# The flat: hallway, nursery
# =====================================================================
def _hall(c):
    vgrad(c, "#6a4a30", "#22160f", 200, 1700)
    for x in range(-PAD, W + PAD, 96):
        rr(c, x, -PAD, 48, H + 2 * PAD, 0, "#3a2416", a=70)
    for x in range(-PAD + 24, W + PAD, 96):
        for y in range(-PAD, H + PAD, 120):
            poly(c, [(x, y + 50), (x + 9, y + 62), (x, y + 74), (x - 9, y + 62)], "#9a7848", a=70)
    glow(c, 540, 330, 780, "#ffcf8a", 200)
    line(c, 540, -PAD, 540, 250, "#1a120c", 8)
    rr(c, 464, 246, 152, 64, 28, "#fff0c8")
    rr(c, -PAD, 520, 340, 26, 8, "#2a1a10")  # coat rack
    for k, (x, colr) in enumerate(((40, "#1a1416"), (190, "#2a2030"))):
        shape(c, ["M", x, 540, "Q", x - 100, 590, x - 110, 1180, "L", x + 110, 1180, "Q", x + 100, 590, x, 540, "Z"], colr, outline="#0c0808", ow=5)
    oval(c, 130, 470, 90, 26, "#1a1416")
    rr(c, 80, 420, 100, 54, 20, "#1a1416")
    rr(c, 800, 470, 260, 430, 20, "#2a1a10")  # mirror
    rr(c, 820, 490, 220, 390, 12, "#93a4b4", a=190)
    line(c, 850, 520, 930, 500, "#ffffff", 8, a=90)
    line(c, 850, 560, 990, 524, "#ffffff", 6, a=60)
    c.drawRect(skia.Rect.MakeLTRB(-PAD, 1570, W + PAD, H + PAD), P("#1a110b"))
    line(c, -PAD, 1570, W + PAD, 1570, "#0c0808", 8)
    for x in (120, 210):
        oval(c, x, 1620, 50, 22, "#0c0808")


def hall_bg(c, warm=1.0, dx=0.0, dy=0.0):
    backdrop(c, "hall", _hall, dx, dy, blur=5)
    tint(c, "#08060c", (1 - warm) * 215)


def man_shot(c, t, s=1.8, cy=820, cx=540, look=(0, 0), mouth="smile", squint=0.0, warm=1.0, glint=0.35, brow=0.0, side=None):
    sx, sy = 7 * noise1(t * 0.3, 11.0), 4 * noise1(t * 0.26, 2.0)
    hall_bg(c, warm, -sx, -sy)
    shadow(c, cx, cy + 300, 420 * s / 1.8, 700 * s / 1.8, 110)
    mo = talk(t)
    chars.LIGHT = 1 if (side or -1) > 0 else -1

    def fig(cv):
        with xf(cv, cx + sx * 0.4, cy + 1.2 * math.sin(t * 1.1), s):
            if mouth == "talk":
                chars.robe_man(cv, look, blink(t, 2.2), brow, "open" if mo > 0.12 else "smile", mo, glint=glint, squint=squint,
                               tilt=1.2 * noise1(t * 0.4, 6.0) + 1.5 * look[0])
            else:
                chars.robe_man(cv, look, blink(t, 2.2), brow, mouth, 0, glint=glint, squint=squint, tilt=1.5 * look[0])

    if side is not None:
        a, b = ("#ffe2b8", "#2a1e28") if side < 0 else ("#2a1e28", "#ffe2b8")
        lm = side_light(("man", side), 250, 830, a, b)
        rim = (12 * (1 if side < 0 else -1), -2, "#5a78b8", 0.5)
    elif warm < 0.5:
        lm = radial_light(("man", "dark"), 540, 250, 2000, "#d0c0b8", "#30262e")
        rim = (10, -4, "#5a78b8", 0.4)
    else:
        lm = radial_light(("man", "warm"), 540, 250, 2000, "#fff4e0", "#8a6858")
        rim = (0, -9, "#ffcf8a", 0.45)
    lit(c, record(fig), lm, rim=rim)
    motes(c, t, 14, seed=3, color="#ffe6b0", a=60 * warm, box=(100, 300, 980, 1300), speed=8)


def _bg_nursery(c):
    vgrad(c, "#111c44", "#070a1a", 200, 1200)
    for i in range(-2, 16):  # wallpaper stars
        for j in range(12):
            x, y = i * 96 + (j % 2) * 48, 60 + j * 96
            circ(c, x, y, 4, "#8fa0e0", a=50)
    rr(c, 620, 330, 330, 300, 8, "#0a1030", outline=OUT, ow=8)
    line(c, 785, 330, 785, 630, OUT, 8)
    line(c, 620, 480, 950, 480, OUT, 6)
    circ(c, 870, 410, 30, "#dfe6ff", a=210)
    glow(c, 870, 410, 150, "#dfe6ff", 70)
    for sgn in (-1, 1):  # curtains
        shape(c, ["M", 785 + sgn * 190, 300, "Q", 785 + sgn * 150, 520, 785 + sgn * 200, 720, "L", 785 + sgn * 250, 720, "L", 785 + sgn * 250, 300, "Z"], "#22306a", outline=OUT, ow=6)
    for i, (x, y, r) in enumerate(((150, 400, 44), (300, 360, 30))):
        with xf(c, x, y, 1.0, 12 * i):
            rr(c, -r, -r * 1.3, r * 2, r * 2.6, 6, ("#2a3a7a", "#5a2a5a")[i], outline=OUT, ow=6)
            circ(c, 0, 0, r * 0.5, ("#ffd23f", "#8fd0ff")[i], a=200)
    c.drawRect(skia.Rect.MakeLTRB(-PAD, 1120, W + PAD, H + PAD), P("#0a0f26"))
    line(c, -PAD, 1120, W + PAD, 1120, OUT, 8)
    oval(c, 560, 1500, 520, 150, "#1a2a66", outline=OUT, ow=6)  # rug
    oval(c, 560, 1500, 400, 104, outline="#3a4c9a", ow=6)
    for k, (x, y, colr) in enumerate(((180, 1420, "#c8262e"), (236, 1444, "#ffd23f"), (150, 1470, "#3d7bff"))):  # blocks
        rr(c, x, y, 56, 56, 8, colr, outline=OUT, ow=5)
    with xf(c, 860, 1560, 1.0):  # toy car
        rr(c, -70, -44, 140, 44, 14, "#c8262e", outline=OUT, ow=5)
        rr(c, -34, -76, 76, 40, 12, "#c8262e", outline=OUT, ow=5)
        for wx in (-40, 42):
            circ(c, wx, 0, 18, "#15161c", outline=OUT, ow=4)


def bg_nursery(c, dx=0.0, dy=0.0, dark=0):
    backdrop(c, "nursery", _bg_nursery, dx, dy)
    tint(c, "#04050c", dark)


def serg_shot(c, t, s=2.3, cy=860, look=(0, 0), mouth="flat", bg="hall", radio=False, brow=0.2, cx=540):
    sx, sy = 7 * noise1(t * 0.3, 14.0), 4 * noise1(t * 0.26, 8.0)
    if bg == "night":
        backdrop(c, "nursery_blur", _bg_nursery, -sx, -sy, blur=8)
        tint(c, "#04050c", 150)
    else:
        hall_bg(c, 0.8, -sx, -sy)
    shadow(c, cx, cy + 300, 420 * s / 1.8, 700 * s / 1.8, 110)
    mo = talk(t)
    chars.LIGHT = -1

    def fig(cv):
        with xf(cv, cx + sx * 0.4, cy + 1.2 * math.sin(t * 1.2), s):
            chars.sergeant(cv, look, blink(t, 0.9), brow, "open" if mouth == "talk" else mouth, mo, radio=radio,
                           tilt=1.2 * noise1(t * 0.42, 1.0) + 1.5 * look[0])

    if bg == "night":
        lm = radial_light(("serg", "night"), 120, 900, 1400, "#ffe2b0", "#262848", mid="#6a6088")
        rim = (10, -4, "#6f8fe0", 0.5)
    else:
        lm = radial_light(("serg", "hall"), 540, 250, 2000, "#fff4e0", "#7a6258")
        rim = (0, -9, "#ffcf8a", 0.4)
    lit(c, record(fig), lm, rim=rim)


# =====================================================================
# City
# =====================================================================
def _bg_city(c):
    vgrad(c, "#1c2450", "#0b0e1c", 0, 1300)
    circ(c, 880, 360, 60, "#e8ecff", a=230)
    glow(c, 880, 360, 300, "#b8c4ff", 90)
    c.drawRect(skia.Rect.MakeLTRB(-PAD, 1300, W + PAD, H + PAD), P("#06070d"))
    rs = random.Random(11)
    for layer_i, (base, colr) in enumerate(((1120, "#151b36"), (1250, "#0c1022"))):
        x = -PAD - 40
        while x < W + PAD:
            w, h = rs.randint(120, 230), rs.randint(260, 620)
            rr(c, x, base - h, w, h + 500, 4, colr)
            for wy in range(int(base - h + 30), base - 20, 46):
                for wx in range(int(x + 18), int(x + w - 30), 40):
                    if rs.random() < 0.22:
                        rr(c, wx, wy, 18, 24, 2, "#ffcf70", a=210 if layer_i else 120)
            x += w + rs.randint(-10, 30)
    glow(c, 540, 1300, 900, "#5a6ab8", 60, ry=260)  # haze over the roofs


def bg_city(c, t=0.0, dx=0.0, dy=0.0):
    backdrop(c, "city", _bg_city, dx, dy)
    for k in range(3):  # drifting fog
        glow(c, ((t * (14 + 5 * k) + k * 420) % 1700) - 300, 1120 + k * 90, 520, "#8f9cd8", 30, ry=110)


def beams(c, t, n=9, y0=1150):
    for k in range(n):
        x = 60 + k * 125 + 30 * math.sin(t * 0.4 + k)
        ang = math.radians(-90 + 34 * math.sin(t * (0.5 + 0.07 * k) + k * 1.9))
        cone(c, x, y0, ang, 560, 0.11, a=110)
        circ(c, x, y0, 7, "#fff6d8")


def crowd(c, t, y=1920, n=7, seed=0):
    """Volunteers with flashlights along the bottom of the frame."""
    for k in range(n):
        x = 70 + k * (W - 140) / (n - 1) + 30 * rnd(k + seed)
        s = 1.25 + 0.35 * rnd01(k * 3 + seed)
        yy = y + 60 * rnd01(k * 5 + seed) + 3 * math.sin(t * 2 + k)
        if k % 2 == 0:
            ang = math.radians(-90 + 26 * math.sin(t * (0.7 + 0.1 * k) + k * 2.3))
            cone(c, x + 50 * s, yy - 250 * s, ang, 760, 0.09, a=90)
            circ(c, x + 50 * s, yy - 250 * s, 9, "#fff6d8")
        with xf(c, x, yy, s):
            chars.bystander(c, k + seed)


def _poster(c):
    rr(c, 14, 20, 692, 832, 20, "#000000", a=110)
    rr(c, 4, 4, 692, 832, 20, "#f3eee2", outline=OUT, ow=8)
    with clip(c, 8, 8, 684, 824, 16):
        c.drawRect(skia.Rect.MakeXYWH(0, 0, 700, 168), P("#d3202b"))
        text(c, "ВНИМАНИЕ!", 350, 64, 44, "#ffffff", "xbold", ls=6)
        text(c, "ПРОПАЛ РЕБЁНОК", 350, 138, 67, "#ffffff", "black")
        c.drawRect(skia.Rect.MakeXYWH(0, 724, 700, 120), P("#14151d"))
        text(c, "ВИДЕЛИ? ЗВОНИТЕ 112", 350, 796, 46, YEL, "black")
        for k in range(5):  # paper creases
            line(c, 0, 250 + k * 110 + 20 * rnd(k), 700, 240 + k * 110 + 20 * rnd(k + 9), "#b9b09c", 2, a=70)
    rr(c, 40, 200, 290, 330, 12, "#9fc4e8", outline=OUT)
    with clip(c, 43, 203, 284, 324, 10):
        grad(c, 43, 203, 284, 324, "#bfe0ff", "#7fa8d8")
        chars.LIGHT = -1
        with xf(c, 185, 372, 1.0):
            chars.misha(c, smile=True)
    text(c, "МИША", 356, 282, 88, "#14151d", "black", "l")
    text(c, "6 ЛЕТ", 358, 356, 62, "#d3202b", "black", "l")
    for i, s in enumerate(("Рост 115 см", "Оранжевая", "куртка")):
        text(c, s, 360, 420 + i * 42, 32, "#3a3a44", "bold", "l")
    text(c, "УШЁЛ С ДЕТСКОЙ ПЛОЩАДКИ", 350, 604, 37, "#14151d", "xbold")
    text(c, "ВЧЕРА В 19:00", 350, 684, 66, "#d3202b", "black")
    for (x, y) in ((40, 34), (668, 34)):  # tape
        with xf(c, x, y, 1.0, -30 if x < 300 else 30):
            rr(c, -44, -16, 88, 32, 3, "#e8e0b0", a=200)


def poster(c, x, y, s=1.0, rot=0.0, a=255):
    img = cached("poster", _poster, 720, 860)
    with xf(c, x, y, s, rot):
        blit(c, img, -350, -420, a=a)


# =====================================================================
# The map
# =====================================================================
HOUSES = [(190 + cx * 175 + 20 * rnd(cx * 7 + ry), 400 + ry * 96 + 10 * rnd(cx + ry * 13)) for ry in range(8) for cx in range(5)]
TARGET = HOUSES[5 * 5 + 3]
_by_d = sorted(range(40), key=lambda i: math.hypot(HOUSES[i][0] - TARGET[0], HOUSES[i][1] - TARGET[1]))
SETS = {40: set(range(40)), 12: set(_by_d[:12]), 3: set(_by_d[:3]), 1: set(_by_d[:1])}
TOWER = (540, 720)


def ring_of(n):
    if n == 40:
        return TOWER[0], TOWER[1], 545
    pts = [HOUSES[i] for i in SETS[n]]
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    return cx, cy, max(math.hypot(p[0] - cx, p[1] - cy) for p in pts) + 78


def _bg_map(c):
    c.drawPaint(P("#0a0f1a"))
    for y in (352, 544, 736, 928, 1120, 1312, 1504, 1696):
        line(c, -400, y, W + 400, y, "#17233b", 26)
        for x in range(-400, W + 400, 70):
            line(c, x, y, x + 30, y, "#24365a", 3)
    for x in (-250, -75, 100, 277, 452, 627, 802, 980, 1155, 1330):
        line(c, x, -200, x, H + 200, "#17233b", 22)
    for y in range(1180, H + 200, 96):
        for x in range(-300, W + 300, 175):
            rr(c, x, y, 110, 54, 8, "#111a2c")
    for y in range(-200, 330, 96):
        for x in range(-300, W + 300, 175):
            rr(c, x, y, 110, 54, 8, "#111a2c")
    shape(c, "M -400 1420 C 100 1380 400 1560 700 1500 C 1000 1440 1300 1560 1500 1480 L 1500 1640 C 1200 1700 900 1640 700 1660 C 500 1680 200 1560 -400 1600 Z", "#0e2440")  # river
    oval(c, 150, 1300, 170, 100, "#10281f")  # park


def map_shot(c, t, stages, car=True, count_from=None):
    """stages = [(time, n_houses)], the search ring shrinks at each time."""
    cur, prev, tsw = stages[0][1], stages[0][1], -9
    for ts, n in stages:
        if t >= ts:
            prev, cur, tsw = cur, n, ts
    k = ss(t, tsw, tsw + 0.45)
    (x0, y0, r0), (x1, y1, r1) = ring_of(prev), ring_of(cur)
    cx, cy, r = lerp(x0, x1, k), lerp(y0, y1, k), lerp(r0, r1, k)
    zk = 1 - r / 545
    c.save()
    c.translate(540, 740)
    c.scale(1 + 0.9 * zk, 1 + 0.9 * zk)
    c.translate(-lerp(540, cx, zk), -lerp(740, cy, zk))
    img = cached("bg_map", lambda cv: (cv.translate(400, 200), _bg_map(cv)), W + 800, H + 400)
    c.drawImage(img, -400, -200, LIN)
    for i, (hx, hy) in enumerate(HOUSES):
        was, now = i in SETS[prev], i in SETS[cur]
        v = (1.0 if now else (1 - k if was else 0.0))
        rr(c, hx - 51, hy - 24, 110, 60, 10, "#05070c", a=150)
        rr(c, hx - 55, hy - 30, 110, 60, 10, mixc("#22304e", "#ffc83d", v), outline=OUT, ow=5)
        if v > 0.5:
            for wx in (-30, 0, 30):
                rr(c, hx + wx - 8, hy - 9, 16, 18, 3, "#fff3c8")
    glow(c, cx, cy, r * 1.25, YEL, 40)
    sweep = math.radians(t * 80)  # radar sweep from the tower
    line(c, cx, cy, cx + r * math.cos(sweep), cy + r * math.sin(sweep), YEL, 4, a=110)
    c.drawCircle(cx, cy, r, S(YEL, 9, 255, PathEffect=skia.DashPathEffect.Make([34, 20], t * 40)))
    c.drawCircle(cx, cy, r + 18 + 14 * pulse(t, 1.1), S(YEL, 4, 90))
    with xf(c, TOWER[0], TOWER[1], 1.0):
        for k2 in range(3):
            rad = 34 + ((t * 0.6 + k2 / 3) % 1.0) * 80
            c.drawCircle(0, -50, rad, S(CYAN, 5, 200 * (1 - (rad - 34) / 80)))
        shape(c, "M -26 34 L 0 -52 L 26 34 M -17 4 L 17 4 M -22 22 L 22 22", outline=OUT, ow=14)
        shape(c, "M -26 34 L 0 -52 L 26 34 M -17 4 L 17 4 M -22 22 L 22 22", outline=CYAN, ow=7)
        circ(c, 0, -52, 10, CYAN, outline=OUT, ow=5)
    if car:  # patrol circling the block
        ang = t * 1.5
        px, py = cx + (r + 4) * math.cos(ang) * 0.86, cy + (r + 4) * math.sin(ang) * 0.86
        fl = (t * 3.5) % 1.0 < 0.5
        glow(c, px, py, 170, "#ff3b30" if fl else "#3d7bff", 190)
        rr(c, px - 26, py - 15, 52, 30, 9, "#f2f4f8", outline=OUT, ow=5)
        rr(c, px - 9, py - 15, 18, 30, 3, "#ff3b30" if fl else "#3d7bff")
    c.restore()
    if count_from is not None and t >= count_from:
        us = t - max(tsw, count_from)
        with xf(c, 216, 400, pop(us, 0.2)):
            rr(c, -144, -78, 300, 172, 24, "#000000", a=110)
            rr(c, -150, -86, 300, 172, 24, INK, a=240, outline=YEL, ow=6)
            text(c, "ДОМОВ", 0, -40, 32, YEL, "mono", ls=4)
            text(c, str(cur), 0, 62, 104, "#ffffff", "black")


# =====================================================================
# Street, building, stairs, doors
# =====================================================================
def _bg_street(c):
    vgrad(c, "#131a3a", "#0a0d1c", 0, 1100)
    rs = random.Random(21)
    x = -PAD - 60
    while x < W + PAD:
        w, h = rs.randint(230, 330), rs.randint(520, 760)
        rr(c, x, 1010 - h, w, h, 4, "#161c36", outline="#0b0e1c", ow=6)
        for wy in range(int(1010 - h + 40), 960, 78):
            for wx in range(int(x + 26), int(x + w - 50), 66):
                rr(c, wx, wy, 34, 46, 3, "#ffd27a" if rs.random() < 0.16 else "#0d1124")
        x += w + 8
    c.drawRect(skia.Rect.MakeLTRB(-PAD, 1010, W + PAD, H + PAD), P("#0c0f19"))
    line(c, -PAD, 1010, W + PAD, 1010, "#232a44", 8)
    rr(c, -PAD, 1010, W + 2 * PAD, 70, 0, "#141826")  # pavement
    for x in range(-PAD, W + PAD, 220):  # lane marks
        rr(c, x, 1400, 130, 14, 4, "#3a4160")
    for (x, y, rx) in ((260, 1560, 240), (820, 1700, 300)):  # puddles
        oval(c, x, y, rx, 34, "#1a2444", a=200)
    for x in (120, 930):  # street lamps
        line(c, x, 1040, x, 520, "#0b0e1c", 14)
        line(c, x, 520, x + (60 if x < 500 else -60), 520, "#0b0e1c", 12)
        glow(c, x + (60 if x < 500 else -60), 540, 260, "#ffe6a0", 150)


def _facade(c):
    c.drawPaint(P("#151a2e"))
    for row in range(-1, 8):
        line(c, -PAD, 250 + row * 250, W + PAD, 250 + row * 250, "#0f1324", 10)
        for cl in range(-1, 6):  # brick hints
            rr(c, 20 + cl * 250, 262 + row * 250, 30, 12, 2, "#1b2138")
    rs = random.Random(8)
    for row in range(7):
        for cl in range(4):
            x, y = 70 + cl * 250, 300 + row * 250
            if (row, cl) == (2, 2):
                continue
            on = rs.random() < 0.12
            rr(c, x, y, 190, 170, 6, "#ffcf78" if on else "#0a0d1a", outline=OUT, ow=8)
            line(c, x + 95, y, x + 95, y + 170, OUT, 6)
            rr(c, x - 8, y + 170, 206, 14, 4, "#22294a")
            if not on:
                line(c, x + 20, y + 30, x + 60, y + 14, "#2a3560", 5, a=140)


def _bg_tower(c):
    vgrad(c, "#161d40", "#070912", 0, H)
    for k in range(40):
        circ(c, (k * 97) % W, 80 + (k * 53) % 420, 2, "#ffffff", a=90)
    rr(c, 250, 330, 580, 1700, 6, "#1a2038", outline=OUT, ow=8)
    rr(c, 250, 330, 50, 1700, 0, "#000000", a=60)
    rs = random.Random(16)
    for fl in range(16):
        y = 350 + fl * 74
        line(c, 250, y + 70, 830, y + 70, "#0f1326", 5)
        for k in range(6):
            rr(c, 282 + k * 90, y + 12, 58, 46, 3, "#ffd27a" if rs.random() < 0.13 else "#0a0d1c")
    for x in (40, 950):  # neighbours
        rr(c, x - 120, 900, 230, 1100, 4, "#0e1226")
    c.drawRect(skia.Rect.MakeLTRB(0, 1540, W, H), P("#090b12"))
    for (x, r) in ((120, 130), (980, 150)):  # trees
        circ(c, x, 1500, r, "#070910")
        rr(c, x - 10, 1500, 20, 160, 4, "#070910")


def _bg_lift(c):
    vgrad(c, "#4a5164", "#1b1f2a", 0, H)
    for x in (120, 960):
        line(c, x, 0, x, H, "#20242f", 10)
    line(c, 540, 470, 540, H, "#2a2f3c", 8)
    for x in (200, 880):  # brushed-metal sheen
        rr(c, x - 30, 0, 60, H, 0, "#ffffff", a=14)
    rr(c, 60, 1010, 960, 26, 12, "#8d94a6", outline=OUT, ow=6)
    grad(c, 0, 0, W, 520, "#0a0c12", "#0a0c12", 170, 0)
    rr(c, 880, 620, 120, 300, 12, "#2a2f3c", outline=OUT, ow=6)  # button panel
    for k in range(8):
        circ(c, 912 + (k % 2) * 56, 660 + (k // 2) * 62, 16, "#8d94a6", outline=OUT, ow=4)


def _bg_corridor(c):
    vgrad(c, "#3d3948", "#22202a", 0, 1060)
    c.drawRect(skia.Rect.MakeLTRB(0, 1060, W, H), P("#131218"))
    for k in range(-6, 14):  # floor tiles in perspective
        line(c, 540 + (k - 4) * 60, 1060, 540 + (k - 4) * 330, H, "#1d1b24", 5)
    for y in (1120, 1220, 1380, 1620):
        line(c, 0, y, W, y, "#1d1b24", 5)
    line(c, 0, 1060, W, 1060, OUT, 8)
    glow(c, 540, 330, 640, "#ffe8b0", 100)
    rr(c, 440, 318, 200, 30, 12, "#fff3c8", outline=OUT, ow=6)
    for i in range(4):
        x = 52 + i * 250
        rr(c, x - 12, 488, 250 - 26, 580, 6, "#1a1820", outline=OUT, ow=6)
        rr(c, x, 500, 200, 560, 4, ("#4a3327", "#3c4438", "#4a2626", "#39384a")[i], outline=OUT, ow=7)
        rr(c, x + 24, 530, 152, 200, 4, outline=OUT, ow=4, oa=120)
        rr(c, x + 24, 770, 152, 250, 4, outline=OUT, ow=4, oa=120)
        circ(c, x + 172, 790, 10, "#c9a24a", outline=OUT, ow=4)
        circ(c, x + 100, 640, 8, "#15141a")  # peephole
        rr(c, x + 60, 440, 80, 44, 8, "#c9a24a", outline=OUT, ow=5)
        text(c, str(41 + i), x + 100, 474, 32, INK, "black")
        rr(c, x + 30, 1066, 140, 26, 6, "#2a2630")  # doormat


def led(c, x, y, w, h, s, colr="#ffb030", size=None, arrow=True):
    rr(c, x, y, w, h, 18, "#07080b", outline=OUT, ow=8)
    rr(c, x + 10, y + 10, w - 20, h - 20, 12, outline="#2a2f3c", ow=4)
    size = size or h * 0.72
    glow(c, x + w / 2, y + h / 2, h * 0.9, colr, 70)
    text(c, s, x + w / 2 + (size * 0.22 if arrow else 0), y + h / 2 + size * 0.36, size, colr, "mono")
    if arrow:
        ax, ay = x + w / 2 - tw(s, size, "mono") / 2 - size * 0.12, y + h / 2
        poly(c, [(ax - size * 0.2, ay + size * 0.2), (ax, ay - size * 0.22), (ax + size * 0.2, ay + size * 0.2)], colr)


def back_figure(c, t, who="serg", x=540, y=1780, s=1.7, rimc="#ffe8b0", light=None):
    """Somebody seen from behind at the bottom of the frame (we look over their shoulder)."""
    sx = 5 * noise1(t * 0.4, 6.6)

    def fig(cv):
        with xf(cv, x + sx, y + 2 * math.sin(t * 1.3), s):
            (chars.sergeant_back if who == "serg" else chars.boy_back)(cv)

    lm = light or radial_light(("back", who, round(x / 40), round(y / 40)), x, y - 560, 1100, "#d8d2dc", "#2c2a36")
    lit(c, record(fig), lm, rim=(0, -12, rimc, 0.8))


# ---------- inside the storage room, looking at the door ----------
def _door_dark(c):
    c.drawPaint(P("#030407"))
    rs = random.Random(9)
    for side in (0, 1):  # shelves either side
        for y in (520, 820, 1120):
            x0 = 0 if side == 0 else 860
            rr(c, x0, y, 220, 18, 4, "#0b0d14")
            x = x0 + 10
            while x < x0 + 190:
                w, h = rs.randint(50, 90), rs.randint(70, 170)
                rr(c, x, y - h, w, h, 6, "#090b11", outline="#05060a", ow=3)
                x += w + 10
    rr(c, 250, 330, 580, 690, 4, "#08090d", outline="#14161d", ow=8)
    rr(c, 300, 390, 480, 250, 4, outline="#0e1016", ow=6)
    rr(c, 300, 690, 480, 280, 4, outline="#0e1016", ow=6)
    circ(c, 780, 700, 16, "#14161d")


def _door_light(c):
    for x in (250, 830):
        line(c, x, 336, x, 1010, "#ffd890", 3, a=90)
    sh = skia.GradientShader.MakeLinear([(0, 1024), (0, 1620)], [col("#ffd890", 150), col("#ffd890", 0)])
    c.drawPath(mkpath("M 250 1024 L 830 1024 L 1090 1620 L -10 1620 Z"), skia.Paint(Shader=sh, AntiAlias=True))
    glow(c, 540, 1020, 520, "#ffd890", 90)
    rr(c, 250, 1008, 580, 18, 6, "#fff0c0")


def door_inside(c, t, light=1.0, feet=(), boy=True):
    blit(c, cached("door_dark", _door_dark))
    if light > 0.01:
        blit(c, cached("door_light", _door_light), a=255 * light)
        for fx in feet:
            rr(c, fx - 48, 1004, 96, 26, 4, "#030407", a=255 * light)
            k = (fx - 540) * 0.55
            shape(c, ["M", fx - 48, 1024, "L", fx + 48, 1024, "L", fx + 110 + k, 1620, "L", fx - 110 + k, 1620, "Z"], "#030407", a=215 * light)
        motes(c, t, 14, seed=2, color="#ffe6b0", a=70 * light, box=(200, 1030, 880, 1500), speed=6)
    if boy:
        lm = radial_light(("boyback", round(light * 4)), 540, 1020, 1200, mixc("#22242e", "#e8d8b8", light), "#14151c")
        back_figure(c, t, "boy", 540, 1740, 1.7, mixc("#20222c", "#ffd890", light), lm)


def stairs_view(c, t, cx=540, cy=820, speed=1.5, tone="#1a2236", g=1.0):
    """Endless flight of stairs scrolling up while the sergeant walks down."""
    c.drawPaint(P(tone))
    rr(c, cx + 150 * g, 340, 190 * g, 300 * g, 6, "#0c1226", outline=OUT, ow=6)  # landing window
    line(c, cx + 245 * g, 340, cx + 245 * g, 340 + 300 * g, OUT, 5)
    line(c, cx + 150 * g, 340 + 150 * g, cx + 340 * g, 340 + 150 * g, OUT, 5)
    glow(c, cx + 245 * g, 340 + 160 * g, 420 * g, "#5a78d8", 80)
    sw, sh_ = 150 * g, 100 * g
    ph = (t * speed) % 1.0
    ox, oy = cx - 60 * g - ph * sw, cy + 250 * g - ph * sh_
    p = skia.Path()
    p.moveTo(-200, H + 200)
    for k in range(-8, 12):
        x, y = ox + k * sw, oy + k * sh_
        p.lineTo(x, y)
        p.lineTo(x + sw, y)
    p.lineTo(W + 600, H + 400)
    p.close()
    c.drawPath(p, P("#0c101c"))
    c.drawPath(p, S(OUT, 8))
    for k in range(-8, 12):
        x, y = ox + k * sw, oy + k * sh_
        line(c, x + 6, y + 6, x + sw - 6, y + 6, "#232b42", 5)  # tread highlight
        line(c, x + sw / 2, y, x + sw / 2, y - 260 * g, "#2a3450", 8 * g)
    line(c, ox - 8 * sw + sw / 2, oy - 8 * sh_ - 260 * g, ox + 12 * sw + sw / 2, oy + 12 * sh_ - 260 * g, "#3a4668", 16 * g)
    bob = 14 * g * abs(math.sin(math.pi * t * speed))
    chars.LIGHT = 1

    def fig(cv):
        with xf(cv, cx, cy - 160 * g + bob, 0.72 * g):
            sw2 = math.sin(math.pi * t * speed)
            for sgn in (-1, 1):
                rr(cv, sgn * 52 - 46, 500, 92, 270 + sgn * sw2 * 36, 26, "#141c30", outline=OUT, ow=8)
                rr(cv, sgn * 52 - 52, 750 + sgn * sw2 * 36, 118, 44, 16, "#0a0a0e", outline=OUT, ow=8)
            cv.save()
            cv.clipRect(skia.Rect.MakeLTRB(-400, -400, 400, 560))
            chars.sergeant(cv, look=(0.5, 0.6), radio=True)
            cv.restore()

    lm = radial_light(("stairs", round(cx / 40), g), cx + 245 * g, 480, 1500 * g, "#e8eeff", "#39415e")
    lit(c, record(fig), lm, rim=(10, -6, "#7f9cf0", 0.6))


def nightstand(c, t):
    """Nightstand with a star night-light and a charger whose plug is lying free."""
    rr(c, -150, 0, 300, 300, 10, "#3a2a22", outline=OUT, ow=7)
    rr(c, -150, 0, 60, 300, 10, "#000000", a=50)
    rr(c, -126, 36, 252, 96, 6, outline=OUT, ow=5, oa=160)
    rr(c, -126, 166, 252, 96, 6, outline=OUT, ow=5, oa=160)
    circ(c, 0, 84, 11, "#c9a24a", outline=OUT, ow=4)
    circ(c, 0, 214, 11, "#c9a24a", outline=OUT, ow=4)
    rr(c, -170, -22, 340, 30, 8, "#4a362b", outline=OUT, ow=7)
    lit_ = 0.9 + 0.1 * math.sin(t * 2.1)
    glow(c, -70, -110, 430, "#ffcf80", 200 * lit_)
    rr(c, -98, -40, 56, 20, 6, "#c9c2b0", outline=OUT, ow=5)
    with xf(c, -70, -112, 1.0, 8):
        pts = []
        for k in range(10):
            a = math.radians(-90 + k * 36)
            r = 70 if k % 2 == 0 else 32
            pts.append((r * math.cos(a), r * math.sin(a)))
        poly(c, pts, "#ffe9a8", outline=OUT, ow=6)
        circ(c, -10, -6, 16, "#ffffff", a=120)
    # wall socket, cable, empty plug end
    rr(c, 196, -250, 70, 70, 12, "#d8d2c4", outline=OUT, ow=6)
    rr(c, 212, -236, 38, 44, 6, "#f4f1e8", outline=OUT, ow=5)
    shape(c, "M 232 -192 C 240 -80 150 -70 110 -40 C 80 -18 40 -36 62 -30", outline=OUT, ow=11)
    shape(c, "M 232 -192 C 240 -80 150 -70 110 -40 C 80 -18 40 -36 62 -30", outline="#e8e4da", ow=5)
    rr(c, 42, -40, 26, 16, 4, "#e8e4da", outline=OUT, ow=4)


def bed(c, t):
    rr(c, 0, -210, 60, 420, 18, "#3a2a22", outline=OUT, ow=7)
    rr(c, 30, 20, 720, 150, 16, "#d8dcea", outline=OUT, ow=7)
    rr(c, 60, -70, 250, 120, 50, "#f1f3fa", outline=OUT, ow=7)
    chars.LIGHT = -1
    with xf(c, 196, -66, 0.62, -90):
        chars.son(c)
    br = 5 * math.sin(t * 5.2)  # breathing too fast for someone asleep
    shape(c, ["M", 300, -6, "Q", 500, -96 - br, 760, -30, "L", 770, 180, "L", 290, 180, "Z"], "#2f4aa0", outline=OUT, ow=7)
    shape(c, ["M", 330, 40, "Q", 520, -30 - br, 740, 30], outline="#22387c", ow=6)
    for k in range(7):
        circ(c, 350 + k * 60, 70 + 34 * rnd(k), 9, "#ffd23f")
    rr(c, 30, 170, 40, 60, 6, "#3a2a22", outline=OUT, ow=6)
    rr(c, 700, 170, 40, 60, 6, "#3a2a22", outline=OUT, ow=6)
