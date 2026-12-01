"""Shared scene helpers + shots for parts 1–5 (hook → forty houses)."""
import math
import os
import random

import numpy as np
import skia

import chars
from gfx import *
from timeline import TL, FPS, BEEP_LEN

at, end = TL.at, TL.end
ENV = np.load(os.path.join(ROOT, "build", "env.npy"))
RED, YEL, GRN, CYAN, INK = "#ff3b3b", "#ffd23f", "#3ddc84", "#4fd0ff", "#0b0e17"
PLUS = skia.BlendMode.kPlus

SHOTS = []


def shot(t0, zoom=(1.0, 1.045)):
    def deco(fn):
        SHOTS.append({"t0": t0, "fn": fn, "zoom": zoom})
        return fn
    return deco


def talk(t):
    i = int(t * FPS)
    if i >= len(ENV):
        return 0.0
    return float(clamp(0.55 * ENV[i] + 0.45 * ENV[max(i - 1, 0)]))


def blink(t, seed=0.0):
    ph = (t + seed) % 3.6
    return clamp(1 - abs(ph - 0.1) / 0.09)


def rnd(i):
    x = math.sin(i * 12.9898) * 43758.5453
    return (x - math.floor(x)) * 2 - 1


# ---------- the phone line, as one consistent signal ----------
B_ALL = sorted(x for v in TL.beeps.values() for x in v)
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


def line_amp(x):
    for b in B_ALL:
        if b <= x < b + BEEP_LEN:
            return 1.0
    a = 0.025
    if T_BR0 < x < T_BR0E or T_BR1 < x < T_BR1E:
        a += 0.2 * math.sin(math.pi * ((x / 0.78) % 1.0)) ** 2
    if T_GASP < x < T_GASP + 0.7:
        a += 0.55 * (x - T_GASP) / 0.7
    if T_BUSY <= x < T_DEAD and (x - T_BUSY) % 0.7 < 0.35:
        a = 0.6
    if x >= T_DEAD:
        a = 0.0
    return a


def wave(c, x, y, w, h, t, color=CYAN, window=3.0, n=150, lw=5, a=255):
    step = window / n
    base = math.floor(t / step)
    p = skia.Path()
    for i in range(n + 1):
        k = base - (n - i)
        yy = y + h / 2 * line_amp(k * step) * rnd(k)
        (p.moveTo if i == 0 else p.lineTo)(x + w * i / n, yy)
    c.drawPath(p, S(color, lw + 8, a * 0.18))
    c.drawPath(p, S(color, lw, a))


def call_seconds(t):
    """Seconds shown on the call timer (dramatic time: it stalls at 0:29 while Marina hesitates)."""
    if t < T28:
        return lerp(0, 28, clamp((t - T_LABEL) / (T28 - T_LABEL)))
    if t < T29:
        return 28
    if t < T_CALL:
        return 29
    return 30 + (min(t, T_ENDED) - T_CALL)


def mmss(s):
    s = int(s)
    return f"{s // 60:02d}:{s % 60:02d}"


# ---------- reusable UI ----------
def plate(c, s, x, y, size=54, fg="#ffffff", bg=INK, face="black", pad=26, r=14, a=255, outline=None, ow=5, ls=0.0, align="c"):
    """Label box centred on (x, y)."""
    w = tw(s, size, face, ls) + pad * 2
    h = size * 1.42
    x0 = x - w / 2 if align == "c" else x
    rr(c, x0, y - h / 2, w, h, r, bg, a=a, outline=outline, ow=ow, oa=a)
    text(c, s, x0 + pad, y + size * 0.36, size, fg, face, "l", a=a, ls=ls)
    return w


def stamp(c, s, x, y, u, color=RED, rot=-8, size=120):
    """Slammed-on verdict stamp; u = seconds since it landed."""
    if u < 0:
        return
    k = clamp(u / 0.13)
    sc = lerp(2.3, 1.0, 1 - (1 - k) ** 3) * (1 + 0.04 * math.exp(-max(u - 0.13, 0) / 0.08) * (u > 0.13))
    with xf(c, x, y, sc, rot):
        w = tw(s, size, "black") + size * 0.7
        h = size * 1.45
        rr(c, -w / 2 + 6, -h / 2 + 10, w, h, 22, "#000000", a=110 * k)
        rr(c, -w / 2, -h / 2, w, h, 22, color, a=255 * k, outline=OUT, ow=8, oa=255 * k)
        rr(c, -w / 2 + 12, -h / 2 + 12, w - 24, h - 24, 14, outline="#ffffff", ow=5, oa=235 * k)
        text(c, s, 0, size * 0.36, size, "#ffffff", "black", a=255 * k)


def panel(c, x, y, w, h, title=None, accent=CYAN, a=235):
    rr(c, x, y, w, h, 26, "#0c1424", a=a, outline=accent, ow=4, oa=150)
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


# ---------- cached backgrounds ----------
def _bg_ops(c):
    grad(c, 0, 0, W, H, "#101a30", "#06080f")
    blur = skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)
    for x, y, w, h, colr, al in ((40, 430, 300, 210, "#2f6fd8", 120), (760, 380, 300, 230, "#2a8fb8", 110),
                                 (-60, 760, 250, 190, "#2a54a8", 90), (880, 730, 260, 200, "#b8482a", 60),
                                 (330, 300, 200, 120, "#3a66c8", 60), (600, 250, 180, 110, "#2f9fb0", 50)):
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 18, 18), P(colr, al, MaskFilter=blur))
    grad(c, 0, 1340, W, 580, "#0b1120", "#05070c")
    line(c, 0, 1340, W, 1340, "#2b4a80", 4, a=120)
    glow(c, 540, 1500, 700, "#2f6fd8", 60)


