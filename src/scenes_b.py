"""Shots for parts 6–11 (floor and door → the cut) and the end card."""
from stage import *
from stage import _bg_street, _bg_tower, _bg_lift, _bg_corridor, _door_dark


# =====================================================================
# 6. FLOOR AND DOOR
# =====================================================================
@shot(at("n19") - 0.03, zoom=(1.0, 1.08), tr="whipU")
def s_tower(c, t, u, d):
    blit(c, cached("bg_tower", _bg_tower))
    fl = (t * 3.5) % 1.0 < 0.5
    glow(c, 540, 1720, 820, "#ff3b30" if fl else "#3d7bff", 120)
    n = int(clamp(u / 1.0) * 16)
    for k in range(n):
        y = 350 + (15 - k) * 74
        text(c, str(k + 1), 205, y + 52, 38, YEL if k == n - 1 else "#7f93b8", "mono", "r")
        line(c, 216, y + 40, 244, y + 40, YEL, 4, a=160)
    if u > 0.25:
        with xf(c, 760, 430, pop(u - 0.25), 5):
            plate(c, "16 ЭТАЖЕЙ", 0, 0, 62, INK, YEL, outline=OUT, ow=7)
    with xf(c, 520, 1770, 1.0):
        chars.patrol_car(c, 1.0 if fl else 0.0)


@shot(at("n19", "сержант") - 0.05, zoom=(1.0, 1.04))
def s_lift(c, t, u, d):
    jy = int(2.5 * math.sin(t * 23) * (0.5 + 0.5 * math.sin(t * 3)))
    c.save()
    c.translate(0, jy)
    blit(c, cached("bg_lift", _bg_lift))
    led(c, 390, 320, 300, 130, str(1 + int(clamp(u / d) * 4.99)))
    glow(c, 540, 520, 700, "#fff3d0", 50)
    chars.LIGHT = -1

    def fig(cv):
        with xf(cv, 540, 860, 1.75):
            chars.sergeant(cv, look=(0.1, -0.7), blink=blink(t, 2.0), radio=True)

    lit(c, record(fig), radial_light("lift", 540, 300, 1900, "#fff6e4", "#59607a"), rim=(0, -10, "#fff3d0", 0.5))
    c.restore()


@shot(at("m20") - 0.03, zoom=(1.0, 1.04), tr="whipL")
def s_marina_lift(c, t, u, d):
    marina_shot(c, t, 2.3, 810, cx=590, look=(-0.1, 0.1), brow=-0.35)


T5, T8, T11 = at("n21", "пятый"), at("n21", "восьмой"), at("n21", "одиннадцатый")


def floor_at(t):
    if t < T5:
        return lerp(2, 5, ss(t, T5 - 0.5, T5))
    if t < T8:
        return lerp(5, 8, ss(t, T8 - 0.55, T8 - 0.05))
    return lerp(8, 11, ss(t, T11 - 0.55, T11 - 0.05))


def _bg_metal(c):
    vgrad(c, "#30364a", "#0c0e14", 0, H)
    for y in range(0, H, 7):
        line(c, 0, y, W, y, "#ffffff", 1, a=8)
    for x in (70, 1010):
        line(c, x, 0, x, H, "#12141c", 8)
    rr(c, 110, 320, 860, 800, 26, "#161a26", outline="#2a3044", ow=6)
    for (x, y) in ((140, 350), (940, 350), (140, 1090), (940, 1090)):
        circ(c, x, y, 9, "#0a0c12", outline="#2a3044", ow=3)


@shot(at("n21") - 0.03, zoom=(1.0, 1.05), tr="whipR")
def s_floors(c, t, u, d):
    blit(c, cached("bg_metal", _bg_metal))
    ub = t - at("b_floor")
    hit = ub >= 0
    f = floor_at(t)
    moving = abs(f - round(f)) > 0.02
    jy = 3 * math.sin(t * 40) if moving else 0
    led(c, 140, 350 + jy, 800, 520, str(int(round(f))), GRN if hit else "#ffb030", size=400, arrow=moving)
    panel(c, 140, 910, 800, 180, None, GRN if hit else CYAN)
    wave(c, 180, 1000, 720, 120, t, GRN if hit else CYAN)
    for k, tq in enumerate((at("n21", "тихо"), at("n21", "тихо", 2))):
        nxt = (T8, T11)[k] - 0.55
        if tq <= t < nxt:
            plate(c, "ТИХО", 780, 400, 44, "#c8d2e0", "#2a3040", "mono", outline=OUT, ow=5, a=255 * ss(t, tq, tq + 0.1))
    back_figure(c, t, "serg", 540, 1730, 1.8, rimc=GRN if hit else "#ffb030")
    if hit:
        tint(c, "#bdf7c6", 90 * max(0, 1 - ub / 0.5))
        stamp(c, "11 ЭТАЖ", 540, 900, ub - BEEP_LEN - 0.1, "#1faa5c", rot=-5, size=112)


