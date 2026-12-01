"""Shots for parts 6–11 (floor and door → the cut) and the end card."""
from scenes_a import *
from scenes_a import _bg_store, _bg_street


# =====================================================================
# 6. FLOOR AND DOOR
# =====================================================================
def _bg_tower(c):
    grad(c, 0, 0, W, H, "#141a38", "#070912")
    rr(c, 250, 330, 580, 1700, 6, "#1a2038", outline=OUT, ow=8)
    rs = random.Random(16)
    for fl in range(16):
        y = 350 + fl * 74
        line(c, 250, y + 70, 830, y + 70, "#0f1326", 5)
        for k in range(6):
            rr(c, 282 + k * 90, y + 12, 58, 46, 3, "#ffd27a" if rs.random() < 0.13 else "#0a0d1c")


@shot(at("n19") - 0.03, zoom=(1.0, 1.08))
def s_tower(c, t, u, d):
    blit(c, cached("bg_tower", _bg_tower))
    fl = (t * 3.5) % 1.0 < 0.5
    glow(c, 540, 1650, 800, "#ff3b30" if fl else "#3d7bff", 110, PLUS)
    n = int(clamp(u / 1.0) * 16)
    for k in range(n):
        y = 350 + (15 - k) * 74
        text(c, str(k + 1), 205, y + 52, 38, YEL if k == n - 1 else "#7f93b8", "mono", "r")
        line(c, 216, y + 40, 244, y + 40, YEL, 4, a=160)
    if u > 0.25:
        with xf(c, 760, 430, pop(u - 0.25), 5):
            plate(c, "16 ЭТАЖЕЙ", 0, 0, 62, INK, YEL, outline=OUT, ow=7)


def led(c, x, y, w, h, s, colr="#ffb030", size=None, arrow=True):
    rr(c, x, y, w, h, 18, "#07080b", outline=OUT, ow=8)
    rr(c, x + 10, y + 10, w - 20, h - 20, 12, outline="#2a2f3c", ow=4)
    size = size or h * 0.72
    glow(c, x + w / 2, y + h / 2, h * 0.9, colr, 70, PLUS)
    text(c, s, x + w / 2 + (size * 0.22 if arrow else 0), y + h / 2 + size * 0.36, size, colr, "mono")
    if arrow:
        ax, ay = x + w / 2 - tw(s, size, "mono") / 2 - size * 0.12, y + h / 2
        poly(c, [(ax - size * 0.2, ay + size * 0.2), (ax, ay - size * 0.22), (ax + size * 0.2, ay + size * 0.2)], colr)


def _bg_lift(c):
    grad(c, 0, 0, W, H, "#454c5e", "#1b1f2a")
    for x in (120, 960):
        line(c, x, 0, x, H, "#20242f", 10)
    line(c, 540, 470, 540, H, "#2a2f3c", 8)
    rr(c, 60, 1010, 960, 26, 12, "#8d94a6", outline=OUT, ow=6)
    grad(c, 0, 0, W, 520, "#0a0c12", "#0a0c12", 170, 0)


@shot(at("n19", "сержант") - 0.05, zoom=(1.0, 1.04))
def s_lift(c, t, u, d):
    jy = 2.5 * math.sin(t * 23) * (0.5 + 0.5 * math.sin(t * 3))
    c.save()
    c.translate(0, jy)
    blit(c, cached("bg_lift", _bg_lift))
    led(c, 390, 320, 300, 130, str(1 + int(u / d * 4.99)))
    glow(c, 540, 520, 700, "#fff3d0", 50, PLUS)
    with xf(c, 540, 850, 1.75):
        chars.sergeant(c, look=(0.1, -0.7), blink=blink(t, 2.0), radio=True)
    c.restore()


@shot(at("m20") - 0.03, zoom=(1.0, 1.04))
def s_marina_lift(c, t, u, d):
    marina_shot(c, t, 2.2, 800, look=(0, 0.1), brow=-0.35)


T5, T8, T11 = at("n21", "пятый"), at("n21", "восьмой"), at("n21", "одиннадцатый")


def floor_at(t):
    if t < T5:
        return lerp(2, 5, ss(t, T5 - 0.5, T5))
    if t < T8:
        return lerp(5, 8, ss(t, T8 - 0.55, T8 - 0.05))
    return lerp(8, 11, ss(t, T11 - 0.55, T11 - 0.05))


@shot(at("n21") - 0.03, zoom=(1.0, 1.05))
def s_floors(c, t, u, d):
    c.drawPaint(P("#101319"))
    grad(c, 0, 0, W, H, "#2a2f3c", "#0c0e14")
    ub = t - at("b_floor")
    hit = ub >= 0
    f = floor_at(t)
    moving = abs(f - round(f)) > 0.02
    led(c, 140, 350, 800, 520, str(int(round(f))), GRN if hit else "#ffb030", size=400, arrow=moving)
    panel(c, 140, 910, 800, 180, None, GRN if hit else CYAN)
    wave(c, 180, 1000, 720, 120, t, GRN if hit else CYAN)
    for k, tq in enumerate((at("n21", "тихо"), at("n21", "тихо", 2))):
        nxt = (T8, T11)[k] - 0.55
        if tq <= t < nxt:
            plate(c, "ТИХО", 780, 400, 44, "#c8d2e0", "#2a3040", "mono", outline=OUT, ow=5, a=255 * ss(t, tq, tq + 0.1))
    if hit:
        tint(c, "#bdf7c6", 90 * max(0, 1 - ub / 0.5), PLUS)
        stamp(c, "11 ЭТАЖ", 540, 900, ub - BEEP_LEN - 0.1, "#1faa5c", rot=-5, size=112)