def bg_ops(c, a=255):
    blit(c, cached("bg_ops", _bg_ops), a=a)


def _bg_store(c):
    c.drawPaint(P("#05060a"))
    for y in (470, 880, 1320):
        rr(c, -20, y, W + 40, 22, 4, "#0c0f17")
    rs = random.Random(5)
    for y in (470, 880, 1320):
        x = 30
        while x < W - 60:
            w, h = rs.randint(90, 200), rs.randint(90, 240)
            rr(c, x, y - h, w, h, 8, mixc("#0a0c13", "#121724", rs.random()), outline="#07080c", ow=4)
            x += w + rs.randint(14, 60)
    line(c, 930, 300, 880, 1700, "#0f131c", 14)


def bg_store(c):
    blit(c, cached("bg_store", _bg_store))


def _poster(c):
    rr(c, 4, 4, 692, 832, 20, "#f3eee2", outline=OUT, ow=8)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(8, 8, 684, 824), 16, 16), True)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, 700, 168), P("#d3202b"))
    text(c, "ВНИМАНИЕ!", 350, 64, 44, "#ffffff", "xbold", ls=6)
    text(c, "ПРОПАЛ РЕБЁНОК", 350, 138, 67, "#ffffff", "black")
    c.drawRect(skia.Rect.MakeXYWH(0, 724, 700, 120), P("#14151d"))
    text(c, "ВИДЕЛИ? ЗВОНИТЕ 112", 350, 796, 46, YEL, "black")
    c.restore()
    rr(c, 40, 200, 290, 330, 12, "#9fc4e8", outline=OUT)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(43, 203, 284, 324), 10, 10), True)
    with xf(c, 185, 372, 1.0):
        chars.misha(c, smile=True)
    c.restore()
    text(c, "МИША", 356, 282, 88, "#14151d", "black", "l")
    text(c, "6 ЛЕТ", 358, 356, 62, "#d3202b", "black", "l")
    for i, s in enumerate(("Рост 115 см", "Оранжевая", "куртка")):
        text(c, s, 360, 420 + i * 42, 32, "#3a3a44", "bold", "l")
    text(c, "УШЁЛ С ДЕТСКОЙ ПЛОЩАДКИ", 350, 604, 37, "#14151d", "xbold")
    text(c, "ВЧЕРА В 19:00", 350, 684, 66, "#d3202b", "black")


def poster(c, x, y, s=1.0, rot=0.0, a=255):
    img = cached("poster", _poster, 700, 840)
    with xf(c, x, y, s, rot):
        blit(c, img, -350, -420, a=a)


def _bg_city(c):
    grad(c, 0, 0, W, 1300, "#1a2145", "#0b0e1c")
    grad(c, 0, 1300, W, 620, "#080a12", "#040509")
    rs = random.Random(11)
    for layer_i, (base, colr) in enumerate(((1120, "#141a33"), (1240, "#0c1022"))):
        x = -40
        while x < W:
            w, h = rs.randint(120, 230), rs.randint(260, 620)
            rr(c, x, base - h, w, h + 400, 4, colr)
            for wy in range(int(base - h + 30), base - 20, 46):
                for wx in range(int(x + 18), int(x + w - 30), 40):
                    if rs.random() < 0.22:
                        rr(c, wx, wy, 18, 24, 2, "#ffcf70", a=200 if layer_i else 120)
            x += w + rs.randint(-10, 30)


def bg_city(c):
    blit(c, cached("bg_city", _bg_city))


def beams(c, t, n=9, y0=1150):
    for k in range(n):
        x = 60 + k * 125 + 30 * math.sin(t * 0.4 + k)
        ang = math.radians(-90 + 34 * math.sin(t * (0.5 + 0.07 * k) + k * 1.9))
        L = 520
        p = skia.Path()
        p.moveTo(x, y0)
        p.lineTo(x + L * math.cos(ang - 0.11), y0 + L * math.sin(ang - 0.11))
        p.lineTo(x + L * math.cos(ang + 0.11), y0 + L * math.sin(ang + 0.11))
        p.close()
        sh = skia.GradientShader.MakeRadial((x, y0), L, [col("#fff2c0", 105), col("#fff2c0", 0)])
        c.drawPath(p, skia.Paint(Shader=sh, AntiAlias=True))
        circ(c, x, y0, 7, "#fff6d8")


# ---------- reusable character set-ups ----------
def marina_shot(c, t, s=2.0, cy=760, cx=540, look=(0, 0.1), brow=0.0, wide=0.0, mouth="talk", dim=255):
    bg_ops(c)
    glow(c, cx, cy, 380 * s, "#2f6fd8", 55)
    mo = talk(t)
    with xf(c, cx, cy + 1.5 * math.sin(t * 1.3), s):
        if mouth == "talk":
            chars.marina(c, look, blink(t, 1.3), brow, "open", mo, wide)
        else:
            chars.marina(c, look, blink(t, 1.3), brow, mouth, 1.0, wide)