@shot(at("n22") - 0.03, zoom=(1.0, 1.05), tr="whipR")
def s_doors(c, t, u, d):
    blit(c, cached("bg_corridor", _bg_corridor))
    k = int(clamp((t - at("n22", "сержант")) / 0.32, -1, 3.99)) if t >= at("n22", "сержант") else -1
    for i in range(4):
        x = 52 + i * 250
        if i == k:
            glow(c, x + 100, 760, 320, YEL, 70)
            rr(c, x - 6, 494, 212, 572, 8, outline=YEL, ow=9)
    with xf(c, 540, 380, pop(u)):
        plate(c, "11 ЭТАЖ · 4 КВАРТИРЫ", 0, -80, 38, INK, YEL, "mono", outline=OUT, ow=6)
    back_figure(c, t, "serg", 540, 1760, 1.6, rimc="#ffe8b0")


TD = [at("n22", "первая"), at("n22", "вторая"), at("n22", "третья")]
DOOR_COL = ("#4a3327", "#3c4438", "#4a2626")


def _door_macro(i):
    def f(c):
        c.drawPaint(P(DOOR_COL[i]))
        c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, H)], [col("#000000", 0), col("#000000", 160)])))
        for x in range(30, W, 46):  # wood grain
            line(c, x + 8 * rnd(x), 0, x + 8 * rnd(x + 3), H, "#000000", 3, a=26)
        rr(c, 90, 330, 600, 520, 10, outline=OUT, ow=8, oa=150)
        rr(c, 104, 344, 572, 492, 6, outline="#ffffff", ow=3, oa=18)
        rr(c, 90, 930, 600, 800, 10, outline=OUT, ow=8, oa=150)
        rr(c, 256, 450, 280, 170, 22, "#000000", a=90)
        rr(c, 250, 440, 280, 170, 22, "#c9a24a", outline=OUT, ow=8)
        rr(c, 260, 450, 260, 50, 14, "#ffffff", a=46)
        text(c, str(41 + i), 390, 574, 132, INK, "black")
        circ(c, 390, 760, 26, "#15141a", outline="#c9a24a", ow=6)  # peephole
        circ(c, 382, 752, 7, "#5a6a8a")
        rr(c, 768, 600, 180, 260, 26, "#000000", a=90)
        rr(c, 760, 590, 180, 260, 26, "#d8d2c4", outline=OUT, ow=8)
        rr(c, 990, 0, 90, H, 0, "#16141a")  # door frame
        line(c, 990, 0, 990, H, OUT, 8)
    return f


@shot(TD[0] - 0.12, zoom=(1.0, 1.04))
def s_bell(c, t, u, d):
    i = max(sum(1 for x in TD if t >= x - 0.12) - 1, 0)
    slide = int((1 - ss(t, TD[i] - 0.12, TD[i] + 0.06)) * 260)
    ub = t - at("b_door")
    hit = ub >= 0
    c.drawPaint(P("#0a090c"))
    blit(c, cached(("door_macro", i), _door_macro(i)), slide, 0)
    press = clamp(1 - abs(t - TD[i] - 0.08) / 0.16)
    bx, by = 850 + slide, 720
    glow(c, bx, by, 200, GRN if hit else "#ffcf70", 160 * (press if not hit else 1))
    circ(c, bx, by + 3 * press, 52, mixc("#8a8478", "#fff3c8", press), outline=OUT, ow=8)
    chars.LIGHT = -1
    with xf(c, bx + 10 + 26 * (1 - press), by + 16 + 40 * (1 - press), 1.45, -30):
        chars.point_hand(c, skin="#e9bd98", sleeve="#1c2742", cuff="#27345a")
    tq = [at("n22", "тихо"), at("n22", "тихо", 2), 1e9][i]
    if t >= tq:
        plate(c, "ТИХО", 390, 890, 50, "#c8d2e0", "#2a3040", "mono", outline=OUT, ow=5, a=255 * ss(t, tq, tq + 0.1))
    panel(c, 90, 970, 560, 120, None, GRN if hit else CYAN)
    wave(c, 120, 1030, 500, 80, t, GRN if hit else CYAN, window=2.0, n=100)
    if hit:
        tint(c, "#bdf7c6", 90 * max(0, 1 - ub / 0.5))
        stamp(c, "КВ. 43", 420, 820, ub - BEEP_LEN - 0.1, "#1faa5c", rot=-6, size=118)