def _bg_corridor(c):
    grad(c, 0, 0, W, 1060, "#3a3644", "#22202a")
    grad(c, 0, 1060, W, 860, "#17161d", "#08080b")
    line(c, 0, 1060, W, 1060, OUT, 8)
    glow(c, 540, 330, 620, "#ffe8b0", 90)
    rr(c, 440, 318, 200, 30, 12, "#fff3c8", outline=OUT, ow=6)
    for i in range(4):
        x = 52 + i * 250
        rr(c, x - 12, 488, 250 - 26, 580, 6, "#1a1820", outline=OUT, ow=6)
        rr(c, x, 500, 200, 560, 4, ("#4a3327", "#3c4438", "#4a2626", "#39384a")[i], outline=OUT, ow=7)
        rr(c, x + 24, 530, 152, 200, 4, outline=OUT, ow=4, oa=120)
        rr(c, x + 24, 770, 152, 250, 4, outline=OUT, ow=4, oa=120)
        circ(c, x + 172, 790, 10, "#c9a24a", outline=OUT, ow=4)
        rr(c, x + 60, 440, 80, 44, 8, "#c9a24a", outline=OUT, ow=5)
        text(c, str(41 + i), x + 100, 474, 32, INK, "black")


@shot(at("n22") - 0.03, zoom=(1.0, 1.05))
def s_doors(c, t, u, d):
    blit(c, cached("bg_corridor", _bg_corridor))
    k = int(clamp((t - at("n22", "сержант")) / 0.32, -1, 3.99)) if t >= at("n22", "сержант") else -1
    for i in range(4):
        x = 52 + i * 250
        if i == k:
            rr(c, x - 6, 494, 212, 572, 8, outline=YEL, ow=9)
            glow(c, x + 100, 760, 300, YEL, 60, PLUS)
    with xf(c, 540, 380, pop(u)):
        plate(c, "11 ЭТАЖ · 4 КВАРТИРЫ", 0, -80, 38, INK, YEL, "mono", outline=OUT, ow=6)


TD = [at("n22", "первая"), at("n22", "вторая"), at("n22", "третья")]


@shot(TD[0] - 0.12, zoom=(1.0, 1.04))
def s_bell(c, t, u, d):
    i = sum(1 for x in TD if t >= x - 0.12) - 1
    slide = (1 - ss(t, TD[i] - 0.12, TD[i] + 0.06)) * 260
    ub = t - at("b_door")
    hit = ub >= 0
    c.save()
    c.translate(slide, 0)
    c.drawPaint(P(("#4a3327", "#3c4438", "#4a2626")[i]))
    grad(c, 0, 0, W, H, "#000000", "#000000", 0, 150)
    rr(c, 90, 330, 600, 520, 10, outline=OUT, ow=8, oa=150)
    rr(c, 90, 930, 600, 800, 10, outline=OUT, ow=8, oa=150)
    rr(c, 250, 440, 280, 170, 22, "#c9a24a", outline=OUT, ow=8)
    text(c, str(41 + i), 390, 574, 132, INK, "black")
    press = clamp(1 - abs(t - TD[i] - 0.08) / 0.16)
    bx, by = 850, 720
    rr(c, bx - 90, by - 130, 180, 260, 26, "#d8d2c4", outline=OUT, ow=8)
    glow(c, bx, by, 190, GRN if hit else "#ffcf70", 150 * (press if not hit else 1), PLUS)
    circ(c, bx, by, 52, mixc("#8a8478", "#fff3c8", press), outline=OUT, ow=8)
    with xf(c, bx + 10 + 26 * (1 - press), by + 16 + 40 * (1 - press), 1.45, -30):
        chars.point_hand(c, skin="#e9bd98", sleeve="#1c2742", cuff="#27345a")
    c.restore()
    tq = [at("n22", "тихо"), at("n22", "тихо", 2), 1e9][i]
    if t >= tq:
        plate(c, "ТИХО", 390, 730, 50, "#c8d2e0", "#2a3040", "mono", outline=OUT, ow=5, a=255 * ss(t, tq, tq + 0.1))
    panel(c, 90, 970, 560, 120, None, GRN if hit else CYAN)
    wave(c, 120, 1030, 500, 80, t, GRN if hit else CYAN, window=2.0, n=100)
    if hit:
        tint(c, "#bdf7c6", 90 * max(0, 1 - ub / 0.5), PLUS)
        stamp(c, "КВ. 43", 420, 820, ub - BEEP_LEN - 0.1, "#1faa5c", rot=-6, size=118)