def boy_shot(c, t, s=1.8, cy=640, look=(0, 0.45), wide=0.7, beeps=(), cover=0.0, light=1.0, brow=-0.7, mouth="wavy", cx=540, extra=None):
    bg_store(c)
    since = min([t - b for b in beeps if t >= b], default=9.0)
    flash = math.exp(-since / 0.22)
    L = light * (0.82 + 0.18 * flash + 0.02 * math.sin(t * 7)) * (1 - 0.85 * cover)
    px, py = cx, cy + s * 250
    with layer(c):
        with xf(c, cx, cy, s):
            chars.misha(c, look=look, blink=blink(t, 0.4) if wide < 0.95 else 0, brow=brow, mouth=mouth, wide=wide)
            if extra:
                extra()
        sh = skia.GradientShader.MakeRadial((px, py - s * 60), 760 * (0.6 + 0.4 * L),
                                            [col(mixc("#161c24", "#f4fff2", L)), col(mixc("#12161c", "#c2e6cc", L)), col("#0c0f16")], [0.0, 0.62, 1.0])
        c.drawPaint(skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kModulate))
    for sgn in (-1, 1):  # hands around the phone
        rr(c, px + sgn * s * 62 - s * 26, py - s * 30, s * 52, s * 150, s * 24, mixc("#1a2420", "#c9dcc0", L * 0.75), outline=OUT)
    with xf(c, px, py, s * 0.62):
        chars.phone(c, lit=L, pressed=4 if since < 0.2 else None, screen_text="112")
    glow(c, px, py - s * 80, 430, "#9dffb4", 80 * L, PLUS)
    if since < 0.6:
        for k in range(2):
            r = 60 + (since + k * 0.12) * 520
            c.drawCircle(px, py, r, S("#bdf7c6", 6, 200 * (1 - since / 0.6)))
    return flash


# =====================================================================
# 1. HOOK
# =====================================================================
@shot(0.0, zoom=(1.0, 1.06))
def s_alert(c, t, u, d):
    bg_city(c)
    beams(c, t)
    glow(c, 540, 660, 760, RED, 60 + 50 * pulse(t, 0.9), PLUS)
    k = pop(u, 0.3)
    poster(c, 540, 690 + (1 - k) * 60, 1.0 * (0.85 + 0.15 * k), -2.5 + 0.6 * math.sin(t * 0.8), a=255 * clamp(u / 0.12))
    with xf(c, 540, 690, 1.0, -2.5):
        rr(c, -354, -424, 708, 848, 22, outline=RED, ow=10, oa=255 * pulse(t, 0.9) * clamp(u / 0.3))


@shot(T_CONSOLE, zoom=(1.07, 1.0))
def s_ring(c, t, u, d):
    c.drawPaint(P("#070a12"))
    on = (u * 3.2) % 1.0 < 0.5
    glow(c, 540, 700, 900, RED, 80 if on else 25, PLUS)
    panel(c, 90, 340, 900, 720, "ЛИНИЯ 07 · ВХОДЯЩИЙ", RED if on else "#7a2a2a")
    for k in range(3):
        r = 120 + ((u * 0.9 + k / 3) % 1.0) * 190
        c.drawCircle(540, 650, r, S(RED, 8, 190 * (1 - (r - 120) / 190)))
    circ(c, 540, 650, 118, RED if on else "#7a1c1c", outline=OUT, ow=8)
    text(c, "112", 540, 690, 110, "#ffffff", "black")
    text(c, "НОМЕР НЕ ОПРЕДЕЛЁН", 540, 900, 46, "#dfe7f5", "mono", ls=2)
    wave(c, 150, 990, 780, 90, t, RED)
    for k in range(6):
        rr(c, 150 + k * 136, 1090, 100, 22, 8, RED if (k == 2 and on) else "#1c2740")


@shot(T_LABEL, zoom=(1.0, 1.05))
def s_marina_intro(c, t, u, d):
    marina_shot(c, t, 1.9, 830, look=(-0.35, 0.45), brow=-0.3, mouth="flat")
    glow(c, 300, 1100, 520, RED, 40 * pulse(t, 0.8), PLUS)


# =====================================================================
# 2. THIRTY SECONDS
# =====================================================================
def card_row(c, y, k, v, vc, a):
    text(c, k, 150, y, 34, "#7f93b8", "mono", "l", a=a, ls=2)
    text(c, v, 150, y + 74, 62, vc, "black", "l", a=a)
    line(c, 150, y + 104, 930, y + 104, "#22335a", 3, a=a)


@shot(at("n02"), zoom=(1.0, 1.05))
def s_caller(c, t, u, d):
    c.drawPaint(P("#070a12"))
    glow(c, 540, 700, 900, "#2f6fd8", 50)
    panel(c, 90, 350, 900, 730, "КАРТОЧКА ВЫЗОВА")
    rows = (("НОМЕР", "НЕ ОПРЕДЕЛЁН", "#ffffff", at("n02", "номера")), ("ИМЯ", "— — —", "#ffffff", at("n02", "имени")),
            ("SIM-КАРТА", "ОТСУТСТВУЕТ", RED, at("n02", "в")))
    for i, (k, v, vc, t0) in enumerate(rows):
        a = 255 * ss(t, t0 - 0.1, t0 + 0.12)
        card_row(c, 510 + i * 190, k, v, vc, a)
    us = t - at("n02", "нет")
    if us > 0:  # crossed-out SIM
        with xf(c, 820, 900, pop(us)):
            shape(c, "M -52 -70 L 22 -70 L 52 -40 L 52 70 L -52 70 Z", "#d9b34a", outline=OUT)
            rr(c, -28, -14, 56, 56, 8, "#b08a2c", outline=OUT, ow=4)
            line(c, -72, -90, 72, 90, RED, 16)