@shot(at("n23") - 0.03, zoom=(1.0, 1.06))
def s_door_open(c, t, u, d):
    o = ss(u, 0.12, 0.42)
    c.drawPaint(P("#0a090c"))
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(140, 300, 940, H))
    hall_bg(c)
    chars.LIGHT = -1

    def fig(cv):
        with xf(cv, 600, 800, 1.7):
            chars.robe_man(cv)

    lit(c, record(fig), side_light("silhouette", 0, W, "#2c1d1e", "#241618"), rim=(0, -12, "#ffc070", 0.75))
    c.restore()
    edge = lerp(940, 330, o)
    rr(c, 130, 290, edge - 130, 1700, 4, "#4a2626", outline=OUT, ow=10)
    rr(c, 130, 290, edge - 130, 1700, 4, "#000000", a=110)
    if edge > 420:
        rr(c, 250, 440, 280, 170, 22, "#c9a24a", outline=OUT, ow=8)
        text(c, "43", 390, 574, 132, INK, "black")
    rr(c, 60, 250, 80, 1800, 0, "#16141a")
    rr(c, 940, 250, 80, 1800, 0, "#16141a", outline=OUT, ow=8)
    glow(c, 760, 760, 820, "#ffc070", 100 * o)
    shape(c, ["M", edge, 1560, "L", 940, 1560, "L", 1080, H, "L", edge - 200, H, "Z"], "#ffc070", a=60 * o)  # light across the landing


def _gap_door(c):
    rr(c, -40, -40, 520, H + 80, 0, "#3a1e1e", outline=OUT, ow=12)
    grad(c, 0, 0, 474, H, "#000000", "#000000", 190, 70, horiz=True)
    line(c, 468, 0, 468, H, "#7a4438", 5)
    rr(c, 380, 900, 70, 150, 16, "#c9a24a", outline=OUT, ow=6)  # lock plate
    circ(c, 415, 950, 16, "#15141a")


@shot(at("n24") - 0.03, zoom=(1.0, 1.08))
def s_gap_face(c, t, u, d):
    hall_bg(c)
    chars.LIGHT = 1

    def fig(cv):
        with xf(cv, 620, 860, 3.3):
            chars.robe_man(cv, look=(-0.25, 0.05), mouth="smile", glint=0.5)

    lit(c, record(fig), side_light("gap", 300, 1080, "#3a2a2a", "#ffffff"), rim=(10, -4, "#ffc070", 0.5))
    blit(c, cached("gap_door", _gap_door))


# =====================================================================
# 7. THE OWNER
# =====================================================================
@shot(at("n25") - 0.03, zoom=(1.0, 1.06))
def s_man_door(c, t, u, d):
    man_shot(c, t, 1.75, 820, look=(0, -0.1))
    with xf(c, 800, 410, pop(u - 0.3) if u > 0.3 else 0, 4):
        plate(c, "ХОЗЯИН КВ. 43", 0, 0, 40, "#ffffff", "#5c2132", "mono", outline=OUT, ow=6)


@shot(at("n25", "вызов") - 0.05, zoom=(1.0, 1.05))
def s_man_talk(c, t, u, d):
    man_shot(c, t, 2.5, 840, look=(0, -0.1), mouth="talk")
    us = t - at("n25", "только") + 0.1
    if us > 0:  # finger to the lips
        k = ss(us, 0, 0.25)
        chars.LIGHT = -1
        with xf(c, 548, 840 + 2.5 * 40 + (1 - k) * 900, 1.55, 4):
            chars.point_hand(c, skin="#e8c4a6", sleeve="#5c2132", cuff="#7c3145")


@shot(at("n25", "детская") - 0.05, zoom=(1.0, 1.06), tr="whipL")
def s_nursery(c, t, u, d):
    bg_nursery(c, -6 * noise1(t * 0.3, 2.0), 0)
    with xf(c, 170, 900, 1.2):
        nightstand(c, t)
    shadow(c, 760, 1270, 500, 60, 150)
    with xf(c, 340, 990, 1.22):
        bed(c, t)
    motes(c, t, 12, seed=8, color="#ffe6b0", a=70, box=(0, 400, 560, 1050), speed=6)
    tint(c, "#05071a", 90 * (1 - ss(t, at("n25", "ночник") - 0.1, at("n25", "ночник") + 0.25)))


SKIN_KID = "#f1c9a5"


