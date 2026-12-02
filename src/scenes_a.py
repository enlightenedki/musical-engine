"""Shots for parts 1–5 (hook → forty houses). Each shot is pinned to a word of the voiceover."""
from stage import *
from stage import _bg_street, _facade, _store


# =====================================================================
# 1. HOOK
# =====================================================================
@shot(0.0, zoom=(1.0, 1.06), tr="dip")
def s_alert(c, t, u, d):
    bg_city(c, t, -10 * noise1(t * 0.3, 1.0), 0)
    beams(c, t)
    glow(c, 540, 680, 780, RED, 50 + 40 * pulse(t, 0.9))
    if u > 0.05:
        k = pop(u - 0.05, 0.3)
        rot = -2.5 + 0.6 * math.sin(t * 0.8)
        poster(c, 540, 700 + (1 - k) * 60, 0.85 + 0.15 * k, rot)
        with xf(c, 540, 700, 1.0, rot):
            rr(c, -354, -424, 708, 848, 22, outline=RED, ow=10, oa=255 * pulse(t, 0.9) * clamp((u - 0.05) / 0.3))
    crowd(c, t, 1990, 7)


@shot(T_CONSOLE, zoom=(1.07, 1.0), tr="flash")
def s_ring(c, t, u, d):
    on = (u * 3.2) % 1.0 < 0.5
    ui_view(c, t, RED if on else "#7a2a2a")
    glow(c, 540, 700, 700, RED, 70 if on else 20)
    panel(c, 90, 350, 900, 730, "ЛИНИЯ 07 · ВХОДЯЩИЙ", RED if on else "#7a2a2a")
    for k in range(3):
        r = 120 + ((u * 0.9 + k / 3) % 1.0) * 190
        c.drawCircle(540, 650, r, S(RED, 8, 190 * (1 - (r - 120) / 190)))
    circ(c, 540, 650, 118, RED if on else "#7a1c1c", outline=OUT, ow=8)
    oval(c, 540, 600, 80, 30, "#ffffff", a=40)
    text(c, "112", 540, 690, 110, "#ffffff", "black")
    text(c, "НОМЕР НЕ ОПРЕДЕЛЁН", 540, 900, 46, "#dfe7f5", "mono", ls=2)
    wave(c, 150, 990, 780, 90, t, RED)


@shot(T_LABEL, zoom=(1.0, 1.05), tr="whipL")
def s_marina_intro(c, t, u, d):
    marina_shot(c, t, 1.9, 800, look=(0.3, 0.55), brow=-0.3, mouth="flat", mood="red", reach=0.75 * ss(u, 0.4, 1.6))


# =====================================================================
# 2. THIRTY SECONDS
# =====================================================================
def card_row(c, y, k, v, vc, a):
    text(c, k, 150, y, 34, "#7f93b8", "mono", "l", a=a, ls=2)
    text(c, v, 150, y + 74, 62, vc, "black", "l", a=a)
    line(c, 150, y + 104, 930, y + 104, "#22335a", 3, a=a)


@shot(at("n02"), zoom=(1.0, 1.05), tr="whipR")
def s_caller(c, t, u, d):
    ui_view(c, t, CYAN)
    panel(c, 90, 350, 900, 730, "КАРТОЧКА ВЫЗОВА")
    rows = (("НОМЕР", "НЕ ОПРЕДЕЛЁН", "#ffffff", at("n02", "номера")), ("ИМЯ", "— — —", "#ffffff", at("n02", "имени")),
            ("SIM-КАРТА", "ОТСУТСТВУЕТ", RED, at("n02", "в")))
    for i, (k, v, vc, t0) in enumerate(rows):
        a = 255 * ss(t, t0 - 0.1, t0 + 0.12)
        card_row(c, 510 + i * 190, k, v, vc, a)
        if 0 < t - t0 + 0.1 < 0.35:  # scan line as the row fills in
            q = (t - t0 + 0.1) / 0.35
            line(c, 150, 470 + i * 190 + 150 * q, 930, 470 + i * 190 + 150 * q, CYAN, 3, a=160 * (1 - q))
    us = t - at("n02", "нет")
    if us > 0:  # crossed-out SIM
        with xf(c, 820, 900, pop(us)):
            shape(c, "M -52 -70 L 22 -70 L 52 -40 L 52 70 L -52 70 Z", "#d9b34a", outline=OUT)
            rr(c, -28, -14, 56, 56, 8, "#b08a2c", outline=OUT, ow=4)
            line(c, -28, 14, 28, 14, OUT, 4)
            line(c, 0, -14, 0, 42, OUT, 4)
            line(c, -72, -90, 72, 90, RED, 16)