@shot(at("n02", "сбросишь"), zoom=(1.0, 1.05))
def s_nocallback(c, t, u, d):
    c.drawPaint(P("#070a12"))
    glow(c, 540, 700, 900, "#2f6fd8", 45)
    panel(c, 90, 350, 900, 730, "ДЕЙСТВИЯ")
    rr(c, 150, 480, 780, 190, 30, "#c8262e", outline=OUT, ow=8)
    text(c, "СБРОС", 540, 610, 92, "#ffffff", "black")
    x = ss(t, at("n02", "не"), at("n02", "не") + 0.2)
    rr(c, 150, 740, 780, 190, 30, mixc("#1f6b46", "#232a3a", x), outline=OUT, ow=8)
    text(c, "ПЕРЕЗВОНИТЬ", 540, 868, 78, mixc("#ffffff", "#5c6680", x), "black")
    if x > 0:
        line(c, 190, 835, 190 + 700 * x, 835, RED, 14)
        text(c, "ОБРАТНЫЙ ВЫЗОВ НЕВОЗМОЖЕН", 540, 1020, 36, RED, "mono", a=255 * x)


def finger_shot(c, t, drop, tremble=0.0):
    """Hang-up button with Marina's finger hovering `drop` (0 far … 1 touching)."""
    c.drawPaint(P("#080b14"))
    grad(c, 0, 300, W, 1620, "#131b2e", "#070a12")
    panel(c, 110, 350, 860, 230, "ЛИНИЯ 07 · ТРУБКА")
    wave(c, 150, 505, 780, 110, t)
    glow(c, 540, 900, 520, RED, 90 + 40 * pulse(t, 1.0), PLUS)
    circ(c, 540, 912, 196, "#3a0d12", outline=OUT, ow=8)
    circ(c, 540, 900, 178, "#d3202b", outline=OUT, ow=8)
    circ(c, 540, 892, 150, "#e8343e")
    with xf(c, 540, 892, 1.0, 135):  # handset icon
        shape(c, "M -78 -22 Q -80 -52 -52 -50 L -36 -48 Q -24 -46 -26 -30 L -28 -12 Q 0 -4 28 -12 L 26 -30 Q 24 -46 36 -48 L 52 -50 Q 80 -52 78 -22 Q 78 24 0 24 Q -78 24 -78 -22 Z", "#ffffff", outline=OUT, ow=6)
    plate(c, "СБРОС ВЫЗОВА", 540, 648, 40, "#ffffff", "#d3202b", "mono", outline=OUT, ow=6, ls=2)
    # operator's point of view: the hand comes in from below
    j = tremble * 3 * math.sin(t * 31)
    ty = lerp(1180, 965, drop)
    oval(c, 566, ty - 30 - 60 * (1 - drop), 40, 26, "#000000", a=90 * drop)
    with xf(c, 560 + j, ty + j, 1.5, -6):
        chars.point_hand(c)


@shot(at("n02", "в", 2), zoom=(1.0, 1.06))
def s_finger(c, t, u, d):
    finger_shot(c, t, 0.15 + 0.75 * ss(t, at("n02", "в", 2), T29 + 0.5))


@shot(at("n02", "так"), zoom=(1.05, 1.0))
def s_pocket(c, t, u, d):
    grad(c, 0, 0, W, H, "#27406e", "#152440")
    for i in range(-10, 30):  # denim weave
        line(c, i * 80, 0, i * 80 - 500, H, "#1d3157", 5, a=120)
    c.save()
    c.translate(0, 150)
    shape(c, "M 190 430 L 890 430 L 870 1000 Q 540 1150 210 1000 Z", "#223a66", outline=OUT, ow=8)
    shape(c, "M 215 455 L 865 455 L 848 985 Q 540 1118 232 985 Z", outline="#d9a441", ow=5, oa=200)
    for x in (215, 865):
        circ(c, x, 448, 16, "#c9973a", outline=OUT, ow=5)
    lit = 0.75 + 0.25 * pulse(t, 1.2)
    with xf(c, 560, 470, 1.5, 6):
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-200, -400, 200, -25))
        chars.phone(c, lit=lit, screen_text="112")
        c.restore()
    glow(c, 560, 330, 420, "#9dffb4", 120 * lit, PLUS)
    x = ss(t, at("n02", "но"), at("n02", "но") + 0.2)
    if x > 0:
        panel(c, 250, 760, 580, 190, None, "#7f93b8", a=220 * x)
        line(c, 290, 860, 790, 860, "#7f93b8", 6, a=255 * x)
        text(c, "НЕ ДЫШИТ", 540, 925, 34, "#7f93b8", "mono", a=255 * x, ls=3)
    c.restore()


@shot(at("n02", "а"), zoom=(1.0, 1.07))
def s_breath(c, t, u, d):
    finger_shot(c, t, 0.9 - 0.25 * ss(t, at("n02", "часто"), at("n02", "часто") + 1.2), tremble=1 - ss(u, 0.0, 1.0))
    x = ss(u, 0.5, 0.8)
    plate(c, "ДЫХАНИЕ", 820, 392, 30, INK, CYAN, "mono", pad=16, a=255 * x * (0.6 + 0.4 * pulse(t, 0.78)))


@shot(at("n02", "и") - 0.05, zoom=(1.0, 1.08))
def s_eyes(c, t, u, d):
    marina_shot(c, t, 3.6, 880, look=(lerp(-0.3, 0, ss(u, 0, 0.5)), lerp(0.5, 0, ss(u, 0, 0.5))), brow=-0.6,
                wide=ss(u, 0.2, 0.9), mouth="flat")