@shot(at("n25", "в", 2) - 0.05, zoom=(1.0, 1.1))
def s_son(c, t, u, d):
    j = 1.6 * math.sin(t * 37) * (0.5 + 0.5 * math.sin(t * 2.3))
    chars.LIGHT = -1

    def fig(cv):
        cv.drawPaint(P("#1c2550"))
        oval(cv, 540, 760, 620, 470, "#e4e8f6", outline=OUT, ow=8)
        oval(cv, 540, 900, 520, 300, "#c8cfe6", a=120)
        with xf(cv, 540 + j, 740, 2.5):
            chars.son(cv)
        shape(cv, ["M", -20, 1040, "Q", 540, 950 + 6 * math.sin(t * 5.2), 1100, 1040, "L", 1100, H, "L", -20, H, "Z"], "#2f4aa0", outline=OUT, ow=8)
        shape(cv, ["M", 60, 1130, "Q", 540, 1060, 1020, 1130], outline="#22387c", ow=8)
        for sgn in (-1, 1):  # fists gripping the blanket
            for k in range(4):
                rr(cv, 540 + sgn * 330 - 66 + k * 34, 992, 34, 56, 16, SKIN_KID, outline=OUT, ow=6)
        for k in range(12):
            circ(cv, 90 + k * 86, 1400 + 200 * rnd01(k), 16, "#ffd23f")

    lit(c, record(fig), radial_light("son", 120, 700, 1300, "#ffe2b0", "#2a2c58", mid="#7a6f9a"))


@shot(at("n25", "сколько") - 0.05, zoom=(1.0, 1.04))
def s_serg_ask(c, t, u, d):
    serg_shot(c, t, 2.3, 880, look=(-0.5, 0.6), mouth="talk", bg="night")


@shot(at("n25", "шесть") - 0.1, zoom=(1.0, 1.09))
def s_man_six(c, t, u, d):
    man_shot(c, t, 2.9, 860, look=(0.0, 0.0), mouth="talk", warm=0.25, glint=0.75, side=-1)


# =====================================================================
# 8. "FALSE CALL"
# =====================================================================
@shot(at("n26") - 0.03, zoom=(1.0, 1.04), tr="whipR")
def s_report(c, t, u, d):
    serg_shot(c, t, 1.9, 800, look=(0.3, 0.2), mouth="talk", radio=True)
    for k in range(3):
        r = 40 + ((t * 1.3 + k / 3) % 1.0) * 90
        c.drawArc(skia.Rect.MakeLTRB(770 - r, 1540 - r, 770 + r, 1540 + r), -60, 120, False, S(CYAN, 6, 200 * (1 - (r - 40) / 90)))
    plate(c, "СЕРЖАНТ → 112", 540, 330, 34, INK, CYAN, "mono", outline=OUT, ow=5, a=255 * ss(u, 0.2, 0.4))


@shot(at("n26", "баловался") - 0.05, zoom=(1.0, 1.12))
def s_nightstand(c, t, u, d):
    bg_nursery(c, 0, 0, dark=120)
    shadow(c, 470, 1540, 420, 60, 160)
    with xf(c, 470, 900, 2.1):
        nightstand(c, t)
    motes(c, t, 14, seed=11, color="#ffe6b0", a=80, box=(60, 300, 900, 1000), speed=6)


def check_row(c, y, s, a, ok=True):
    rr(c, 150, y - 62, 780, 124, 20, "#101c36", a=a, outline="#2b4a80", ow=4, oa=a)
    circ(c, 222, y, 36, GRN if ok else RED, a=a, outline=OUT, ow=6, oa=a)
    shape(c, ["M", 204, y, "L", 218, y + 15, "L", 242, y - 14], outline="#07260f", ow=9, oa=a)
    text(c, s, 290, y + 18, 50, "#ffffff", "xbold", "l", a=a)


@shot(at("n26", "шесть") - 0.05, zoom=(1.0, 1.05), tr="whipL")
def s_checks(c, t, u, d):
    ui_view(c, t, CYAN)
    panel(c, 90, 350, 900, 730, "ПРОВЕРКА ВЫЗОВА")
    rows = (("РЕБЁНОК — 6 ЛЕТ", at("n26", "шесть")), ("ТЕЛЕФОН — ИГРАЛ", at("n26", "шесть") + 0.35), ("СЕЙЧАС — СПИТ", at("n26", "шесть") + 0.7))
    for i, (s, t0) in enumerate(rows):
        check_row(c, 520 + i * 150, s, 255 * ss(t, t0 - 0.05, t0 + 0.12))
    stamp(c, "ЛОЖНЫЙ ВЫЗОВ?", 540, 960, t - at("n26", "всё") - 0.25, "#d3202b", rot=-5, size=84)


@shot(at("m27") - 0.03, zoom=(1.0, 1.06))
def s_marina_sure(c, t, u, d):
    marina_shot(c, t, 2.7, 820, cx=500, look=(0.25, 0.05), brow=0.55, mood="tense")


@shot(at("n28") - 0.08, zoom=(1.0, 1.04))
def s_serg_spit(c, t, u, d):
    serg_shot(c, t, 2.5, 860, look=(-0.4, 0.3), mouth="talk", brow=-0.1)