@shot(at("n02", "сбросишь"), zoom=(1.0, 1.05))
def s_nocallback(c, t, u, d):
    ui_view(c, t, CYAN)
    panel(c, 90, 350, 900, 730, "ДЕЙСТВИЯ")
    rr(c, 156, 490, 780, 190, 30, "#000000", a=90)
    rr(c, 150, 480, 780, 190, 30, "#c8262e", outline=OUT, ow=8)
    rr(c, 160, 490, 760, 70, 22, "#ffffff", a=30)
    text(c, "СБРОС", 540, 610, 92, "#ffffff", "black")
    x = ss(t, at("n02", "не"), at("n02", "не") + 0.2)
    rr(c, 156, 750, 780, 190, 30, "#000000", a=90)
    rr(c, 150, 740, 780, 190, 30, mixc("#1f6b46", "#232a3a", x), outline=OUT, ow=8)
    text(c, "ПЕРЕЗВОНИТЬ", 540, 868, 78, mixc("#ffffff", "#5c6680", x), "black")
    if x > 0:
        line(c, 190, 835, 190 + 700 * x, 835, RED, 14)
        text(c, "ОБРАТНЫЙ ВЫЗОВ НЕВОЗМОЖЕН", 540, 1020, 36, RED, "mono", a=255 * x)


def _console(c):
    vgrad(c, "#18223a", "#070a12", 300, H)
    rr(c, 50, 290, 980, 1700, 44, "#111828", outline="#26314e", ow=6)
    for y in range(300, H, 9):
        line(c, 56, y, 1024, y, "#ffffff", 1, a=7)
    for (x, y) in ((96, 336), (984, 336)):
        circ(c, x, y, 12, "#0a0e18", outline="#26314e", ow=4)
        line(c, x - 7, y, x + 7, y, "#26314e", 3)
    for k in range(4):  # line keys either side of the big button
        for sx in (104, 806):
            y = 1250 + k * 124
            rr(c, sx, y, 170, 84, 16, "#1a2236", outline=OUT, ow=6)
            rr(c, sx + 8, y + 8, 154, 26, 10, "#ffffff", a=14)
            circ(c, sx + 30, y + 42, 9, "#3ddc84" if (k == 0 and sx < 500) else "#2a3350")
            text(c, f"Л-{k + (1 if sx < 500 else 5):02d}", sx + 104, y + 54, 30, "#5c6f98", "mono")
    circ(c, 540, 912, 222, "#0a0e18", outline="#26314e", ow=6)
    circ(c, 540, 912, 196, "#3a0d12", outline=OUT, ow=8)


def finger_shot(c, t, drop, tremble=0.0):
    """Hang-up button with Marina's finger hovering `drop` (0 far … 1 touching)."""
    blit(c, cached("console", _console))
    panel(c, 110, 350, 860, 230, "ЛИНИЯ 07 · ТРУБКА")
    wave(c, 150, 505, 780, 110, t)
    glow(c, 540, 900, 540, RED, 90 + 50 * pulse(t, 1.0))
    press = 6 * ss(drop, 0.92, 1.0)
    circ(c, 540, 900 + press, 178, "#d3202b", outline=OUT, ow=8)
    circ(c, 540, 892 + press, 150, "#e8343e")
    oval(c, 500, 820 + press, 90, 40, "#ffffff", a=46)
    with xf(c, 540, 892 + press, 1.0, 135):  # handset icon
        shape(c, "M -78 -22 Q -80 -52 -52 -50 L -36 -48 Q -24 -46 -26 -30 L -28 -12 Q 0 -4 28 -12 L 26 -30 Q 24 -46 36 -48 L 52 -50 Q 80 -52 78 -22 Q 78 24 0 24 Q -78 24 -78 -22 Z", "#ffffff", outline=OUT, ow=6)
    plate(c, "СБРОС ВЫЗОВА", 540, 648, 40, "#ffffff", "#d3202b", "mono", outline=OUT, ow=6, ls=2)
    # operator's point of view: the hand comes in from below
    j = tremble * 3 * math.sin(t * 31)
    ty = lerp(1180, 965, drop)
    shadow(c, 580, ty + 10 - 60 * (1 - drop), 70, 44, 150 * drop)
    chars.LIGHT = -1
    with xf(c, 560 + j, ty + j, 1.5, -6):
        chars.point_hand(c)
    glow(c, 560, ty + 60, 220, RED, 50 * drop)