# =====================================================================
# 3. THE RULE
# =====================================================================
def rule_sign(c, t, t1, t2):
    a1, a2 = pop(t - t1) if t > t1 else 0, pop(t - t2) if t > t2 else 0
    if a1 > 0:
        with xf(c, 540, 372, a1):
            plate(c, "1 ГУДОК — ДА", 0, 0, 66, INK, GRN, outline=OUT, ow=7)
    if a2 > 0:
        with xf(c, 540, 482, a2):
            plate(c, "2 ГУДКА — НЕТ", 0, 0, 66, "#ffffff", "#d3202b", outline=OUT, ow=7)


@shot(T_CALL, zoom=(1.0, 1.05))
def s_rule(c, t, u, d):
    marina_shot(c, t, 1.75, 900, look=(0, 0.15), brow=-0.35)
    rule_sign(c, t, at("m03", "один"), at("m03", "два"))


@shot(at("m03", "тебе") - 0.05, zoom=(1.0, 1.07))
def s_boy_help(c, t, u, d):
    boy_shot(c, t, beeps=TL.beeps["b_help"])
    legend(c, 255 * ss(u, 0.2, 0.5))
    stamp(c, "ДА", 790, 470, t - at("b_help") - BEEP_LEN - 0.12, "#1faa5c")


# =====================================================================
# 4. THE NAME
# =====================================================================
@shot(at("m04"), zoom=(1.0, 1.04))
def s_marina_age(c, t, u, d):
    marina_shot(c, t, 2.0, 780, look=(0, 0.12), brow=-0.3)


@shot(at("b_age") - 0.2, zoom=(1.0, 1.05))
def s_keys6(c, t, u, d):
    c.drawPaint(P("#05060a"))
    bs = TL.beeps["b_age"]
    n = sum(1 for b in bs if t >= b)
    since = min([t - b for b in bs if t >= b], default=9.0)
    lit = 0.85 + 0.15 * math.exp(-since / 0.2)
    glow(c, 400, 700, 800, "#9dffb4", 70 * lit, PLUS)
    with xf(c, 410, 740, 2.2, -4):
        chars.phone(c, lit=lit, pressed=4 if since < 0.2 else None, screen_text="112")
    down = 1.0 - ss(since, 0.1, 0.24)
    with xf(c, 424 + 46 * (1 - down), 900 + 56 * (1 - down), 1.0, -34):  # thumb
        rr(c, -62, -52, 124, 900, 62, "#c9b79a", outline=OUT, ow=8)
        rr(c, -40, -40, 80, 78, 30, "#e2d6c0", outline=OUT, ow=5)
        shape(c, "M -44 150 Q 0 136 44 150", outline="#9a8a70", ow=5)
        shape(c, "M -44 178 Q 0 164 44 178", outline="#9a8a70", ow=5)
    for k in range(6):  # tally
        on = k < n
        circ(c, 850, 420 + k * 84, 26, GRN if on else "#1a2030", outline=OUT, ow=6)
    if n:
        with xf(c, 950, 720, pop(since, 0.18)):
            text(c, str(n), 0, 60, 190, "#ffffff", "black", outline=OUT, ow=14)
    stamp(c, "6 ЛЕТ", 600, 500, t - bs[-1] - BEEP_LEN - 0.2, "#1faa5c", rot=-6, size=130)


@shot(at("m05") - 0.03, zoom=(1.0, 1.04))
def s_marina_home(c, t, u, d):
    marina_shot(c, t, 2.5, 800, look=(0, 0.1), brow=-0.45)


@shot(at("b_home") - 0.25, zoom=(1.0, 1.06))
def s_boy_home(c, t, u, d):
    boy_shot(c, t, beeps=TL.beeps["b_home"], look=(0.2, 0.4))
    legend(c)
    stamp(c, "НЕТ", 790, 470, t - at("b_home", n=2) - BEEP_LEN - 0.12, "#d3202b", rot=7)


@shot(at("n06") - 0.03, zoom=(1.0, 1.05))
def s_recap(c, t, u, d):
    c.drawPaint(P("#070a12"))
    glow(c, 540, 700, 900, "#2f6fd8", 50)
    panel(c, 90, 350, 900, 730, "АБОНЕНТ · ПО ОТВЕТАМ")
    k1 = pop(u)
    with xf(c, 540, 600, k1):
        rr(c, -390, -120, 780, 240, 28, "#12305a", outline=OUT, ow=8)
        text(c, "ВОЗРАСТ", -340, -50, 34, "#8fb0e0", "mono", "l", ls=2)
        text(c, "6 ЛЕТ", -340, 78, 124, "#ffffff", "black", "l")
    u2 = t - at("n06", "не")
    if u2 > 0:
        with xf(c, 540, 880, pop(u2)):
            rr(c, -390, -120, 780, 240, 28, "#4a1218", outline=OUT, ow=8)
            text(c, "МЕСТО", -340, -50, 34, "#f0a0a0", "mono", "l", ls=2)
            text(c, "НЕ ДОМА", -340, 78, 124, "#ffffff", "black", "l")


@shot(at("n07") - 0.03, zoom=(1.0, 1.06))
def s_gaze(c, t, u, d):
    lx = ss(u, 0.35, 0.95)
    marina_shot(c, t, 3.4, 860, look=(0.95 * lx, 0.05), brow=-0.2 - 0.4 * lx, wide=0.5 * lx, mouth="flat")
    glow(c, 1080, 760, 700, "#fff0d0", 90 * lx, PLUS)