@shot(at("m29") - 0.05, zoom=(1.0, 1.08))
def s_timer(c, t, u, d):
    ui_view(c, t, RED)
    glow(c, 540, 700, 760, RED, 30 + 25 * pulse(t, 1.0))
    panel(c, 90, 350, 900, 730, "ЛИНИЯ 07 · ВЫЗОВ АКТИВЕН", RED)
    if (t * 1.0) % 1.0 < 0.6:
        circ(c, 900, 396, 14, RED)
    text(c, mmss(call_seconds(t)), 540, 700, 230, "#ffffff", "mono")
    text(c, "ВРЕМЯ ВЫЗОВА", 540, 480, 34, "#f0a0a0", "mono", ls=4)
    wave(c, 150, 900, 780, 200, t, CYAN, window=3.4)
    plate(c, "ДЫХАНИЕ", 800, 1010, 30, INK, CYAN, "mono", pad=16, a=255 * (0.55 + 0.45 * pulse(t, 0.78)))


@shot(at("m30") - 0.25, zoom=(1.0, 1.08))
def s_marina_misha(c, t, u, d):
    marina_shot(c, t, 3.5, 880, look=(0, 0.25), brow=-0.8, wide=0.8, mood="tense")


@shot(at("b_misha") - 0.3, zoom=(1.0, 1.08))
def s_boy_misha(c, t, u, d):
    boy_shot(c, t, s=2.1, cy=660, beeps=TL.beeps["b_misha"], look=(0, 0.4), wide=1.0, light=0.8, tears=0.8)
    legend(c)
    stamp(c, "ДА", 800, 480, t - at("b_misha") - BEEP_LEN - 0.12, "#1faa5c")


# =====================================================================
# 9. A MINUTE AGO — from inside the storage room
# =====================================================================
@shot(at("n31") - 0.05, zoom=(1.0, 1.05), tr="glitch", grade="flashback")
def s_boots(c, t, u, d):
    us = t - at("n31", "сержант")
    feet = []
    if us > -0.3:
        for k in range(2):
            step = (us + 0.3) / 0.56 + k * 0.5
            x = 150 + (math.floor(step) + ss(step % 1.0, 0.0, 0.45)) * 150 - k * 75
            if 250 < x < 830:
                feet.append(x)
    door_inside(c, t, 1.0, feet)


@shot(at("n31", "миша") - 0.05, zoom=(1.0, 1.1), grade="flashback")
def s_boy_freeze(c, t, u, d):
    still = t > at("n31", "и") - 0.2

    def hand(cv):  # his own hand clamped over his mouth
        with xf(cv, 30, 70, 1.0, -8):
            rr(cv, 40, -10, 120, 420, 40, "#e8862e", outline=OUT)
            rr(cv, 20, -52, 130, 120, 40, SKIN_KID, outline=OUT)
            for k in range(4):
                rr(cv, -96, -50 + k * 28, 170, 30, 15, SKIN_KID, outline=OUT, ow=5)

    boy_shot(c, 100.0 if still else t, s=2.3, cy=700, look=(-0.85, 0.0), wide=1.0, cover=0.3, mouth="flat", brow=-1.0, extra=hand)
    glow(c, -100, 900, 620, "#ffd890", 60)  # the strip under the door, off-frame left


# =====================================================================
# 10. THE CHOICE
# =====================================================================
@shot(at("n32") - 0.03, zoom=(1.0, 1.04), tr="glitch")
def s_stairs(c, t, u, d):
    stairs_view(c, t, cx=520, cy=1080, g=1.9)
    with xf(c, 250, 420, pop(u - 0.2) if u > 0.2 else 0, -4):
        plate(c, "ЭТАЖ 10 ↓", 0, 0, 44, INK, "#c8d2e0", "mono", outline=OUT, ow=6)


def _bg_radio(c):
    vgrad(c, "#2a3a64", "#0a0e1a", 0, H)
    glow(c, 540, 760, 820, "#4fd0ff", 60)
    skin, navy = "#e9bd98", "#1c2742"
    rr(c, 330, 1100, 620, 1000, 80, navy, outline=OUT, ow=10)  # sleeve
    rr(c, 300, 1060, 680, 110, 30, "#27345a", outline=OUT, ow=10)
    rr(c, 250, 700, 150, 300, 60, skin, outline=OUT, ow=10)  # thumb side of the palm
    line(c, 350, 420, 350, 250, OUT, 30)
    line(c, 350, 420, 350, 250, "#2a2d36", 16)
    rr(c, 290, 400, 500, 760, 44, "#15171d", outline=OUT, ow=10)
    rr(c, 300, 410, 480, 120, 36, "#ffffff", a=12)
    rr(c, 330, 440, 420, 130, 14, "#2d3440", outline=OUT, ow=6)
    for y in range(980, 1120, 34):
        line(c, 340, y, 660, y, "#0a0b0f", 10)
    for k in range(4):  # fingers wrapped round the right edge
        rr(c, 700, 640 + k * 108, 170, 94, 46, skin, outline=OUT, ow=10)
        line(c, 740, 668 + k * 108, 740, 706 + k * 108, "#b98f76", 5)


