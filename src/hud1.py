"""HUD of part 1: the label pill, the 30-second countdown plate and the question plate."""
import math

from gfx import *
from stage import at, call_seconds, mmss, T_CONSOLE, T_LABEL, T_CALL, T_ENDED, RED, YEL, INK

NAME = "sbros_part1_60fps"
T_END = at("endcard")
T_AGO0, T_AGO1 = at("n31") - 0.05, at("n32") - 0.03
T_Q0, T_Q1 = at("n32", "крик") + 0.9, at("n34") - 0.05
T_QH0, T_QH1 = at("n32", "полиция") - 0.05, at("n33") - 0.03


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


def draw_hud(c, t):
    draw_pill(c, t)
    draw_question(c, t)