def hall_bg(c, warm=1.0):
    grad(c, 0, 0, W, H, mixc("#141018", "#5a3d26", warm), mixc("#08070a", "#1c120c", warm))
    glow(c, 540, 520, 900, "#ffc070", 110 * warm)
    rr(c, 60, 300, 26, 1700, 4, "#0e0b0d", a=160)
    rr(c, 994, 300, 26, 1700, 4, "#0e0b0d", a=160)


@shot(at("n23") - 0.03, zoom=(1.0, 1.06))
def s_door_open(c, t, u, d):
    o = ss(u, 0.12, 0.42)
    c.drawPaint(P("#0a090c"))
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(140, 300, 940, H))
    hall_bg(c)
    with layer(c):
        with xf(c, 600, 800, 1.7):
            chars.robe_man(c)
        tint(c, "#0b0709", 235)
    c.restore()
    edge = lerp(940, 330, o)
    rr(c, 130, 290, edge - 130, 1700, 4, "#4a2626", outline=OUT, ow=10)
    grad(c, 130, 290, max(edge - 130, 1), 1700, "#000000", "#000000", 60, 190)
    if edge > 420:
        rr(c, 250, 440, 280, 170, 22, "#c9a24a", outline=OUT, ow=8)
        text(c, "43", 390, 574, 132, INK, "black")
    rr(c, 60, 250, 80, 1800, 0, "#16141a")
    rr(c, 940, 250, 80, 1800, 0, "#16141a", outline=OUT, ow=8)
    glow(c, 760, 760, 800, "#ffc070", 90 * o, PLUS)


@shot(at("n24") - 0.03, zoom=(1.0, 1.08))
def s_gap_face(c, t, u, d):
    hall_bg(c)
    with layer(c):
        with xf(c, 620, 860, 3.3):
            chars.robe_man(c, look=(-0.25, 0.05), blink=blink(t, 2.2) * 0, mouth="smile", glint=0.5)
        sh = skia.GradientShader.MakeLinear([(300, 0), (1080, 0)], [col("#3a2a2a"), col("#ffffff")])
        c.drawPaint(skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kModulate))
    rr(c, -40, -40, 520, H + 80, 0, "#3a1e1e", outline=OUT, ow=12)
    grad(c, 0, 0, 480, H, "#000000", "#000000", 170, 60, horiz=True)


# =====================================================================
# 7. THE OWNER
# =====================================================================
def man_shot(c, t, s=1.8, cy=820, cx=540, look=(0, 0), mouth="smile", squint=0.0, warm=1.0, glint=0.35, brow=0.0, side=None):
    hall_bg(c, warm)
    with layer(c):
        with xf(c, cx, cy + 1.2 * math.sin(t * 1.1), s):
            mo = talk(t)
            if mouth == "talk":
                chars.robe_man(c, look, blink(t, 2.2), brow, "open" if mo > 0.12 else "smile", mo, glint=glint, squint=squint)
            else:
                chars.robe_man(c, look, blink(t, 2.2), brow, mouth, 0, glint=glint, squint=squint)
        if side is not None:  # half-lit face
            a, b = ((0, 0), (W, 0))
            cols = [col("#ffe2b8"), col("#241a22")] if side > 0 else [col("#241a22"), col("#ffe2b8")]
            c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([a, b], cols, [0.25, 0.75]), BlendMode=skia.BlendMode.kModulate))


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
        with xf(c, 548, 840 + 2.5 * 40 + (1 - k) * 700, 1.55, 4):
            chars.point_hand(c, skin="#e8c4a6", sleeve="#5c2132", cuff="#7c3145")


def _bg_nursery(c):
    grad(c, 0, 0, W, H, "#101a3e", "#070a1a")
    rr(c, 620, 330, 330, 300, 8, "#0a1030", outline=OUT, ow=8)  # window
    line(c, 785, 330, 785, 630, OUT, 8)
    circ(c, 870, 410, 30, "#dfe6ff", a=200)
    for i, (x, y, r) in enumerate(((150, 400, 44), (300, 360, 30))):
        with xf(c, x, y, 1.0, 12 * i):
            rr(c, -r, -r * 1.3, r * 2, r * 2.6, 6, ("#2a3a7a", "#5a2a5a")[i], outline=OUT, ow=6)
            circ(c, 0, 0, r * 0.5, ("#ffd23f", "#8fd0ff")[i], a=200)
    grad(c, 0, 1120, W, 800, "#0b1026", "#05060e")
    line(c, 0, 1120, W, 1120, OUT, 8)