@shot(at("n02", "в", 2), zoom=(1.0, 1.06), tr="whipD")
def s_finger(c, t, u, d):
    finger_shot(c, t, 0.15 + 0.75 * ss(t, at("n02", "в", 2), T29 + 0.5))


def _pocket(c):
    vgrad(c, "#2a4474", "#132038", 0, H)
    for i in range(-10, 30):  # denim weave
        line(c, i * 80, 0, i * 80 - 500, H, "#1d3157", 5, a=120)
        line(c, i * 80 + 40, 0, i * 80 - 460, H, "#35508a", 2, a=70)
    c.translate(0, 150)
    shadow(c, 540, 760, 420, 380, 120)
    shape(c, "M 190 430 L 890 430 L 870 1000 Q 540 1150 210 1000 Z", "#223a66", outline=OUT, ow=8)
    shape(c, "M 215 455 L 865 455 L 848 985 Q 540 1118 232 985 Z", outline="#d9a441", ow=5, oa=200)
    shape(c, "M 240 480 L 840 480", outline="#d9a441", ow=4, oa=160)
    for x in (215, 865):
        circ(c, x, 448, 16, "#c9973a", outline=OUT, ow=5)
        circ(c, x - 4, 444, 5, "#ffe2a0")


@shot(at("n02", "так"), zoom=(1.05, 1.0))
def s_pocket(c, t, u, d):
    blit(c, cached("pocket", _pocket))
    c.save()
    c.translate(0, 150)
    lit_ = 0.75 + 0.25 * pulse(t, 1.2)
    buzz = 3 * math.sin(t * 40) * (pulse(t, 1.2) > 0.6)
    with xf(c, 560 + buzz, 470, 1.5, 6):
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-200, -400, 200, -25))
        chars.phone(c, lit=lit_, screen_text="112")
        c.restore()
    glow(c, 560, 330, 420, "#9dffb4", 120 * lit_)
    for k in range(3):  # the call going out
        r = 150 + ((t * 0.8 + k / 3) % 1.0) * 240
        c.drawArc(skia.Rect.MakeLTRB(560 - r, 300 - r, 560 + r, 300 + r), 200, 140, False, S("#bdf7c6", 6, 150 * (1 - (r - 150) / 240)))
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
    marina_shot(c, t, 3.6, 880, look=(lerp(0.3, 0, ss(u, 0, 0.5)), lerp(0.5, 0, ss(u, 0, 0.5))), brow=-0.6,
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


@shot(T_CALL, zoom=(1.0, 1.05), tr="whipR")
def s_rule(c, t, u, d):
    marina_shot(c, t, 1.7, 940, look=(0, 0.15), brow=-0.35)
    rule_sign(c, t, at("m03", "один"), at("m03", "два"))


@shot(at("m03", "тебе") - 0.05, zoom=(1.0, 1.07), tr="whipL")
def s_boy_help(c, t, u, d):
    boy_shot(c, t, beeps=TL.beeps["b_help"])
    legend(c, 255 * ss(u, 0.2, 0.5))
    stamp(c, "ДА", 790, 470, t - at("b_help") - BEEP_LEN - 0.12, "#1faa5c")


# =====================================================================
# 4. THE NAME
# =====================================================================
@shot(at("m04"), zoom=(1.0, 1.04))
def s_marina_age(c, t, u, d):
    marina_shot(c, t, 2.1, 790, look=(0, 0.12), brow=-0.3, typing=ss(u, 1.2, 1.5))


@shot(at("b_age") - 0.2, zoom=(1.0, 1.05))
def s_keys6(c, t, u, d):
    backdrop(c, "store", _store, blur=5)
    tint(c, "#04050a", 170)
    bs = TL.beeps["b_age"]
    n = sum(1 for b in bs if t >= b)
    since = min([t - b for b in bs if t >= b], default=9.0)
    lit_ = 0.85 + 0.15 * math.exp(-since / 0.2)
    glow(c, 410, 700, 820, "#9dffb4", 80 * lit_)
    shadow(c, 440, 780, 330, 520, 150)
    with xf(c, 410, 740, 2.2, -4):
        chars.phone(c, lit=lit_, pressed=4 if since < 0.2 else None, screen_text="112")
    down = 1.0 - ss(since, 0.1, 0.24)
    skin, skd = "#cdbb9e", "#8a7a62"
    with xf(c, 800, 1500, 1.0, -14):  # the heel of the hand
        rr(c, -250, -330, 640, 1100, 150, skin, outline=OUT, ow=8)
        rr(c, 60, -300, 300, 1000, 120, skd, a=90)
    tx, ty = 428 + 44 * (1 - down), 902 + 54 * (1 - down)
    line(c, 800, 1350, tx, ty, OUT, 156)
    line(c, 800, 1350, tx, ty, skin, 140)
    line(c, 830, 1330, tx + 40, ty + 6, skd, 40, a=80)
    with xf(c, tx, ty, 1.0, -47):
        rr(c, -42, -54, 84, 74, 30, "#e6dcc8", outline=OUT, ow=5)
        for k in range(2):
            shape(c, ["M", -56, 170 + k * 30, "Q", 0, 154 + k * 30, 56, 170 + k * 30], outline=skd, ow=5)
    for k in range(6):  # tally
        on = k < n
        if on:
            glow(c, 850, 420 + k * 84, 60, GRN, 120)
        circ(c, 850, 420 + k * 84, 26, GRN if on else "#1a2030", outline=OUT, ow=6)
    if n:
        with xf(c, 950, 720, pop(since, 0.18)):
            text(c, str(n), 0, 60, 190, "#ffffff", "black", outline=OUT, ow=14)
    if since < 0.5:
        c.drawCircle(416, 838, 50 + since * 420, S("#bdf7c6", 6, 200 * (1 - since / 0.5)))
    stamp(c, "6 ЛЕТ", 600, 500, t - bs[-1] - BEEP_LEN - 0.2, "#1faa5c", rot=-6, size=130)


@shot(at("m05") - 0.03, zoom=(1.0, 1.04))
def s_marina_home(c, t, u, d):
    marina_shot(c, t, 2.7, 810, look=(0, 0.1), brow=-0.45)


@shot(at("b_home") - 0.25, zoom=(1.0, 1.06))
def s_boy_home(c, t, u, d):
    boy_shot(c, t, beeps=TL.beeps["b_home"], look=(0.2, 0.4))
    legend(c)
    stamp(c, "НЕТ", 790, 470, t - at("b_home", n=2) - BEEP_LEN - 0.12, "#d3202b", rot=7)


@shot(at("n06") - 0.03, zoom=(1.0, 1.05), tr="whipL")
def s_recap(c, t, u, d):
    ui_view(c, t, CYAN)
    panel(c, 90, 350, 900, 730, "АБОНЕНТ · ПО ОТВЕТАМ")
    k1 = pop(u)
    with xf(c, 540, 600, k1):
        rr(c, -384, -110, 780, 240, 28, "#000000", a=90)
        rr(c, -390, -120, 780, 240, 28, "#12305a", outline=OUT, ow=8)
        text(c, "ВОЗРАСТ", -340, -50, 34, "#8fb0e0", "mono", "l", ls=2)
        text(c, "6 ЛЕТ", -340, 78, 124, "#ffffff", "black", "l")
    u2 = t - at("n06", "не")
    if u2 > 0:
        with xf(c, 540, 880, pop(u2)):
            rr(c, -384, -110, 780, 240, 28, "#000000", a=90)
            rr(c, -390, -120, 780, 240, 28, "#4a1218", outline=OUT, ow=8)
            text(c, "МЕСТО", -340, -50, 34, "#f0a0a0", "mono", "l", ls=2)
            text(c, "НЕ ДОМА", -340, 78, 124, "#ffffff", "black", "l")


@shot(at("n07") - 0.03, zoom=(1.0, 1.06))
def s_gaze(c, t, u, d):
    lx = ss(u, 0.35, 0.95)
    marina_shot(c, t, 3.4, 860, look=(0.95 * lx, 0.05), brow=-0.2 - 0.4 * lx, wide=0.5 * lx, mouth="flat", mood="warm")
    glow(c, 1100, 760, 760, "#fff0d0", 70 * lx)


@shot(at("n07", "ориентировка") - 0.08, zoom=(1.0, 1.07), tr="whipR")
def s_monitor2(c, t, u, d):
    ui_view(c, t, YEL)
    glow(c, 540, 730, 640, "#fff0d0", 60)
    poster(c, 540, 748, 0.88 * (0.94 + 0.06 * pop(u, 0.25)))
    y = 340 + (t * 260) % 820  # scanline
    line(c, 62, y, 1018, y, "#ffffff", 3, a=40)
    plate(c, "МОНИТОР 2 · ОРИЕНТИРОВКА", 540, 372, 28, INK, YEL, "mono", pad=16, ls=1, a=255 * ss(u, 0.15, 0.35))


def _bg_play(c):
    vgrad(c, "#2a2350", "#d9683a", 0, 1080)
    glow(c, 540, 1080, 760, "#ffb060", 170)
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
    c.drawRect(skia.Rect.MakeLTRB(0, 1080, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 1080), (0, H)], [col("#1b1528"), col("#0b0810")])))
    for x in (250, 830):  # swing frame
        line(c, x, 480, x - 60, 1110, "#120e1c", 22)
        line(c, x, 480, x + 60, 1110, "#120e1c", 22)
    line(c, 230, 480, 850, 480, "#120e1c", 24)
    line(c, 960, 1110, 960, 420, "#120e1c", 16)  # street lamp
    line(c, 960, 420, 890, 420, "#120e1c", 14)
    glow(c, 890, 440, 320, "#ffe6a0", 180)
    circ(c, 890, 432, 16, "#fff3c8")
    shape(c, "M 120 1500 L 760 1500 L 820 1760 L 60 1760 Z", "#2a2030", outline="#120e1c", ow=8)  # sandbox
    shape(c, "M 150 1530 L 730 1530 L 780 1730 L 100 1730 Z", "#6a5540")
    with xf(c, 560, 1640, 1.0, -14):  # forgotten bucket
        shape(c, "M -44 -50 L 44 -50 L 34 40 L -34 40 Z", "#c8262e", outline="#120e1c", ow=6)
        arc(c, 0, -50, 44, 180, 180, "#120e1c", 6)
    with xf(c, 330, 1680, 1.0, 20):  # a small sneaker
        rr(c, -56, -22, 112, 44, 20, "#e8862e", outline="#120e1c", ow=6)
        rr(c, 10, -22, 46, 20, 8, "#f4f1e8")