@shot(at("n32", "гудков") - 0.05, zoom=(1.0, 1.06))
def s_radio(c, t, u, d):
    blit(c, cached("bg_radio", _bg_radio))
    text(c, "ОПЕРАТОР 112", 540, 520, 40, CYAN, "mono")
    lvl = 0.3 + 0.7 * talk(t)
    for k in range(7):
        h = 30 + 170 * abs(noise1(t * 9, k * 1.7)) * (0.4 + 0.6 * pulse(t, 0.9))
        rr(c, 352 + k * 44, 800 - h / 2, 26, h, 10, CYAN)
    circ(c, 640, 1090, 16, "#ff4b3b" if (t * 2) % 1 < 0.6 else "#5a1a16", outline=OUT, ow=5)
    us = t - at("n32", "гудков") - 0.3
    if us > 0:
        with xf(c, 800, 380, pop(us), 6):
            w = plate(c, "ГУДКИ", 0, 0, 60, "#7f93b8", INK, outline=OUT, ow=6)
            line(c, -w / 2 - 14, 8, w / 2 + 14, -8, RED, 12)


@shot(at("n32", "вернуть") - 0.05, zoom=(1.0, 1.1))
def s_scream(c, t, u, d):
    boy_shot(c, t, s=2.6, cy=740, look=(-0.3, 0.1), wide=1.0, cover=0.3, mouth="flat", brow=-1.0, tears=1.0)
    us = t - at("n32", "крик")
    if us > 0:
        tint(c, RED, 70 * math.exp(-us / 0.3))
        stamp(c, "КРИК", 540, 480, us, "#d3202b", rot=-4, size=190)


@shot(at("n32", "а") - 0.05, zoom=(1.0, 1.05), tr="whipL")
def s_man_hall(c, t, u, d):
    k = ss(t, at("n32", "он") - 0.2, at("n32", "он") + 0.5)
    man_shot(c, t, 1.9, 880, look=(lerp(-0.8, 0.0, k), lerp(0.0, 0.6, k)), mouth="flat", squint=0.45 * k, warm=0.22, glint=0.7, side=-1)


@shot(at("n32", "полиция") - 0.05, zoom=(1.0, 1.08))
def s_thinks(c, t, u, d):
    k = ss(t, at("n32", "значит") + 0.3, at("n32", "значит") + 1.2)
    man_shot(c, t, 2.5, 980, look=(0.9 * k, 0.25 * (1 - k)), mouth="flat", squint=0.5, warm=0.2, glint=0.8, side=-1, brow=0.5 * k)
    cards = (("ДЕТСКИЙ ВЫЗОВ", at("n32", "полиция"), "#27345a", "#ffffff"), ("СЫН СПИТ", at("n32", "его"), "#27345a", "#ffffff"),
             ("ЗВОНИЛ НЕ СЫН", at("n32", "значит"), "#d3202b", "#ffffff"))
    for i, (s, t0, bg, fg) in enumerate(cards):
        if t > t0:
            with xf(c, 540, 400 + i * 104, pop(t - t0)):
                plate(c, s, 0, 0, 58, fg, bg, outline=OUT, ow=7)
            if i:
                poly(c, [(520, 334 + i * 104), (560, 334 + i * 104), (540, 356 + i * 104)], "#ffffff")


DIV = [(640, -20), (600, 300), (630, 520), (560, 800), (590, 1040), (510, 1340), (540, 1600), (460, 1960)]


def split(c, left, right):
    pl = skia.Path()
    pl.moveTo(-20, -20)
    for q in DIV:
        pl.lineTo(*q)
    pl.lineTo(-20, 1960)
    pl.close()
    c.save()
    c.clipPath(pl, True)
    left()
    c.restore()
    pr = skia.Path()
    pr.moveTo(W + 20, -20)
    for q in DIV:
        pr.lineTo(*q)
    pr.lineTo(W + 20, 1960)
    pr.close()
    c.save()
    c.clipPath(pr, True)
    right()
    c.restore()
    pd = skia.Path()
    pd.moveTo(*DIV[0])
    for q in DIV[1:]:
        pd.lineTo(*q)
    c.drawPath(pd, S(OUT, 26))
    c.drawPath(pd, S("#ffffff", 10))