def nightstand(c, t, s=1.0):
    """Nightstand with a star night-light and a charger whose plug is lying free."""
    rr(c, -150, 0, 300, 300, 10, "#3a2a22", outline=OUT, ow=7)
    rr(c, -126, 36, 252, 96, 6, outline=OUT, ow=5, oa=160)
    circ(c, 0, 84, 11, "#c9a24a", outline=OUT, ow=4)
    rr(c, -170, -22, 340, 30, 8, "#4a362b", outline=OUT, ow=7)
    lit = 0.9 + 0.1 * math.sin(t * 2.1)
    glow(c, -70, -110, 430, "#ffcf80", 200 * lit, PLUS)
    rr(c, -98, -40, 56, 20, 6, "#c9c2b0", outline=OUT, ow=5)
    with xf(c, -70, -112, 1.0, 8):
        pts = []
        for k in range(10):
            a = math.radians(-90 + k * 36)
            r = 70 if k % 2 == 0 else 32
            pts.append((r * math.cos(a), r * math.sin(a)))
        poly(c, pts, "#ffe9a8", outline=OUT, ow=6)
    # wall socket, cable, empty plug end
    rr(c, 196, -250, 70, 70, 12, "#d8d2c4", outline=OUT, ow=6)
    rr(c, 212, -236, 38, 44, 6, "#f4f1e8", outline=OUT, ow=5)
    shape(c, "M 232 -192 C 240 -80 150 -70 110 -40 C 80 -18 40 -36 62 -30", outline=OUT, ow=11)
    shape(c, "M 232 -192 C 240 -80 150 -70 110 -40 C 80 -18 40 -36 62 -30", outline="#e8e4da", ow=5)
    rr(c, 42, -40, 26, 16, 4, "#e8e4da", outline=OUT, ow=4)


def bed(c, t, s=1.0):
    rr(c, 0, -210, 60, 420, 18, "#3a2a22", outline=OUT, ow=7)
    rr(c, 30, 20, 720, 150, 16, "#d8dcea", outline=OUT, ow=7)
    rr(c, 60, -70, 250, 120, 50, "#f1f3fa", outline=OUT, ow=7)
    with xf(c, 196, -66, 0.62, -90):
        chars.son(c)
    br = 5 * math.sin(t * 5.2)  # breathing too fast for someone asleep
    shape(c, ["M", 300, -6, "Q", 500, -96 - br, 760, -30, "L", 770, 180, "L", 290, 180, "Z"], "#2f4aa0", outline=OUT, ow=7)
    for k in range(7):
        circ(c, 350 + k * 60, 70 + 34 * rnd(k), 9, "#ffd23f")


@shot(at("n25", "детская") - 0.05, zoom=(1.0, 1.06))
def s_nursery(c, t, u, d):
    blit(c, cached("bg_nursery", _bg_nursery))
    with xf(c, 190, 940, 0.95):
        nightstand(c, t)
    with xf(c, 330, 1010, 1.0):
        bed(c, t)
    tint(c, "#05071a", 90 * (1 - ss(t, at("n25", "ночник") - 0.1, at("n25", "ночник") + 0.25)), skia.BlendMode.kSrcOver)


@shot(at("n25", "в", 2) - 0.05, zoom=(1.0, 1.1))
def s_son(c, t, u, d):
    c.drawPaint(P("#1c2550"))
    oval(c, 540, 760, 620, 470, "#e4e8f6", outline=OUT, ow=8)
    j = 1.6 * math.sin(t * 37) * (0.5 + 0.5 * math.sin(t * 2.3))
    with layer(c):
        with xf(c, 540 + j, 740, 2.5):
            chars.son(c)
        shape(c, ["M", -20, 1040, "Q", 540, 950 + 6 * math.sin(t * 5.2), 1100, 1040, "L", 1100, H, "L", -20, H, "Z"], "#2f4aa0", outline=OUT, ow=8)
        for sgn in (-1, 1):  # fists gripping the blanket
            for k in range(4):
                rr(c, 540 + sgn * 330 - 66 + k * 34, 992, 34, 56, 16, SKIN_KID, outline=OUT, ow=6)
        for k in range(9):
            circ(c, 120 + k * 110, 1500 + 80 * rnd(k), 16, "#ffd23f")
        sh = skia.GradientShader.MakeRadial((120, 700), 1300, [col("#ffe2b0"), col("#7a6f9a"), col("#2a2c58")], [0.0, 0.5, 1.0])
        c.drawPaint(skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kModulate))


SKIN_KID = "#f1c9a5"


def serg_shot(c, t, s=2.3, cy=860, look=(0, 0), mouth="flat", bg="hall", radio=False, brow=0.2, cx=540):
    if bg == "night":
        blit(c, cached("bg_nursery", _bg_nursery))
        tint(c, "#04050c", 150, skia.BlendMode.kSrcOver)
    else:
        hall_bg(c, 0.8)
    with layer(c):
        with xf(c, cx, cy + 1.2 * math.sin(t * 1.2), s):
            mo = talk(t)
            chars.sergeant(c, look, blink(t, 0.9), brow, "open" if mouth == "talk" else mouth, mo, radio=radio)
        if bg == "night":
            sh = skia.GradientShader.MakeRadial((120, 900), 1300, [col("#ffe2b0"), col("#6a6088"), col("#262848")], [0.0, 0.5, 1.0])
            c.drawPaint(skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kModulate))


@shot(at("n25", "сколько") - 0.05, zoom=(1.0, 1.04))
def s_serg_ask(c, t, u, d):
    serg_shot(c, t, 2.3, 880, look=(-0.5, 0.6), mouth="talk", bg="night")