@shot(at("n07", "в") - 0.05, zoom=(1.0, 1.06), tr="whipU")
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
    motes(c, t, 14, seed=5, color="#ffb060", a=150, box=(0, 300, W, 1500), speed=-40, size=(4, 8))  # falling leaves
    k = pop(u - 0.25) if u > 0.25 else 0
    with xf(c, 250, 380, k):
        plate(c, "19:00", 0, 0, 84, INK, YEL, outline=OUT, ow=7)


@shot(at("m08") - 0.03, zoom=(1.0, 1.04), tr="whipD")
def s_marina_name(c, t, u, d):
    marina_shot(c, t, 2.2, 820, look=(lerp(0.9, 0, ss(u, 0.15, 0.5)), 0.1), brow=-0.4)
    with xf(c, 880, 460, 1.0, 5):
        rr(c, -104, -118, 224, 256, 14, "#000000", a=110)
        rr(c, -112, -128, 224, 256, 14, "#9fc4e8", outline=OUT, ow=8)
        with clip(c, -108, -124, 216, 248, 10):
            chars.LIGHT = -1
            with xf(c, 0, 4, 0.78):
                chars.misha(c, smile=True)
        plate(c, "МИША?", 0, 150, 40, INK, YEL, outline=OUT, ow=6)


@shot(at("b_name") - 0.45, zoom=(1.0, 1.07))
def s_boy_name(c, t, u, d):
    boy_shot(c, t, beeps=TL.beeps["b_name"], look=(0, 0.3), wide=0.85)
    legend(c)
    us = t - at("b_name") - BEEP_LEN - 0.12
    stamp(c, "ДА", 790, 470, us, "#1faa5c")
    if us > 0.35:
        with xf(c, 300, 450, pop(us - 0.35), -5):
            plate(c, "МИША", 0, 0, 76, INK, YEL, outline=OUT, ow=7)