def _corr_side(c):
    vgrad(c, "#2e161a", "#0c0608", 0, H)
    for x in range(560, W + 40, 96):
        rr(c, x, 0, 48, 1110, 0, "#000000", a=40)
    glow(c, 760, 500, 720, RED, 46)
    rr(c, 900, 430, 240, 680, 4, "#0c0a0d", outline=OUT, ow=8)
    rr(c, 924, 470, 190, 280, 4, outline="#1a1418", ow=5)
    circ(c, 928, 790, 12, "#8a7a4a", outline=OUT, ow=4)
    c.drawRect(skia.Rect.MakeLTRB(0, 1110, W, H), P("#0a0506"))
    line(c, 0, 1110, W, 1110, OUT, 8)
    glow(c, 990, 1130, 200, "#ffd890", 46, ry=30)  # light from under the storage-room door


def corridor_side(c, t, turn):
    blit(c, cached("corr_side", _corr_side))
    chars.LIGHT = -1

    def fig(cv):
        with xf(cv, 730 + 14 * turn, 690, 1.15):
            chars.robe_man(cv, look=(lerp(-0.6, 1.0, turn), 0.1), mouth="flat", squint=0.4, glint=0.8, brow=0.4 * turn, tilt=5 * turn)

    lit(c, record(fig), side_light("corr", 540, W, "#ffd0b0", "#4a2a30"), rim=(-10, -2, RED, 0.45))


@shot(at("n33") - 0.03, zoom=(1.0, 1.04), tr="flash")
def s_split1(c, t, u, d):
    turn = ss(t, at("n33", "а") - 0.2, at("n33", "промолчать"))
    split(c, lambda: stairs_view(c, t, cx=300, cy=760, tone="#16264a"), lambda: corridor_side(c, t, turn))
    plate(c, "СЕРЖАНТ", 250, 450, 34, INK, CYAN, "mono", outline=OUT, ow=5)
    plate(c, "КЛАДОВКА", 940, 440, 30, "#ffffff", "#d3202b", "mono", pad=14, outline=OUT, ow=5)
    us = t - at("n33", "стальная")
    if us > 0:
        with xf(c, 470, 1020, 0.8 * pop(us), -3):
            rr(c, -150, -60, 300, 120, 12, "#8d94a6", outline=OUT, ow=8)
            rr(c, -140, -50, 280, 40, 8, "#ffffff", a=60)
            for x in (-126, 126):
                for y in (-38, 38):
                    circ(c, x, y, 8, "#5a6070", outline=OUT, ow=3)
            text(c, "СТАЛЬ", 0, 22, 60, INK, "black")
    us = t - at("n33", "два")
    if us > -0.3:
        for k in range(2):
            a = 255 * ss(us, -0.3 + k * 0.25, -0.15 + k * 0.25)
            with xf(c, 830 + k * 66, 1060 - k * 16, 1.0, 62):
                rr(c, -15, -34, 30, 52, 14, YEL, a=a, outline=OUT, ow=5, oa=a)
                rr(c, -12, 24, 24, 20, 9, YEL, a=a, outline=OUT, ow=5, oa=a)
    if us > 0:
        with xf(c, 860, 960, pop(us), -4):
            plate(c, "2 ШАГА", 0, 0, 58, INK, YEL, outline=OUT, ow=7)


def street_leave(c, t):
    backdrop(c, "street", _bg_street)
    fl = (t * 3.5) % 1.0 < 0.5
    x = lerp(300, -460, ss(t, at("n33", "наряд"), at("n33", "наряд") + 2.4))
    glow(c, x, 800, 620, "#ff3b30" if fl else "#3d7bff", 120)
    with xf(c, x, 1100, 1.05, sx=-1.05, sy=1.05):
        chars.patrol_car(c, 1.0 if fl else 0.0)


@shot(at("n33", "промолчать") - 0.05, zoom=(1.0, 1.05))
def s_split2(c, t, u, d):
    fade = ss(t, at("n33", "миши") - 0.2, end("n33"))

    def right():
        c.drawPaint(P("#030407"))
        with layer(c, 1 - fade):
            boy_shot(c, t, s=1.5, cy=620, cx=810, look=(-0.6, 0.1), wide=1.0, cover=0.4, mouth="flat", brow=-1.0, tears=1.0)
        plate(c, "К УТРУ", 830, 420, 34, "#ffffff", "#d3202b", "mono", outline=OUT, ow=5, a=255 * ss(t, at("n33", "к") - 0.1, at("n33", "к") + 0.15))

    split(c, lambda: street_leave(c, t), right)


@shot(at("n34") - 0.05, zoom=(1.0, 1.06))
def s_lightout(c, t, u, d):
    tg = at("n34", "гаснет")
    k = ss(u, 0.15, 0.9)
    light = 1.0 if t < tg else max(0.0, 1 - (t - tg) / 0.1)
    door_inside(c, t, light, feet=(lerp(900, 480, k), lerp(1010, 610, k)))