@shot(at("n25", "шесть") - 0.1, zoom=(1.0, 1.09))
def s_man_six(c, t, u, d):
    man_shot(c, t, 2.9, 860, look=(0.0, 0.0), mouth="talk", warm=0.25, glint=0.75, side=-1)


# =====================================================================
# 8. "FALSE CALL"
# =====================================================================
@shot(at("n26") - 0.03, zoom=(1.0, 1.04))
def s_report(c, t, u, d):
    serg_shot(c, t, 1.9, 800, look=(0.3, 0.2), mouth="talk", radio=True)
    for k in range(3):
        r = 40 + ((t * 1.3 + k / 3) % 1.0) * 90
        c.drawArc(skia.Rect.MakeLTRB(790 - r, 1010 - r, 790 + r, 1010 + r), -60, 120, False, S(CYAN, 6, 200 * (1 - (r - 40) / 90)))
    plate(c, "СЕРЖАНТ → 112", 540, 330, 34, INK, CYAN, "mono", outline=OUT, ow=5, a=255 * ss(u, 0.2, 0.4))


@shot(at("n26", "баловался") - 0.05, zoom=(1.0, 1.12))
def s_nightstand(c, t, u, d):
    blit(c, cached("bg_nursery", _bg_nursery))
    tint(c, "#04050c", 110, skia.BlendMode.kSrcOver)
    with xf(c, 470, 900, 2.1):
        nightstand(c, t)


def check_row(c, y, s, a, ok=True):
    rr(c, 150, y - 62, 780, 124, 20, "#101c36", a=a, outline="#2b4a80", ow=4, oa=a)
    circ(c, 222, y, 36, GRN if ok else RED, a=a, outline=OUT, ow=6)
    shape(c, ["M", 204, y, "L", 218, y + 15, "L", 242, y - 14], outline="#07260f", ow=9, oa=a)
    text(c, s, 290, y + 18, 50, "#ffffff", "xbold", "l", a=a)


@shot(at("n26", "шесть") - 0.05, zoom=(1.0, 1.05))
def s_checks(c, t, u, d):
    c.drawPaint(P("#070a12"))
    glow(c, 540, 700, 900, "#2f6fd8", 50)
    panel(c, 90, 350, 900, 730, "ПРОВЕРКА ВЫЗОВА")
    rows = (("РЕБЁНОК — 6 ЛЕТ", at("n26", "шесть")), ("ТЕЛЕФОН — ИГРАЛ", at("n26", "шесть") + 0.35), ("СЕЙЧАС — СПИТ", at("n26", "шесть") + 0.7))
    for i, (s, t0) in enumerate(rows):
        check_row(c, 520 + i * 150, s, 255 * ss(t, t0 - 0.05, t0 + 0.12))
    stamp(c, "ЛОЖНЫЙ ВЫЗОВ?", 540, 960, t - at("n26", "всё") - 0.25, "#d3202b", rot=-5, size=84)


@shot(at("m27") - 0.03, zoom=(1.0, 1.06))
def s_marina_sure(c, t, u, d):
    marina_shot(c, t, 2.7, 820, look=(0.25, 0.05), brow=0.55)


@shot(at("n28") - 0.08, zoom=(1.0, 1.04))
def s_serg_spit(c, t, u, d):
    serg_shot(c, t, 2.5, 860, look=(-0.4, 0.3), mouth="talk", brow=-0.1)


@shot(at("m29") - 0.05, zoom=(1.0, 1.08))
def s_timer(c, t, u, d):
    c.drawPaint(P("#070a12"))
    glow(c, 540, 700, 900, RED, 40 + 25 * pulse(t, 1.0), PLUS)
    panel(c, 90, 350, 900, 730, "ЛИНИЯ 07 · ВЫЗОВ АКТИВЕН", RED)
    if (t * 1.0) % 1.0 < 0.6:
        circ(c, 900, 396, 14, RED)
    text(c, mmss(call_seconds(t)), 540, 700, 230, "#ffffff", "mono")
    text(c, "ВРЕМЯ ВЫЗОВА", 540, 480, 34, "#f0a0a0", "mono", ls=4)
    wave(c, 150, 900, 780, 200, t, CYAN, window=3.4)
    plate(c, "ДЫХАНИЕ", 800, 1010, 30, INK, CYAN, "mono", pad=16, a=255 * (0.55 + 0.45 * pulse(t, 0.78)))


@shot(at("m30") - 0.25, zoom=(1.0, 1.08))
def s_marina_misha(c, t, u, d):
    marina_shot(c, t, 3.5, 880, look=(0, 0.25), brow=-0.8, wide=0.8)


@shot(at("b_misha") - 0.3, zoom=(1.0, 1.08))
def s_boy_misha(c, t, u, d):
    boy_shot(c, t, s=2.1, cy=660, beeps=TL.beeps["b_misha"], look=(0, 0.4), wide=1.0, light=0.75)
    legend(c)
    stamp(c, "ДА", 800, 460, t - at("b_misha") - BEEP_LEN - 0.12, "#1faa5c")