@shot(at("n09") - 0.03, zoom=(1.0, 1.06), tr="whipL")
def s_search(c, t, u, d):
    bg_city(c, t, 0, 0)
    beams(c, t * 1.6, 9)
    beams(c, t * 1.3 + 4, 8, 1080)
    n = int(lerp(0, 300, ss(u, 0.1, 1.1)))
    text(c, str(n), 546, 700, 330, "#000000", "black", a=120)
    text(c, str(n), 540, 690, 330, "#ffffff", "black", outline=OUT, ow=18)
    plate(c, "ЧЕЛОВЕК ИЩУТ", 540, 800, 60, INK, YEL, outline=OUT, ow=7)
    crowd(c, t, 1990, 9, seed=4)


@shot(at("n09", "а") - 0.05, zoom=(1.0, 1.08))
def s_found(c, t, u, d):
    marina_shot(c, t, 2.4, 810, look=(0, 0.0), brow=0.35, mouth="flat")
    glow(c, 540, 700, 900, "#ffd23f", 34 * ss(u, 0, 0.5))


# =====================================================================
# 5. FORTY HOUSES — the map
# =====================================================================
@shot(at("n09", "осталось") - 0.05, zoom=(1.08, 1.0), tr="whipD")
def s_where(c, t, u, d):
    map_shot(c, t, [(0, 40)], car=False)
    tint(c, "#05070c", 120)
    with xf(c, 540, 700, 1 + 0.06 * pulse(t, 0.9)):
        text(c, "?", 8, 162, 520, "#000000", "black", a=120)
        text(c, "?", 0, 150, 520, YEL, "black", outline=OUT, ow=22)
    plate(c, "МЕСТО НЕИЗВЕСТНО", 540, 1010, 44, "#ffffff", "#d3202b", "mono", outline=OUT, ow=6, a=255 * ss(u, 0.5, 0.8))