# =====================================================================
# 11. THE CUT
# =====================================================================
@shot(at("n34", "марина") - 0.03, zoom=(1.0, 1.06), tr="flash")
def s_shout(c, t, u, d):
    us = t - at("m35")
    on = 0 <= us < 0.85
    sx, sy = (int(9 * math.sin(t * 71)), int(7 * math.sin(t * 53))) if on else (0, 0)
    c.save()
    c.translate(sx, sy)
    marina_shot(c, t, 3.0 if us < 0 else 3.3, 790, look=(0, 0.1), brow=-0.9, wide=1.0,
                mouth="shout" if on else ("o" if us >= 0.85 else "flat"), mood="tense")
    c.restore()
    if on:
        tint(c, RED, 60 * math.exp(-us / 0.25))
        for k in range(14):
            a = math.radians(k * 360 / 14 + 8)
            r0, r1 = 520 + 60 * rnd(k), 1100
            line(c, 540 + r0 * math.cos(a), 790 + r0 * math.sin(a) * 1.4, 540 + r1 * math.cos(a), 790 + r1 * math.sin(a) * 1.4, "#ffffff", 14, a=200)


@shot(at("n36") - 0.03, zoom=(1.0, 1.04))
def s_line(c, t, u, d):
    busy = t >= T_BUSY
    ui_view(c, t, RED if busy else CYAN)
    panel(c, 90, 350, 900, 730, "ЛИНИЯ 07 · ТРУБКА", RED if busy else CYAN)
    wave(c, 130, 730, 820, 420, t, RED if busy else CYAN, window=2.6, lw=7)
    ug = t - T_GASP
    if 0 < ug and not busy:
        plate(c, "ВДОХ", 540, 500, 60, INK, CYAN, outline=OUT, ow=6, a=255 * ss(ug, 0, 0.12))
    if busy:
        plate(c, "КОРОТКИЕ ГУДКИ", 540, 500, 54, "#ffffff", "#d3202b", outline=OUT, ow=6)


@shot(T_ENDED - 0.05, zoom=(1.06, 1.0), tr="glitch")
def s_ended(c, t, u, d):
    dim = 1 - 0.7 * ss(t, T_DEAD + 0.3, at("endcard"))
    ui_view(c, t, RED, slump=ss(t, T_ENDED + 0.6, T_DEAD + 0.8))
    glow(c, 540, 700, 760, RED, 60 * dim)
    panel(c, 90, 350, 900, 730, "ЛИНИЯ 07", RED)
    text(c, "ВЫЗОВ", 540, 560, 120, RED, "black")
    text(c, "ЗАВЕРШЁН", 540, 690, 120, RED, "black")
    text(c, mmss(call_seconds(t)), 540, 790, 60, "#f0a0a0", "mono")
    wave(c, 150, 850, 780, 60, t, RED)
    x = ss(t, at("n36", "перезвонить"), at("n36", "перезвонить") + 0.15)
    rr(c, 200, 910, 680, 120, 24, "#232a3a", a=255 * x, outline=OUT, ow=7, oa=255 * x)
    text(c, "ПЕРЕЗВОНИТЬ", 540, 992, 62, "#5c6680", "black", a=255 * x)
    xx = ss(t, at("n36", "некуда"), at("n36", "некуда") + 0.15)
    if xx > 0:
        line(c, 240, 970, 240 + 600 * xx, 970, RED, 14)
    tint(c, "#000000", 255 * (1 - dim) * 0.8)


@shot(at("endcard"), zoom=(1.0, 1.03), tr="dip")
def s_endcard(c, t, u, d):
    blit(c, cached("door_dark", _door_dark))
    tint(c, "#000000", 120)
    glow(c, 540, 1016, 430, "#5a6aa0", 30 + 14 * pulse(t, 3.2), ry=36)  # where the strip of light was
    a = 255 * ss(u, 0.15, 0.6)
    glow(c, 540, 860, 800, YEL, 22 * a / 255)
    plate(c, "ЧАСТЬ 1", 540, 640, 46, "#000000", YEL, "mono", a=a, ls=6)
    text(c, "ОН УСПЕЛ", 540, 820, 128, "#ffffff", "black", a=a)
    text(c, "КРИКНУТЬ?", 540, 960, 128, YEL, "black", a=a)
    a2 = 255 * ss(u, 1.2, 1.7)
    line(c, 340, 1040, 740, 1040, "#3a3f4c", 4, a=a2)
    text(c, "ПРОДОЛЖЕНИЕ — В ЧАСТИ 2", 540, 1110, 36, "#9aa3b8", "mono", a=a2, ls=2)


SHOTS.sort(key=lambda s: s["t0"])
for i, s in enumerate(SHOTS):
    s["t1"] = SHOTS[i + 1]["t0"] if i + 1 < len(SHOTS) else TL.total