# =====================================================================
# 9. A MINUTE AGO — from inside the storage room
# =====================================================================
def door_inside(c, t, light=1.0, feet=()):
    c.drawPaint(P("#030407"))
    blit(c, cached("bg_store", _bg_store), a=120)
    rr(c, 250, 330, 580, 690, 4, "#08090d", outline="#14161d", ow=8)
    if light > 0.01:
        a = 255 * light
        for x in (250, 830):
            line(c, x, 336, x, 1010, "#ffd890", 3, a=a * 0.35)
        sh = skia.GradientShader.MakeLinear([(0, 1024), (0, 1560)], [col("#ffd890", a * 0.55), col("#ffd890", 0)])
        p = mkpath("M 250 1024 L 830 1024 L 1060 1560 L 20 1560 Z")
        c.drawPath(p, skia.Paint(Shader=sh, AntiAlias=True))
        glow(c, 540, 1020, 520, "#ffd890", a * 0.35, PLUS)
        rr(c, 250, 1008, 580, 18, 6, "#fff0c0", a=a)
        for fx in feet:
            rr(c, fx - 48, 1004, 96, 26, 4, "#030407")
            k = (fx - 540) * 0.55
            shape(c, ["M", fx - 48, 1024, "L", fx + 48, 1024, "L", fx + 90 + k, 1560, "L", fx - 90 + k, 1560, "Z"], "#030407", a=215)


@shot(at("n31") - 0.05, zoom=(1.0, 1.05))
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


@shot(at("n31", "миша") - 0.05, zoom=(1.0, 1.1))
def s_boy_freeze(c, t, u, d):
    still = t > at("n31", "и") - 0.2
    def hand():  # his own hand clamped over his mouth
        with xf(c, 30, 70, 1.0, -8):
            rr(c, 40, -10, 120, 420, 40, "#e8862e", outline=OUT)
            rr(c, 20, -52, 130, 120, 40, SKIN_KID, outline=OUT)
            for k in range(4):
                rr(c, -96, -50 + k * 28, 170, 30, 15, SKIN_KID, outline=OUT, ow=5)

    boy_shot(c, 100.0 if still else t, s=2.3, cy=700, look=(-0.85, 0.0), wide=1.0, cover=0.3, mouth="flat", brow=-1.0, extra=hand)
    sh = skia.GradientShader.MakeLinear([(0, 0), (500, 0)], [col("#ffd890", 46), col("#ffd890", 0)])
    c.drawRect(skia.Rect.MakeXYWH(0, 0, 500, H), skia.Paint(Shader=sh, BlendMode=PLUS))


# =====================================================================
# 10. THE CHOICE
# =====================================================================
def stairs_view(c, t, cx=540, cy=820, speed=1.5, tone="#1a2236"):
    """Endless flight of stairs scrolling up while the sergeant walks down."""
    c.drawPaint(P(tone))
    grad(c, 0, 0, W, H, "#000000", "#000000", 0, 150)
    sw, sh_ = 150, 100
    ph = (t * speed) % 1.0
    ox, oy = cx - 60 - ph * sw, cy + 250 - ph * sh_
    p = skia.Path()
    p.moveTo(-200, H + 200)
    for k in range(-8, 9):
        x, y = ox + k * sw, oy + k * sh_
        p.lineTo(x, y)
        p.lineTo(x + sw, y)
    p.lineTo(W + 400, H + 200)
    p.close()
    c.drawPath(p, P("#0c101c"))
    c.drawPath(p, S(OUT, 8))
    for k in range(-8, 9):  # handrail posts
        x, y = ox + k * sw + sw / 2, oy + k * sh_
        line(c, x, y, x, y - 260, "#2a3450", 8)
    line(c, ox - 8 * sw + sw / 2, oy - 8 * sh_ - 260, ox + 9 * sw + sw / 2, oy + 9 * sh_ - 260, "#3a4668", 16)
    bob = 14 * abs(math.sin(math.pi * t * speed))
    with xf(c, cx, cy - 160 + bob, 0.72):
        sw2 = math.sin(math.pi * t * speed)
        for sgn in (-1, 1):
            rr(c, sgn * 44 - 34, 520, 68, 250 + sgn * sw2 * 36, 20, "#141c30", outline=OUT, ow=8)
            rr(c, sgn * 44 - 40, 750 + sgn * sw2 * 36, 96, 40, 14, "#0a0a0e", outline=OUT, ow=8)
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-400, -400, 400, 560))
        chars.sergeant(c, look=(0.5, 0.6), radio=True)
        c.restore()


@shot(at("n32") - 0.03, zoom=(1.0, 1.04))
def s_stairs(c, t, u, d):
    stairs_view(c, t)
    with xf(c, 250, 420, pop(u - 0.2) if u > 0.2 else 0, -4):
        plate(c, "ЭТАЖ 10 ↓", 0, 0, 44, INK, "#c8d2e0", "mono", outline=OUT, ow=6)