@shot(at("m10") - 0.03, zoom=(1.0, 1.04), tr="whipR")
def s_marina_lock(c, t, u, d):
    marina_shot(c, t, 2.1, 800, cx=480, look=(0.1, 0.1), brow=-0.4)


@shot(at("b_lock") - 0.25, zoom=(1.0, 1.06))
def s_boy_lock(c, t, u, d):
    boy_shot(c, t, beeps=TL.beeps["b_lock"], look=(0.55, -0.1), door=True)
    keyhole(c, t)
    legend(c)
    us = t - at("b_lock") - BEEP_LEN - 0.12
    stamp(c, "ДА", 300, 460, us, "#1faa5c", rot=-7)
    if us > 0.3:
        plate(c, "ЗАПЕРТ", 300, 580, 44, "#ffffff", "#d3202b", "mono", outline=OUT, ow=6, a=255 * ss(us, 0.3, 0.45))


@shot(at("m11") - 0.03, zoom=(1.0, 1.04))
def s_marina_where(c, t, u, d):
    marina_shot(c, t, 2.8, 820, look=(0, 0.1), brow=-0.5)


@shot(at("b_where") - 0.25, zoom=(1.0, 1.06))
def s_boy_where(c, t, u, d):
    boy_shot(c, t, beeps=TL.beeps["b_where"], look=(-0.5, 0.0), door=True)
    keyhole(c, t)
    legend(c)
    stamp(c, "НЕТ", 300, 470, t - at("b_where", n=2) - BEEP_LEN - 0.12, "#d3202b", rot=-7)


@shot(at("n12") - 0.03, zoom=(1.0, 1.04), tr="whipL")
def s_map(c, t, u, d):
    map_shot(c, t, [(0, 40)], car=False, count_from=at("n12", "40") - 0.05)
    plate(c, "ВЫШКА", 540, 810, 30, INK, CYAN, "mono", pad=14, a=255 * ss(u, 0.3, 0.6))