def monitor(c, x, y, w, h):
    rr(c, x - 22, y - 22, w + 44, h + 44, 26, "#171b26", outline=OUT, ow=8)
    rr(c, x + w / 2 - 70, y + h + 22, 140, 150, 8, "#12151e", outline=OUT, ow=8)
    rr(c, x + w / 2 - 190, y + h + 160, 380, 34, 12, "#171b26", outline=OUT, ow=8)
    rr(c, x, y, w, h, 8, "#0a1020")


@shot(at("n07", "ориентировка") - 0.08, zoom=(1.0, 1.07))
def s_monitor2(c, t, u, d):
    bg_ops(c)
    monitor(c, 150, 340, 780, 700)
    glow(c, 540, 690, 800, "#fff0d0", 60, PLUS)
    grad(c, 150, 340, 780, 700, "#22283a", "#10131e")
    poster(c, 540, 690, 0.8)
    plate(c, "МОНИТОР 2 · ОРИЕНТИРОВКА", 540, 300, 28, INK, YEL, "mono", pad=16, ls=1)
    y = 340 + (t * 260) % 700  # scanline
    line(c, 150, y, 930, y, "#ffffff", 3, a=40)


def _bg_play(c):
    grad(c, 0, 0, W, 1080, "#2a2350", "#d9683a")
    glow(c, 540, 1080, 700, "#ffb060", 150)
    rs = random.Random(4)
    x = -30
    while x < W:  # far blocks
        w, h = rs.randint(150, 260), rs.randint(240, 460)
        rr(c, x, 1080 - h, w, h, 4, "#241c38")
        for wy in range(int(1080 - h + 30), 1050, 50):
            for wx in range(int(x + 20), int(x + w - 30), 44):
                if rs.random() < 0.3:
                    rr(c, wx, wy, 20, 26, 2, "#ffd27a", a=220)
        x += w + rs.randint(0, 24)
    grad(c, 0, 1080, W, 840, "#1b1528", "#0b0810")
    # swing frame
    for x in (250, 830):
        line(c, x, 480, x - 60, 1110, "#120e1c", 22)
        line(c, x, 480, x + 60, 1110, "#120e1c", 22)
    line(c, 230, 480, 850, 480, "#120e1c", 24)
    # street lamp
    line(c, 960, 1110, 960, 420, "#120e1c", 16)
    line(c, 960, 420, 890, 420, "#120e1c", 14)
    glow(c, 890, 440, 300, "#ffe6a0", 170)
    circ(c, 890, 432, 16, "#fff3c8")


@shot(at("n07", "в") - 0.05, zoom=(1.0, 1.06))
def s_playground(c, t, u, d):
    blit(c, cached("bg_play", _bg_play))
    for i, (x, ph, amp) in enumerate(((420, 0.0, 3), (660, 0.6, 15 * math.exp(-u / 3.5)))):
        a = math.radians(amp * math.sin(t * 2.4 + ph))
        L = 470
        sx, sy = x + L * math.sin(a), 480 + L * math.cos(a)
        for dx in (-50, 50):
            line(c, x + dx, 480, sx + dx, sy, "#0d0a16", 7)
        with xf(c, sx, sy, 1.0, -math.degrees(a)):
            rr(c, -70, -8, 140, 22, 8, "#c8262e" if i else "#2a5fc8", outline="#0d0a16", ow=6)
    k = pop(u - 0.25) if u > 0.25 else 0
    with xf(c, 250, 360, k):
        plate(c, "19:00", 0, 0, 84, INK, YEL, outline=OUT, ow=7)


@shot(at("m08") - 0.03, zoom=(1.0, 1.04))
def s_marina_name(c, t, u, d):
    marina_shot(c, t, 2.2, 800, look=(lerp(0.9, 0, ss(u, 0.15, 0.5)), 0.1), brow=-0.4)
    with xf(c, 880, 430, 1.0, 5):
        rr(c, -112, -128, 224, 256, 14, "#9fc4e8", outline=OUT, ow=8)
        c.save()
        c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-108, -124, 216, 248), 10, 10), True)
        with xf(c, 0, 4, 0.78):
            chars.misha(c, smile=True)
        c.restore()
        plate(c, "МИША?", 0, 150, 40, INK, YEL, outline=OUT, ow=6)


@shot(at("b_name") - 0.25, zoom=(1.0, 1.07))
def s_boy_name(c, t, u, d):
    boy_shot(c, t, beeps=TL.beeps["b_name"], look=(0, 0.3), wide=0.85)
    legend(c)
    us = t - at("b_name") - BEEP_LEN - 0.12
    stamp(c, "ДА", 790, 470, us, "#1faa5c")
    if us > 0.35:
        with xf(c, 300, 430, pop(us - 0.35), -5):
            plate(c, "МИША", 0, 0, 76, INK, YEL, outline=OUT, ow=7)


@shot(at("n09") - 0.03, zoom=(1.0, 1.06))
def s_search(c, t, u, d):
    bg_city(c)
    beams(c, t * 1.6, 9)
    beams(c, t * 1.3 + 4, 8, 1080)
    n = int(lerp(0, 300, ss(u, 0.1, 1.1)))
    text(c, str(n), 540, 690, 330, "#ffffff", "black", outline=OUT, ow=18)
    plate(c, "ЧЕЛОВЕК ИЩУТ", 540, 800, 60, INK, YEL, outline=OUT, ow=7)