@shot(at("n32", "гудков") - 0.05, zoom=(1.0, 1.06))
def s_radio(c, t, u, d):
    c.drawPaint(P("#26345a"))
    grad(c, 0, 0, W, H, "#000000", "#000000", 0, 150)
    glow(c, 540, 760, 700, CYAN, 50, PLUS)
    line(c, 350, 420, 350, 250, OUT, 30)
    line(c, 350, 420, 350, 250, "#2a2d36", 16)
    rr(c, 290, 400, 500, 760, 44, "#15171d", outline=OUT, ow=10)
    rr(c, 330, 440, 420, 130, 14, "#2d3440", outline=OUT, ow=6)
    text(c, "ОПЕРАТОР 112", 540, 520, 40, CYAN, "mono")
    for k in range(9):
        h = 30 + 150 * abs(noise1(t * 9, k * 1.7)) * (0.4 + 0.6 * pulse(t, 0.9))
        rr(c, 352 + k * 44, 800 - h / 2, 26, h, 10, CYAN)
    circ(c, 740, 1090, 16, "#ff4b3b", outline=OUT, ow=5)
    for y in range(980, 1120, 34):
        line(c, 340, y, 660, y, "#0a0b0f", 10)
    us = t - at("n32", "гудков") - 0.3
    if us > 0:
        with xf(c, 800, 380, pop(us), 6):
            w = plate(c, "ГУДКИ", 0, 0, 60, "#7f93b8", INK, outline=OUT, ow=6)
            line(c, -w / 2 - 14, 8, w / 2 + 14, -8, RED, 12)


@shot(at("n32", "вернуть") - 0.05, zoom=(1.0, 1.1))
def s_scream(c, t, u, d):
    boy_shot(c, t, s=2.6, cy=740, look=(-0.3, 0.1), wide=1.0, cover=0.3, mouth="flat", brow=-1.0)
    us = t - at("n32", "крик")
    if us > 0:
        tint(c, RED, 60 * math.exp(-us / 0.3), PLUS)
        stamp(c, "КРИК", 540, 470, us, "#d3202b", rot=-4, size=190)


@shot(at("n32", "а") - 0.05, zoom=(1.0, 1.05))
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
    c.drawPath(pd, S(OUT, 22))
    c.drawPath(pd, S("#ffffff", 9))


def corridor_side(c, t, turn):
    grad(c, 0, 0, W, H, "#2a1418", "#0c0608")
    glow(c, 760, 500, 700, RED, 40, PLUS)
    rr(c, 900, 430, 240, 680, 4, "#0c0a0d", outline=OUT, ow=8)  # storage door
    circ(c, 928, 790, 12, "#8a7a4a", outline=OUT, ow=4)
    line(c, 0, 1110, W, 1110, OUT, 8)
    with layer(c):
        with xf(c, 730 + 14 * turn, 690, 1.15):
            chars.robe_man(c, look=(lerp(-0.6, 1.0, turn), 0.1), mouth="flat", squint=0.4, glint=0.8, brow=0.4 * turn)
        sh = skia.GradientShader.MakeLinear([(540, 0), (W, 0)], [col("#ffd0b0"), col("#4a2a30")])
        c.drawPaint(skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kModulate))


@shot(at("n33") - 0.03, zoom=(1.0, 1.04))
def s_split1(c, t, u, d):
    turn = ss(t, at("n33", "а") - 0.2, at("n33", "промолчать"))
    split(c, lambda: stairs_view(c, t, cx=300, cy=760, tone="#16264a"), lambda: corridor_side(c, t, turn))
    plate(c, "СЕРЖАНТ", 250, 450, 34, INK, CYAN, "mono", outline=OUT, ow=5)
    plate(c, "КЛАДОВКА", 940, 440, 30, "#ffffff", "#d3202b", "mono", pad=14, outline=OUT, ow=5)
    us = t - at("n33", "стальная")
    if us > 0:
        with xf(c, 470, 1020, 0.8 * pop(us), -3):
            rr(c, -150, -60, 300, 120, 12, "#8d94a6", outline=OUT, ow=8)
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


def street_leave(c, t, u, d):
    blit(c, cached("bg_street", _bg_street))
    fl = (t * 3.5) % 1.0 < 0.5
    x = lerp(300, -420, ss(t, at("n33", "наряд"), at("n33", "наряд") + 2.4))
    glow(c, x, 800, 600, "#ff3b30" if fl else "#3d7bff", 110, PLUS)
    with xf(c, x, 1100, 1.05, sx=-1.05, sy=1.05):
        chars.patrol_car(c, 1.0 if fl else 0.0)


@shot(at("n33", "промолчать") - 0.05, zoom=(1.0, 1.05))
def s_split2(c, t, u, d):
    fade = ss(t, at("n33", "миши") - 0.2, end("n33"))

    def right():
        c.drawPaint(P("#030407"))
        with layer(c, 1 - fade):
            boy_shot(c, t, s=1.5, cy=620, cx=810, look=(-0.6, 0.1), wide=1.0, cover=0.4, mouth="flat", brow=-1.0)
        plate(c, "К УТРУ", 830, 420, 34, "#ffffff", "#d3202b", "mono", outline=OUT, ow=5, a=255 * ss(t, at("n33", "к") - 0.1, at("n33", "к") + 0.15))

    split(c, lambda: street_leave(c, t, u, d), right)