@shot(at("n12", "марина") - 0.05, zoom=(1.0, 1.03), tr="whipR")
def s_patrol(c, t, u, d):
    x = lerp(170, 760, ss(u, -0.4, d * 1.2)) + 3 * math.sin(t * 20)
    backdrop(c, "street", _bg_street, -(x - 460) * 0.08, 0)
    fl = (t * 3.5) % 1.0 < 0.5
    lc = "#ff3b30" if fl else "#3d7bff"
    tint(c, lc, 20)
    glow(c, x, 780, 820, lc, 130)
    for (px, py, rx) in ((260, 1560, 240), (820, 1700, 300)):  # the lights in the puddles
        glow(c, px, py, rx, lc, 110, ry=40)
    with xf(c, x, 1092 + 2 * math.sin(t * 18), 1.25):
        chars.patrol_car(c, 1.0 if fl else 0.0)
    cone(c, x + 300, 960, 0.1, 620, 0.18, "#fff3c8", 90)  # headlights
    for k in range(3):  # siren arcs
        r = 150 + ((u * 1.2 + k / 3) % 1.0) * 260
        c.drawArc(skia.Rect.MakeLTRB(x - r, 790 - r, x + r, 790 + r), -150, 120, False, S("#ffffff", 7, 150 * (1 - (r - 150) / 260)))


@shot(at("m13") - 0.03, zoom=(1.0, 1.04))
def s_marina_siren(c, t, u, d):
    marina_shot(c, t, 2.1, 800, cx=600, look=(-0.1, 0.1), brow=-0.3)


@shot(at("m14") - 0.03, zoom=(1.0, 1.05))
def s_marina_siren2(c, t, u, d):
    marina_shot(c, t, 3.0, 840, look=(0, 0.1), brow=-0.5)


@shot(end("m14") + 0.25, zoom=(1.0, 1.05), tr="whipL")
def s_narrow(c, t, u, d):
    st = [(0, 40), (at("b_s1") + 0.1, 12), (at("b_s2") + 0.1, 3), (at("b_s3") + 0.1, 1)]
    map_shot(c, t, st, car=True, count_from=0)
    for b in ("b_s1", "b_s2", "b_s3"):
        us = t - at(b)
        if 0 <= us < 0.5:
            tint(c, "#bdf7c6", 70 * (1 - us / 0.5))
    panel(c, 560, 1000, 440, 110, None, CYAN)
    wave(c, 590, 1055, 380, 70, t, GRN, window=2.0, n=90)


@shot(at("n18") - 0.03, zoom=(1.0, 1.0))
def s_curtain(c, t, u, d):
    z = lerp(1.0, 2.7, ss(t, at("n18", "в") - 0.3, at("n18", "в") + 1.0))
    fx, fy = 665, 885
    c.save()
    c.translate(540, 760)
    c.scale(z, z)
    c.translate(-lerp(540, fx, ss(z, 1.0, 2.7)), -lerp(760, fy + 20, ss(z, 1.0, 2.7)))
    _facade(c)
    x, y = 570, 800
    rr(c, x, y, 190, 170, 6, "#2a2015", outline=OUT, ow=8)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x + 4, y + 4, 182, 162))
    pull = ss(t, at("n18", "отодвигает") - 0.1, at("n18", "отодвигает") + 0.9)
    glow(c, x + 95, y + 85, 200, "#ffb050", 130 * pull)
    chars.LIGHT = 1
    with xf(c, x + 120, y + 118, 0.52):  # the watcher
        chars.robe_man(c, look=(-0.6, 0.5), mouth="flat", glint=0.9)
    c.drawRect(skia.Rect.MakeXYWH(x + 60, y, 130, 170), P("#05060a", 120))
    cw = lerp(182, 96, pull)
    shape(c, ["M", x, y, "L", x + cw, y, "Q", x + cw - 26, y + 90, x + cw + 6, y + 170, "L", x, y + 170, "Z"], "#3a2f4a", outline=OUT, ow=6)
    for k in range(1, 4):
        line(c, x + cw * k / 4, y, x + cw * k / 4 - 8, y + 170, "#2a2238", 5)
    c.restore()
    rr(c, x - 8, y + 170, 206, 14, 4, "#22294a")
    c.restore()
    fl = (t * 3.5) % 1.0 < 0.5
    tint(c, "#ff3b30" if fl else "#3d7bff", 26)