@shot(at("n09", "а") - 0.05, zoom=(1.0, 1.08))
def s_found(c, t, u, d):
    marina_shot(c, t, 2.3, 800, look=(0, 0.0), brow=0.35, mouth="flat")
    glow(c, 540, 700, 900, "#ffd23f", 40 * ss(u, 0, 0.5), PLUS)


# =====================================================================
# 5. FORTY HOUSES — the map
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
    for y in (352, 544, 736, 928, 1120):
        line(c, 0, y, W, y, "#141d30", 26)
    for x in (100, 277, 452, 627, 802, 980):
        line(c, x, 200, x, 1300, "#141d30", 22)
    for y in range(1180, H, 96):
        for x in range(60, W, 175):
            rr(c, x, y, 110, 54, 8, "#0f1626")


def map_shot(c, t, stages, car=True, count_from=None):
    """stages = [(time, n_houses)], the search ring shrinks at each time."""
    blit(c, cached("bg_map", _bg_map))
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
    for i, (hx, hy) in enumerate(HOUSES):
        was, now = i in SETS[prev], i in SETS[cur]
        v = (1.0 if now else (1 - k if was else 0.0))
        rr(c, hx - 55, hy - 30, 110, 60, 10, mixc("#22304e", "#ffc83d", v), outline=OUT, ow=5)
        if v > 0.5:
            for wx in (-30, 0, 30):
                rr(c, hx + wx - 8, hy - 9, 16, 18, 3, "#fff3c8")
    glow(c, cx, cy, r * 1.25, YEL, 40, PLUS)
    c.drawCircle(cx, cy, r, S(YEL, 9, 255, PathEffect=skia.DashPathEffect.Make([34, 20], t * 40)))
    c.drawCircle(cx, cy, r + 18 + 14 * pulse(t, 1.1), S(YEL, 4, 90))
    # tower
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
        glow(c, px, py, 170, "#ff3b30" if fl else "#3d7bff", 190, PLUS)
        rr(c, px - 26, py - 15, 52, 30, 9, "#f2f4f8", outline=OUT, ow=5)
        rr(c, px - 9, py - 15, 18, 30, 3, "#ff3b30" if fl else "#3d7bff")
    c.restore()
    if count_from is not None and t >= count_from:
        us = t - max(tsw, count_from)
        with xf(c, 216, 400, pop(us, 0.2)):
            rr(c, -150, -86, 300, 172, 24, INK, a=235, outline=YEL, ow=6)
            text(c, "ДОМОВ", 0, -40, 32, YEL, "mono", ls=4)
            text(c, str(cur), 0, 62, 104, "#ffffff", "black")


@shot(at("n09", "осталось") - 0.05, zoom=(1.08, 1.0))
def s_where(c, t, u, d):
    map_shot(c, t, [(0, 40)], car=False)
    tint(c, "#05070c", 120, skia.BlendMode.kSrcOver)
    with xf(c, 540, 700, 1 + 0.06 * pulse(t, 0.9)):
        text(c, "?", 0, 150, 520, YEL, "black", outline=OUT, ow=22)
    plate(c, "МЕСТО НЕИЗВЕСТНО", 540, 1010, 44, "#ffffff", "#d3202b", "mono", outline=OUT, ow=6, a=255 * ss(u, 0.5, 0.8))


@shot(at("m10") - 0.03, zoom=(1.0, 1.04))
def s_marina_lock(c, t, u, d):
    marina_shot(c, t, 2.1, 790, look=(0, 0.1), brow=-0.4)


def keyhole(c, t):
    glow(c, 930, 520, 240, "#ffcf80", 110, PLUS)
    rr(c, 900, 470, 60, 110, 14, "#0c0d12", outline="#1a1c26", ow=5)
    circ(c, 930, 505, 13, "#ffdf9a")
    shape(c, "M 922 508 L 938 508 L 944 552 L 916 552 Z", "#ffdf9a")


@shot(at("b_lock") - 0.25, zoom=(1.0, 1.06))
def s_boy_lock(c, t, u, d):
    boy_shot(c, t, beeps=TL.beeps["b_lock"], look=(0.55, -0.1))
    keyhole(c, t)
    legend(c)
    us = t - at("b_lock") - BEEP_LEN - 0.12
    stamp(c, "ДА", 300, 440, us, "#1faa5c", rot=-7)
    if us > 0.3:
        plate(c, "ЗАПЕРТ", 300, 560, 44, "#ffffff", "#d3202b", "mono", outline=OUT, ow=6, a=255 * ss(us, 0.3, 0.45))


@shot(at("m11") - 0.03, zoom=(1.0, 1.04))
def s_marina_where(c, t, u, d):
    marina_shot(c, t, 2.5, 800, look=(0, 0.1), brow=-0.5)


@shot(at("b_where") - 0.25, zoom=(1.0, 1.06))
def s_boy_where(c, t, u, d):
    boy_shot(c, t, beeps=TL.beeps["b_where"], look=(-0.5, 0.0), s=1.8)
    keyhole(c, t)
    legend(c)
    stamp(c, "НЕТ", 300, 450, t - at("b_where", n=2) - BEEP_LEN - 0.12, "#d3202b", rot=-7)


@shot(at("n12") - 0.03, zoom=(1.0, 1.04))
def s_map(c, t, u, d):
    map_shot(c, t, [(0, 40)], car=False, count_from=at("n12", "40") - 0.05)
    plate(c, "ВЫШКА", 540, 810, 30, INK, CYAN, "mono", pad=14, a=255 * ss(u, 0.3, 0.6))