@shot(at("n34") - 0.05, zoom=(1.0, 1.06))
def s_lightout(c, t, u, d):
    tg = at("n34", "гаснет")
    k = ss(u, 0.15, 0.9)
    light = 1.0 if t < tg else max(0.0, 1 - (t - tg) / 0.1)
    door_inside(c, t, light, feet=(lerp(900, 480, k), lerp(1010, 610, k)))


# =====================================================================
# 11. THE CUT
# =====================================================================
@shot(at("n34", "марина") - 0.03, zoom=(1.0, 1.06))
def s_shout(c, t, u, d):
    us = t - at("m35")
    on = 0 <= us < 0.85
    sx, sy = (9 * math.sin(t * 71), 7 * math.sin(t * 53)) if on else (0, 0)
    c.save()
    c.translate(sx, sy)
    marina_shot(c, t, 3.0 if us < 0 else 3.3, 790, look=(0, 0.1), brow=-0.9, wide=1.0,
                mouth="shout" if on else ("o" if us >= 0.85 else "flat"))
    c.restore()
    if on:
        tint(c, RED, 50 * math.exp(-us / 0.25), PLUS)
        for k in range(14):
            a = math.radians(k * 360 / 14 + 8)
            r0, r1 = 520 + 60 * rnd(k), 1100
            line(c, 540 + r0 * math.cos(a), 790 + r0 * math.sin(a) * 1.4, 540 + r1 * math.cos(a), 790 + r1 * math.sin(a) * 1.4, "#ffffff", 14, a=200)


@shot(at("n36") - 0.03, zoom=(1.0, 1.04))
def s_line(c, t, u, d):
    busy = t >= T_BUSY
    c.drawPaint(P("#070a12"))
    glow(c, 540, 700, 900, RED if busy else "#2f6fd8", 55, PLUS)
    panel(c, 90, 350, 900, 730, "ЛИНИЯ 07 · ТРУБКА", RED if busy else CYAN)
    wave(c, 130, 730, 820, 420, t, RED if busy else CYAN, window=2.6, lw=7)
    ug = t - T_GASP
    if 0 < ug and not busy:
        plate(c, "ВДОХ", 540, 500, 60, INK, CYAN, outline=OUT, ow=6, a=255 * ss(ug, 0, 0.12))
    if busy:
        plate(c, "КОРОТКИЕ ГУДКИ", 540, 500, 54, "#ffffff", "#d3202b", outline=OUT, ow=6)


@shot(T_ENDED - 0.05, zoom=(1.06, 1.0))
def s_ended(c, t, u, d):
    c.drawPaint(P("#0a0507"))
    dim = 1 - 0.75 * ss(t, T_DEAD + 0.3, at("endcard"))
    glow(c, 540, 700, 900, RED, 70 * dim, PLUS)
    with layer(c, dim):
        panel(c, 90, 350, 900, 730, "ЛИНИЯ 07", RED)
        text(c, "ВЫЗОВ", 540, 560, 120, RED, "black")
        text(c, "ЗАВЕРШЁН", 540, 690, 120, RED, "black")
        text(c, mmss(call_seconds(t)), 540, 790, 60, "#f0a0a0", "mono")
        wave(c, 150, 850, 780, 60, t, RED)
        x = ss(t, at("n36", "перезвонить"), at("n36", "перезвонить") + 0.15)
        rr(c, 200, 910, 680, 120, 24, "#232a3a", a=255 * x, outline=OUT, ow=7, oa=255 * x)
        text(c, "ПЕРЕЗВОНИТЬ", 540, 992, 62, "#5c6680", "black", a=255 * x)
        xx = ss(t, at("n36", "некуда"), at("n36", "некуда") + 0.15)
        line(c, 240, 970, 240 + 600 * xx, 970, RED, 14, a=255 * (xx > 0))


@shot(at("endcard"), zoom=(1.0, 1.03))
def s_endcard(c, t, u, d):
    c.drawPaint(P("#000000"))
    a = 255 * ss(u, 0.15, 0.6)
    glow(c, 540, 860, 800, YEL, 22 * a / 255, PLUS)
    plate(c, "ЧАСТЬ 1", 540, 640, 46, "#000000", YEL, "mono", a=a, ls=6)
    text(c, "ОН УСПЕЛ", 540, 820, 128, "#ffffff", "black", a=a)
    text(c, "КРИКНУТЬ?", 540, 960, 128, YEL, "black", a=a)
    a2 = 255 * ss(u, 1.2, 1.7)
    line(c, 340, 1040, 740, 1040, "#3a3f4c", 4, a=a2)
    text(c, "ПРОДОЛЖЕНИЕ — В ЧАСТИ 2", 540, 1110, 36, "#9aa3b8", "mono", a=a2, ls=2)


SHOTS.sort(key=lambda s: s["t0"])
for i, s in enumerate(SHOTS):
    s["t1"] = SHOTS[i + 1]["t0"] if i + 1 < len(SHOTS) else TL.total
