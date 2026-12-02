"""Building blocks of shots that both episodes use: props in close-up, small sets, split screen."""
from stage import *
from stage import _facade


def card_row(c, y, k, v, vc, a):
    text(c, k, 150, y, 34, "#7f93b8", "mono", "l", a=a, ls=2)
    text(c, v, 150, y + 74, 62, vc, "black", "l", a=a)
    line(c, 150, y + 104, 930, y + 104, "#22335a", 3, a=a)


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


def finger_shot(c, t, drop, tremble=0.0, title="ЛИНИЯ 07 · ТРУБКА", sleeve="#1f2d4d", cuff="#c9d6ea", skin=None):
    """Hang-up button with the operator's finger hovering `drop` (0 far … 1 touching)."""
    blit(c, cached("console", _console))
    panel(c, 110, 350, 860, 230, title)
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
        chars.point_hand(c, skin or chars.SKIN, sleeve, cuff)
    glow(c, 560, ty + 60, 220, RED, 50 * drop)


def rule_sign(c, t, t1, t2):
    a1, a2 = pop(t - t1) if t > t1 else 0, pop(t - t2) if t > t2 else 0
    if a1 > 0:
        with xf(c, 540, 372, a1):
            plate(c, "1 ГУДОК — ДА", 0, 0, 66, INK, GRN, outline=OUT, ow=7)
    if a2 > 0:
        with xf(c, 540, 482, a2):
            plate(c, "2 ГУДКА — НЕТ", 0, 0, 66, "#ffffff", "#d3202b", outline=OUT, ow=7)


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


def _bg_metal(c):
    vgrad(c, "#30364a", "#0c0e14", 0, H)
    for y in range(0, H, 7):
        line(c, 0, y, W, y, "#ffffff", 1, a=8)
    for x in (70, 1010):
        line(c, x, 0, x, H, "#12141c", 8)
    rr(c, 110, 320, 860, 800, 26, "#161a26", outline="#2a3044", ow=6)
    for (x, y) in ((140, 350), (940, 350), (140, 1090), (940, 1090)):
        circ(c, x, y, 9, "#0a0c12", outline="#2a3044", ow=3)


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


def _gap_door(c):
    rr(c, -40, -40, 520, H + 80, 0, "#3a1e1e", outline=OUT, ow=12)
    grad(c, 0, 0, 474, H, "#000000", "#000000", 190, 70, horiz=True)
    line(c, 468, 0, 468, H, "#7a4438", 5)
    rr(c, 380, 900, 70, 150, 16, "#c9a24a", outline=OUT, ow=6)  # lock plate
    circ(c, 415, 950, 16, "#15141a")


SKIN_KID = "#f1c9a5"


def check_row(c, y, s, a, ok=True):
    rr(c, 150, y - 62, 780, 124, 20, "#101c36", a=a, outline="#2b4a80", ow=4, oa=a)
    circ(c, 222, y, 36, GRN if ok else RED, a=a, outline=OUT, ow=6, oa=a)
    shape(c, ["M", 204, y, "L", 218, y + 15, "L", 242, y - 14], outline="#07260f", ow=9, oa=a)
    text(c, s, 290, y + 18, 50, "#ffffff", "xbold", "l", a=a)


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


def curtain_view(c, t, z, pull):
    """The façade with the one lit window; z = zoom on it, pull = how far the curtain is drawn back."""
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