def _bg_street(c):
    grad(c, 0, 0, W, 1100, "#121836", "#0a0d1c")
    rs = random.Random(21)
    x = -60
    while x < W:
        w, h = rs.randint(230, 330), rs.randint(520, 760)
        rr(c, x, 1010 - h, w, h, 4, "#161c36", outline="#0b0e1c", ow=6)
        for wy in range(int(1010 - h + 40), 960, 78):
            for wx in range(int(x + 26), int(x + w - 50), 66):
                rr(c, wx, wy, 34, 46, 3, "#ffd27a" if rs.random() < 0.16 else "#0d1124")
        x += w + 8
    grad(c, 0, 1010, W, 910, "#10131f", "#07080d")
    line(c, 0, 1010, W, 1010, "#232a44", 8)


@shot(at("n12", "марина") - 0.05, zoom=(1.0, 1.03))
def s_patrol(c, t, u, d):
    blit(c, cached("bg_street", _bg_street))
    fl = (t * 3.5) % 1.0 < 0.5
    x = lerp(170, 760, ss(u, -0.4, d * 1.2)) + 3 * math.sin(t * 20)
    tint(c, "#ff3b30" if fl else "#3d7bff", 22, skia.BlendMode.kSrcOver)
    glow(c, x, 760, 760, "#ff3b30" if fl else "#3d7bff", 130, PLUS)
    with xf(c, x, 1080 + 2 * math.sin(t * 18), 1.25):
        chars.patrol_car(c, 1.0 if fl else 0.0)
    for k in range(3):  # siren arcs
        r = 150 + ((u * 1.2 + k / 3) % 1.0) * 260
        c.drawArc(skia.Rect.MakeLTRB(x - r, 790 - r, x + r, 790 + r), -150, 120, False, S("#ffffff", 7, 150 * (1 - (r - 150) / 260)))


@shot(at("m13") - 0.03, zoom=(1.0, 1.04))
def s_marina_siren(c, t, u, d):
    marina_shot(c, t, 2.1, 790, look=(0, 0.1), brow=-0.3)


@shot(at("m14") - 0.03, zoom=(1.0, 1.05))
def s_marina_siren2(c, t, u, d):
    marina_shot(c, t, 2.9, 830, look=(0, 0.1), brow=-0.5)


@shot(end("m14") + 0.25, zoom=(1.0, 1.05))
def s_narrow(c, t, u, d):
    st = [(0, 40), (at("b_s1") + 0.1, 12), (at("b_s2") + 0.1, 3), (at("b_s3") + 0.1, 1)]
    map_shot(c, t, st, car=True, count_from=0)
    for b in ("b_s1", "b_s2", "b_s3"):
        us = t - at(b)
        if 0 <= us < 0.5:
            tint(c, "#bdf7c6", 70 * (1 - us / 0.5), PLUS)
    panel(c, 560, 1000, 440, 110, None, CYAN)
    wave(c, 590, 1055, 380, 70, t, GRN, window=2.0, n=90)


def _facade(c):
    c.drawPaint(P("#151a2e"))
    for row in range(7):
        line(c, 0, 250 + row * 250, W, 250 + row * 250, "#0f1324", 10)
    rs = random.Random(8)
    for row in range(7):
        for cl in range(4):
            x, y = 70 + cl * 250, 300 + row * 250
            if (row, cl) == (2, 2):
                continue
            rr(c, x, y, 190, 170, 6, "#ffcf78" if rs.random() < 0.12 else "#0a0d1a", outline=OUT, ow=8)
            line(c, x + 95, y, x + 95, y + 170, OUT, 6)


@shot(at("n18") - 0.03, zoom=(1.0, 1.0))
def s_curtain(c, t, u, d):
    z = lerp(1.0, 1.9, ss(t, at("n18", "в") - 0.3, at("n18", "в") + 0.9))
    fx, fy = 665, 885
    c.save()
    c.translate(540, 760)
    c.scale(z, z)
    c.translate(-lerp(540, fx, ss(z, 1.0, 1.9)), -lerp(760, fy, ss(z, 1.0, 1.9)))
    blit(c, cached("facade", _facade))
    x, y = 570, 800
    rr(c, x, y, 190, 170, 6, "#2a2015", outline=OUT, ow=8)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x + 4, y + 4, 182, 162))
    pull = ss(t, at("n18", "отодвигает") - 0.1, at("n18", "отодвигает") + 0.9)
    glow(c, x + 95, y + 85, 200, "#ffb050", 120 * pull)
    with xf(c, x + 120, y + 118, 0.52):  # the watcher
        chars.robe_man(c, look=(-0.6, 0.5), mouth="flat", glint=0.9)
    c.drawRect(skia.Rect.MakeXYWH(x + 60, y, 130, 170), P("#05060a", 120))
    cw = lerp(182, 96, pull)
    shape(c, ["M", x, y, "L", x + cw, y, "Q", x + cw - 26, y + 90, x + cw + 6, y + 170, "L", x, y + 170, "Z"], "#3a2f4a", outline=OUT, ow=6)
    for k in range(1, 4):
        line(c, x + cw * k / 4, y, x + cw * k / 4 - 8, y + 170, "#2a2238", 5)
    c.restore()
    fl = (t * 3.5) % 1.0 < 0.5
    tint(c, "#ff3b30" if fl else "#3d7bff", 26, skia.BlendMode.kSrcOver)
    c.restore()
