"""Cut-out characters and props. Head units: half-width = 100, origin at head centre."""
import math

import skia

from gfx import *

SKIN = "#f1c9a5"
MOUTH = "#5a1420"
LIGHT = -1  # side the key light comes from (-1 left, +1 right); the stage sets it before drawing
HEADSET = True  # Marina wears her headset (the stage clears it for the shots where she has taken it off)
ROBE = ("#5c2132", "#7c3145")  # what the man wears: cloth and lapels (the stage swaps in a coat)


def eye(c, x, y, r, look=(0, 0), blink=0.0, iris="#5b4a3a", skin=SKIN, squint=0.0, tight=False, side=1, lash=False):
    if tight:  # squeezed shut: arch + wrinkles
        shape(c, ["M", x - r, y + 4, "Q", x, y + r * 0.62, x + r, y + 4], outline=OUT, ow=7)
        for k in range(3):
            ang = math.radians(-28 + k * 28)
            x0 = x + side * r * 1.02
            line(c, x0, y + 6, x0 + side * 15 * math.cos(ang), y + 6 + 15 * math.sin(ang), OUT, 4)
        shape(c, ["M", x - r * 0.8, y - r * 0.42, "Q", x, y - r * 0.12, x + r * 0.8, y - r * 0.42], outline=OUT, ow=4, oa=150)
        return
    circ(c, x, y, r, "#fbfaf4")
    c.save()
    p = skia.Path()
    p.addCircle(x, y, r - 1)
    c.clipPath(p, True)
    oval(c, x, y - r * 0.98, r * 1.3, r * 0.52, "#31405f", a=70)  # shadow of the upper lid
    ix, iy = x + look[0] * r * 0.4, y + look[1] * r * 0.4
    circ(c, ix, iy, r * 0.56, mixc(iris, "#000000", 0.5))
    circ(c, ix, iy, r * 0.47, iris)
    oval(c, ix, iy + r * 0.2, r * 0.34, r * 0.2, mixc(iris, "#ffffff", 0.4), a=150)
    circ(c, ix, iy, r * 0.27, "#0c0c10")
    circ(c, ix - r * 0.18, iy - r * 0.2, r * 0.13, "#ffffff")
    circ(c, ix + r * 0.2, iy + r * 0.17, r * 0.06, "#ffffff", a=200)
    if blink > 0.01:
        yl = y - r + 2 * r * blink
        c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, yl), P(skin))
        line(c, x - r, yl, x + r, yl, OUT, 5)
    if squint > 0.01:
        yl = y + r - r * squint
        c.drawRect(skia.Rect.MakeLTRB(x - r, yl, x + r, y + r), P(skin))
        line(c, x - r, yl, x + r, yl, OUT, 4)
    c.restore()
    circ(c, x, y, r, outline=OUT, ow=6)
    arc(c, x, y, r, 195, 150, OUT, 10)  # heavier upper lid
    if lash:
        for k in (0, 1):
            ang = math.radians(-26 - k * 24) if side > 0 else math.radians(206 + k * 24)
            x0, y0 = x + r * math.cos(ang), y + r * math.sin(ang)
            line(c, x0, y0, x0 + 14 * math.cos(ang), y0 + 14 * math.sin(ang) - 2, OUT, 5)


def mouth_shape(c, y, kind="flat", mo=0.0, lip=None):
    if kind == "open" and mo < 0.12:
        kind = "flat"
    if lip and kind in ("flat", "smile", "frown", "wavy"):
        oval(c, 0, y + 6, 17, 7, lip, a=150)
    if kind == "flat":
        line(c, -20, y, 20, y, OUT, 6)
    elif kind == "smile":
        shape(c, ["M", -26, y - 6, "Q", 0, y + 16, 26, y - 6], outline=OUT, ow=6)
    elif kind == "frown":
        shape(c, ["M", -22, y + 8, "Q", 0, y - 8, 22, y + 8], outline=OUT, ow=6)
    elif kind == "wavy":
        shape(c, ["M", -22, y + 2, "Q", -11, y - 8, 0, y + 1, "Q", 11, y + 9, 22, y - 2], outline=OUT, ow=6)
    elif kind == "o":
        oval(c, 0, y, 11, 13, MOUTH, outline=OUT, ow=5)
    else:  # open / shout
        rx, ry = (36, 42) if kind == "shout" else (19 + 7 * mo, 5 + 21 * mo)
        c.save()
        p = skia.Path()
        p.addOval(skia.Rect.MakeLTRB(-rx, y - ry, rx, y + ry))
        c.clipPath(p, True)
        c.drawPaint(P(MOUTH))
        oval(c, 0, y + ry * 0.95, rx * 0.75, ry * 0.6, "#d8707c")
        if ry > 12:
            c.drawRect(skia.Rect.MakeLTRB(-rx, y - ry, rx, y - ry * 0.62), P("#f4f1e8"))
        c.restore()
        oval(c, 0, y, rx, ry, outline=lip and mixc(lip, OUT, 0.55) or OUT, ow=6)


def face(c, kid=False, look=(0, 0), blink=0.0, brow=0.0, mouth="flat", mo=0.0, tight=False, wide=0.0,
         iris="#5b4a3a", browc="#3a2a26", skin=SKIN, squint=0.0, bags=False, nose=True, lash=False, lip=None):
    """brow > 0 = stern, brow < 0 = worried."""
    ex, ey, r = (46, 2, 38) if kid else (43, -8, 33)
    r *= 1 + 0.14 * wide
    for sgn in (-1, 1):
        eye(c, sgn * ex, ey, r, look, blink, iris, skin, squint, tight, sgn, lash)
        by = ey - r - (10 if tight else 15) - 6 * wide
        d = -brow * 11
        line(c, sgn * (ex + 25), by + d * 0.6, sgn * (ex - 22), by - d, browc, 10)
        if bags:
            shape(c, ["M", sgn * ex - 20, ey + r + 7, "Q", sgn * ex, ey + r + 15, sgn * ex + 20, ey + r + 7], outline=mixc(skin, "#7a3b3b", 0.4), ow=4)
    if nose:
        ny = 26 if kid else 22
        shape(c, ["M", -5, ny, "Q", 9, ny + 9, -3, ny + 17], outline=mixc(skin, OUT, 0.55), ow=5)
        oval(c, -LIGHT * 9, ny + 10, 9, 12, mixc(skin, "#6a2f3a", 0.5), a=50)
    mouth_shape(c, 66 if kid else 72, mouth, mo, lip)


def head_base(c, kid=False, skin=SKIN):
    x, y, w, h, r = (-110, -112, 220, 222, 106) if kid else (-100, -125, 200, 242, 90)
    for sgn in (-1, 1):
        ex = sgn * (106 if kid else 100)
        circ(c, ex, 8, 24, skin, outline=OUT)
        shape(c, ["M", ex - sgn * 4, -4, "Q", ex + sgn * 12, 8, ex - sgn * 4, 20], outline=mixc(skin, OUT, 0.45), ow=4)
    rr(c, x, y, w, h, r, skin)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), True)
    sd = mixc(skin, "#6a2f3a", 0.5)
    oval(c, -LIGHT * w * 0.66, 6, w * 0.4, h * 0.8, sd, a=62)  # form shadow, away from the key light
    oval(c, 0, y + h + 14, w * 0.62, 50, sd, a=70)  # under the chin
    oval(c, LIGHT * w * 0.2, y + h * 0.17, w * 0.3, h * 0.13, "#ffffff", a=30)  # forehead highlight
    if kid:
        for sgn in (-1, 1):
            circ(c, sgn * 70, 52, 20, "#e8887c", a=75)
    c.restore()
    rr(c, x, y, w, h, r, outline=OUT)


def neck_torso(c, color, skin=SKIN, wide=1.0):
    rr(c, -34, 90, 68, 90, 20, mixc(skin, OUT, 0.18), outline=OUT)
    rr(c, -31, 100, 62, 26, 10, mixc(skin, OUT, 0.4), a=150)
    w = 190 * wide
    p = mkpath(["M", -62, 150, "Q", -w + 20, 158, -w, 262, "L", -w - 14, 1400, "L", w + 14, 1400, "L", w, 262,
                "Q", w - 20, 158, 62, 150, "Q", 0, 185, -62, 150, "Z"])
    c.drawPath(p, P(color))
    c.save()
    c.clipPath(p, True)
    oval(c, -LIGHT * w * 0.98, 820, w * 0.5, 760, mixc(color, "#000000", 0.5), a=120)
    oval(c, LIGHT * w * 0.5, 215, w * 0.5, 56, mixc(color, "#ffffff", 0.3), a=70)
    c.restore()
    c.drawPath(p, S(OUT, 6))
    for sgn in (-1, 1):  # arm seams
        line(c, sgn * (w - 62), 330, sgn * (w - 58), 1400, OUT, 5, a=170)


class _tilt:
    """Rotate the head a little around the base of the neck."""

    def __init__(self, c, deg):
        self.c, self.deg = c, deg

    def __enter__(self):
        self.c.save()
        if self.deg:
            self.c.rotate(self.deg, 0, 120)

    def __exit__(self, *a):
        self.c.restore()


# ---------- cast ----------
def marina(c, look=(0, 0), blink=0.0, brow=0.0, mouth="flat", mo=0.0, wide=0.0, body=True, tilt=0.0):
    hair, hl = "#3b2a2a", "#6a4a44"
    if body:
        neck_torso(c, "#1f2d4d")
        shape(c, "M -62 150 L 0 235 L 62 150 Q 0 185 -62 150 Z", "#c9d6ea", outline=OUT)
        shape(c, "M -62 150 L -92 205 L -22 262 L 0 235 Z", "#182340", outline=OUT)
        shape(c, "M 62 150 L 92 205 L 22 262 L 0 235 Z", "#182340", outline=OUT)
        rr(c, 70, 300, 96, 50, 10, "#c8262e", outline=OUT, ow=5)
        text(c, "112", 118, 339, 36, "#ffffff", "black")
        rr(c, -150, 300, 74, 96, 8, "#e9edf2", outline=OUT, ow=5)  # pass on a clip
        rr(c, -138, 314, 50, 38, 4, "#9fc4e8")
        for k in range(2):
            line(c, -138, 366 + k * 12, -92, 366 + k * 12, "#7a8296", 4)
        line(c, -113, 300, -113, 284, OUT, 6)
    with _tilt(c, tilt):
        circ(c, -8, -168, 52, hair, outline=OUT)
        arc(c, -8, -168, 34, 200, 80, hl, 7)
        oval(c, 0, -30, 114, 128, hair, outline=OUT)
        head_base(c)
        face(c, look=look, blink=blink, brow=brow, mouth=mouth, mo=mo, wide=wide, iris="#4a6a58", browc=hair, bags=True,
             lash=True, lip="#b5525c")
        shape(c, "M -103 -18 C -112 -132 -42 -150 8 -140 C 70 -150 112 -112 103 -18 C 96 -70 62 -100 22 -106 C -18 -70 -68 -58 -103 -18 Z", hair, outline=OUT)
        shape(c, "M -72 -92 C -50 -122 -10 -130 14 -124", outline=hl, ow=7)
        shape(c, "M 40 -118 C 62 -112 78 -98 86 -80", outline=hl, ow=6)
        if HEADSET:
            headset(c)


def headset(c):
    """Operator's headset with a boom microphone, in head units."""
    shape(c, "M -116 -6 C -130 -182 130 -182 116 -6", outline=OUT, ow=24)
    shape(c, "M -116 -6 C -130 -182 130 -182 116 -6", outline="#3a4050", ow=13)
    shape(c, "M -100 -100 C -70 -150 -20 -166 20 -166", outline="#5a6274", ow=4)
    for sgn in (-1, 1):
        rr(c, sgn * 116 - 19, -32, 38, 82, 16, "#2b303c", outline=OUT)
        rr(c, sgn * 116 - 9, -22, 8, 60, 4, "#4a5264")
    circ(c, 116, -8, 5, "#4fd0ff")
    shape(c, "M 116 44 Q 110 108 52 104", outline=OUT, ow=11)
    shape(c, "M 116 44 Q 110 108 52 104", outline="#3a4050", ow=5)
    oval(c, 46, 103, 14, 10, "#2b303c", outline=OUT, ow=5)


def marina_arms(c, t=0.0, reach=0.0, typing=0.0):
    """Forearms on the desk; reach 0…1 moves the right hand to the hang-up button."""
    sleeve, cuff = "#1f2d4d", "#c9d6ea"
    ty = 5 * math.sin(t * 19) * typing
    for sgn in (-1, 1):
        ex, ey = sgn * 208, 356
        if sgn < 0:
            wx, wy = -84, 430 + ty
        else:
            wx, wy = lerp(84, 262, reach), lerp(430 - ty, 404, reach)
        line(c, ex, ey, wx, wy, OUT, 72)
        line(c, ex, ey, wx, wy, sleeve, 60)
        d = math.hypot(wx - ex, wy - ey)
        ux, uy = (wx - ex) / d, (wy - ey) / d
        line(c, wx - ux * 8, wy - uy * 8, wx + ux * 8, wy + uy * 8, OUT, 74)
        line(c, wx - ux * 8, wy - uy * 8, wx + ux * 8, wy + uy * 8, cuff, 62)
        hx, hy = wx + ux * 40, wy + uy * 40
        for k in (-1, 0, 1):
            fy = 4 * math.sin(t * 23 + k * 2 + sgn) * typing
            rr(c, hx + k * 17 - 9, hy + 4 + fy, 18, 34, 9, SKIN, outline=OUT, ow=4)
        circ(c, hx, hy, 29, SKIN, outline=OUT, ow=5)


def marina_back(c, slump=0.0):
    """Seen from behind, for the over-the-shoulder monitor shots."""
    hair, hl = "#33232a", "#5a3f40"
    shape(c, "M -62 150 Q -170 158 -196 262 L -214 900 L 214 900 L 196 262 Q 170 158 62 150 Z", "#1a2540", outline=OUT)
    rr(c, -34, 90, 68, 90, 20, "#c9a487", outline=OUT)
    shape(c, "M -74 146 Q 0 118 74 146 L 66 178 Q 0 150 -66 178 Z", "#c9d6ea", outline=OUT)
    with _tilt(c, 6 * slump):
        for sgn in (-1, 1):
            circ(c, sgn * 102, 8, 22, "#d9b08f", outline=OUT)
        rr(c, -104, -128, 208, 248, 94, hair, outline=OUT)
        circ(c, 0, -146, 58, hair, outline=OUT)
        arc(c, 0, -146, 38, 200, 100, hl, 7)
        rr(c, -34, -100, 68, 16, 8, "#c8262e", outline=OUT, ow=4)
        for k, x in enumerate((-58, -24, 14, 50)):
            shape(c, ["M", x, -70, "Q", x * 0.9, 20, x * 0.62, 104], outline=mixc(hair, "#000000", 0.45), ow=4)
        shape(c, "M -70 -80 C -40 -104 10 -110 44 -100", outline=hl, ow=6)
        shape(c, "M -118 -6 C -132 -186 132 -186 118 -6", outline=OUT, ow=24)
        shape(c, "M -118 -6 C -132 -186 132 -186 118 -6", outline="#3a4050", ow=13)
        for sgn in (-1, 1):
            rr(c, sgn * 118 - 20, -34, 40, 86, 16, "#2b303c", outline=OUT)
        circ(c, -118, -10, 5, "#4fd0ff")


def misha(c, look=(0, 0), blink=0.0, brow=-0.6, mouth="wavy", mo=0.0, wide=0.0, body=True, tight=False, smile=False, tilt=0.0):
    hair, hl = "#6b4a32", "#94683f"
    if body:
        neck_torso(c, "#e8862e", wide=0.86)
        shape(c, "M -78 150 Q 0 232 78 150 Q 100 196 62 232 Q 0 262 -62 232 Q -100 196 -78 150 Z", "#d2741f", outline=OUT)
        line(c, 0, 250, 0, 1400, OUT, 5)
        for k in range(5):
            rr(c, -9, 290 + k * 86, 18, 12, 4, "#f4d9b0", outline=OUT, ow=3)
    with _tilt(c, tilt):
        head_base(c, kid=True)
        face(c, kid=True, look=look, blink=blink, brow=0.0 if smile else brow, mouth="smile" if smile else mouth, mo=mo,
             wide=wide, iris="#5d7fa8", browc=hair, tight=tight)
        shape(c, "M -113 -6 C -128 -150 128 -150 113 -6 C 104 -40 92 -58 74 -66 L 58 -40 L 40 -70 L 18 -44 L -4 -72 L -28 -46 L -50 -70 L -70 -46 C -92 -44 -104 -32 -113 -6 Z", hair, outline=OUT)
        shape(c, "M -84 -78 C -56 -110 -8 -120 30 -114", outline=hl, ow=7)
        shape(c, "M 52 -106 C 72 -98 88 -84 96 -64", outline=hl, ow=6)


def boy_lap(c, lit=1.0, pressed=False, t=0.0):
    """Knees drawn up, both hands round the phone (phone centre at 0, 250)."""
    jeans = "#41588a"
    for sgn in (-1, 1):
        rr(c, sgn * 118 - 96, 396, 192, 1200, 86, jeans, outline=OUT)
        oval(c, sgn * 118 + LIGHT * 20, 436, 58, 20, "#ffffff", a=26)
        shape(c, ["M", sgn * 118 - 60, 520, "Q", sgn * 118, 500, sgn * 118 + 60, 520], outline=mixc(jeans, "#000000", 0.4), ow=5)
    for sgn in (-1, 1):
        line(c, sgn * 184, 372, sgn * 96, 318, OUT, 70)
        line(c, sgn * 184, 372, sgn * 96, 318, "#e8862e", 58)
        line(c, sgn * 104, 322, sgn * 90, 314, OUT, 72)
        line(c, sgn * 104, 322, sgn * 90, 314, "#d2741f", 60)
    with xf(c, 0, 250, 0.62):
        phone(c, lit=lit, pressed=4 if pressed else None, screen_text="112")
    for sgn in (-1, 1):
        rr(c, sgn * 76 - 24, 226, 48, 118, 22, SKIN, outline=OUT, ow=5)
        for k in range(3):
            rr(c, sgn * 54 - 13, 240 + k * 30, 26, 22, 10, SKIN, outline=OUT, ow=4)
    d = 3 if pressed else 0
    line(c, 70, 316, 12 + d * 0.3, 296 + d, OUT, 34)
    line(c, 70, 316, 12 + d * 0.3, 296 + d, SKIN, 24)


def boy_back(c):
    hair = "#5a3d2a"
    shape(c, "M -62 150 Q -150 158 -166 262 L -180 900 L 180 900 L 166 262 Q 150 158 62 150 Z", "#c66f22", outline=OUT)
    rr(c, -32, 90, 64, 90, 20, "#d9b08f", outline=OUT)
    for sgn in (-1, 1):
        circ(c, sgn * 108, 10, 24, "#d9b08f", outline=OUT)
    rr(c, -112, -116, 224, 228, 106, hair, outline=OUT)
    for k, x in enumerate((-76, -44, -10, 26, 60, 88)):
        shape(c, ["M", x, 60, "L", x + 8, 118 + 10 * rnd(k), "L", x + 22, 62], hair, outline=OUT, ow=5)
    shape(c, "M -70 -70 C -40 -100 10 -106 50 -94", outline="#7d573a", ow=7)


def son(c, tight=True, blink=0.0):
    hair = "#27221f"
    head_base(c, kid=True)
    face(c, kid=True, tight=tight, blink=blink, brow=-0.9 if tight else 0.0, mouth="flat", browc=hair)
    shape(c, "M -113 -4 C -130 -152 130 -152 113 -4 C 100 -52 70 -78 30 -74 L 10 -52 L -10 -76 C -60 -76 -100 -50 -113 -4 Z", hair, outline=OUT)
    shape(c, "M -80 -84 C -50 -112 0 -118 40 -108", outline="#4a4038", ow=7)


def sergeant(c, look=(0, 0), blink=0.0, brow=0.2, mouth="flat", mo=0.0, body=True, radio=False, tilt=0.0):
    navy, skin = "#1c2742", "#e9bd98"
    if body:
        neck_torso(c, navy, skin, wide=1.08)
        shape(c, "M -62 150 L -22 250 L 0 222 L 22 250 L 62 150 Q 0 185 -62 150 Z", "#8ea3c4", outline=OUT)
        shape(c, "M -6 214 L 6 214 L 14 330 L 0 350 L -14 330 Z", "#11182c", outline=OUT, ow=5)
        for sgn in (-1, 1):
            with xf(c, sgn * 142, 176, rot=sgn * 9):
                rr(c, -46, -17, 92, 34, 8, "#27345a", outline=OUT, ow=5)
                for k in range(3):
                    rr(c, -24 + k * 18, -11, 9, 22, 2, "#e8c34a")
            rr(c, sgn * 104 - 46, 420, 92, 20, 6, "#27345a", outline=OUT, ow=5)  # pocket flaps
            circ(c, sgn * 104, 430, 6, "#e8c34a")
        rr(c, -150, 318, 86, 34, 8, "#27345a", outline=OUT, ow=5)
        text(c, "ПОЛИЦИЯ", -107, 343, 16, "#dfe7f5", "bold")
        shape(c, "M 96 300 L 140 300 L 140 340 Q 118 362 96 340 Z", "#e8c34a", outline=OUT, ow=5)  # badge
        for k in range(4):
            circ(c, 0, 400 + k * 110, 7, "#e8c34a", outline=OUT, ow=3)
        if radio:
            rr(c, 84, 380, 62, 112, 12, "#15171d", outline=OUT)
            rr(c, 94, 392, 42, 30, 5, "#2d3440")
            line(c, 128, 380, 128, 326, OUT, 8)
            circ(c, 136, 430, 5, "#ff4b3b")
    with _tilt(c, tilt):
        head_base(c, skin=skin)
        rr(c, -100, -100, 200, 60, 20, "#2a2422")  # short hair under the cap
        with clip(c, -100, -125, 200, 242, 90):
            oval(c, 0, 92, 84, 44, "#3a4a66", a=34)  # stubble
        face(c, look=look, blink=blink, brow=brow, mouth=mouth, mo=mo, iris="#4a3b2c", browc="#2a2422", skin=skin)
        # peaked cap
        shape(c, "M -132 -118 C -150 -214 150 -214 132 -118 Z", navy, outline=OUT)
        shape(c, "M -96 -176 C -50 -200 40 -204 90 -184", outline="#34456e", ow=7)
        rr(c, -110, -128, 220, 40, 8, "#b3202a", outline=OUT)
        shape(c, "M -112 -90 Q 0 -66 112 -90 L 100 -72 Q 0 -44 -100 -72 Z", "#0d0f15", outline=OUT)
        shape(c, "M -80 -80 Q 0 -62 80 -80", outline="#3a3f4c", ow=4)
        oval(c, 0, -150, 17, 21, "#e8c34a", outline=OUT, ow=5)


def sergeant_back(c):
    navy = "#1c2742"
    shape(c, "M -62 150 Q -186 158 -206 262 L -224 900 L 224 900 L 206 262 Q 186 158 62 150 Z", navy, outline=OUT)
    for sgn in (-1, 1):
        with xf(c, sgn * 142, 178, rot=sgn * 9):
            rr(c, -46, -17, 92, 34, 8, "#27345a", outline=OUT, ow=5)
            for k in range(3):
                rr(c, -24 + k * 18, -11, 9, 22, 2, "#e8c34a")
    rr(c, -34, 90, 68, 90, 20, "#cfa37f", outline=OUT)
    shape(c, "M -70 148 Q 0 122 70 148 L 62 176 Q 0 152 -62 176 Z", "#8ea3c4", outline=OUT)
    for sgn in (-1, 1):
        circ(c, sgn * 100, 8, 24, "#d9ad88", outline=OUT)
    rr(c, -100, -125, 200, 242, 90, "#d9ad88", outline=OUT)
    with clip(c, -100, -125, 200, 242, 90):
        rr(c, -110, -130, 220, 190, 0, "#2a2422")
    rr(c, -100, -125, 200, 242, 90, outline=OUT)
    shape(c, "M -136 -108 C -154 -214 154 -214 136 -108 Z", navy, outline=OUT)
    rr(c, -114, -122, 228, 42, 8, "#b3202a", outline=OUT)


def robe_man(c, look=(0, 0), blink=0.0, brow=0.0, mouth="smile", mo=0.0, body=True, glint=0.35, squint=0.0, tilt=0.0):
    skin, hair = "#e8c4a6", "#5d5650"
    robe, lapel = ROBE
    if body:
        neck_torso(c, robe, skin, wide=1.04)
        shape(c, "M -62 150 L 0 330 L 62 150 Q 0 185 -62 150 Z", mixc(skin, OUT, 0.12), outline=OUT)
        shape(c, "M -66 148 Q -150 190 -92 300 L -12 520 L 20 470 L -40 250 Z", lapel, outline=OUT)
        shape(c, "M 66 148 Q 150 190 92 300 L 26 462 L -6 420 L 40 250 Z", lapel, outline=OUT)
        for sgn in (-1, 1):
            shape(c, ["M", sgn * 120, 380, "Q", sgn * 96, 520, sgn * 126, 640], outline="#3f1522", ow=5)
        rr(c, -196, 620, 392, 34, 12, lapel, outline=OUT)
        shape(c, "M -20 620 L -34 760 L -6 760 L 0 660 L 16 772 L 42 768 L 20 620 Z", lapel, outline=OUT, ow=5)
    with _tilt(c, tilt):
        head_base(c, skin=skin)
        for sgn in (-1, 1):
            shape(c, ["M", sgn * 100, 0, "C", sgn * 112, -70, sgn * 92, -110, sgn * 60, -118, "C", sgn * 84, -80, sgn * 82, -40, sgn * 100, 0, "Z"], hair, outline=OUT, ow=5)
            shape(c, ["M", sgn * 30, 44, "Q", sgn * 46, 66, sgn * 38, 92], outline=mixc(skin, "#6a2f3a", 0.45), ow=4)  # nasolabial fold
        shape(c, "M -64 -116 C -30 -146 40 -146 68 -112 C 30 -124 -20 -124 -64 -116 Z", hair, outline=OUT, ow=5)
        for k in range(2):
            shape(c, ["M", -40, -86 + k * 14, "Q", 0, -92 + k * 14, 40, -86 + k * 14], outline=mixc(skin, "#6a2f3a", 0.35), ow=3)
        face(c, look=look, blink=blink, brow=brow, mouth=mouth, mo=mo, iris="#6b6f78", browc=hair, skin=skin, squint=squint)
        for sgn in (-1, 1):  # glasses
            rr(c, sgn * 43 - 40, -46, 80, 74, 20, "#cfe6ff", a=int(255 * glint * 0.5), outline="#1b1d24", ow=7)
            line(c, sgn * 43 - 22, -34, sgn * 43 - 4, -34, "#ffffff", 5, a=int(230 * glint))
        line(c, -4, -12, 4, -12, "#1b1d24", 7)
        for sgn in (-1, 1):
            line(c, sgn * 83, -14, sgn * 102, -20, "#1b1d24", 6)


def bystander(c, seed=0):
    """Dark figure of a volunteer, feet on y=0."""
    h = 300 + 60 * rnd(seed)
    rr(c, -62, -h + 80, 124, h, 46, "#06070c")
    circ(c, 0, -h + 44, 46, "#06070c")
    if rnd(seed + 5) > 0:
        rr(c, -52, -h - 4, 104, 40, 20, "#06070c")


# ---------- props ----------
def phone(c, lit=1.0, pressed=None, screen_text=None):
    """Push-button phone, 190x380, origin at centre. pressed = key index 0..11."""
    rr(c, -95, -190, 190, 380, 36, "#2a2e3a", outline=OUT, ow=7)
    rr(c, -86, -182, 172, 20, 10, "#3d4352")
    rr(c, -74, -162, 148, 112, 12, mixc("#1c2b22", "#bdf7c6", lit), outline=OUT, ow=5)
    if screen_text:
        text(c, screen_text, 0, -96, 30, "#12301c", "mono", a=int(255 * lit))
        for k in range(4):
            rr(c, 34 + k * 9, -148 - k * 4, 6, 8 + k * 4, 2, "#12301c", a=int(200 * lit))
    rr(c, -34, -36, 68, 30, 14, "#3b4150", outline=OUT, ow=4)
    for i in range(12):
        kx, ky = -62 + (i % 3) * 62, 28 + (i // 3) * 42
        on = pressed == i
        rr(c, kx - 24, ky - 15, 48, 30, 9, "#bdf7c6" if on else mixc("#3b4150", "#7fae8a", 0.25 * lit), outline=OUT, ow=4)
        text(c, "123456789*0#"[i], kx, ky + 8, 20, "#12301c" if on else "#c8d2e0", "bold")


def point_hand(c, skin=SKIN, sleeve="#1f2d4d", cuff="#c9d6ea"):
    """Pointing right hand; fingertip at origin, arm going down."""
    rr(c, -44, 262, 170, 900, 30, sleeve, outline=OUT)
    rr(c, 60, 300, 50, 860, 20, mixc(sleeve, "#000000", 0.35), a=140)
    rr(c, -52, 240, 186, 52, 16, cuff, outline=OUT)
    with xf(c, -54, 172, rot=-28):
        rr(c, -22, -10, 46, 98, 22, skin, outline=OUT)
    rr(c, -34, 110, 144, 150, 42, skin, outline=OUT)
    for k in range(3):
        rr(c, 20 + k * 31, 96, 34, 74, 16, skin, outline=OUT)
        line(c, 28 + k * 31, 150, 46 + k * 31, 150, mixc(skin, OUT, 0.3), 4)
    rr(c, -19, 0, 38, 168, 19, skin, outline=OUT)
    shape(c, "M -9 8 Q 0 2 9 8", outline=mixc(skin, OUT, 0.3), ow=4)
    rr(c, -11, 6, 22, 26, 9, "#f7ddc8", a=150)
    for y in (74, 82):
        line(c, -10, y, 10, y, mixc(skin, OUT, 0.3), 3)


def boot(c, color="#0a0a0e"):
    """Side-view boot, sole on y=0, toe to the right."""
    shape(c, "M -60 -170 L 10 -170 L 14 -62 Q 96 -52 104 -8 L 104 0 L -62 0 Z", color)


def patrol_car(c, flash=0.0):
    """Side view, ~520 wide, wheels on y=0, heading right."""
    shadow(c, 0, 4, 300, 26, 170)
    shape(c, "M -250 -40 L -250 -110 Q -236 -128 -170 -134 L -112 -200 Q -100 -212 -70 -212 L 96 -212 Q 120 -210 138 -190 L 186 -132 Q 250 -122 256 -92 L 256 -40 Z", "#e9edf2", outline=OUT)
    shape(c, "M -250 -92 L 256 -92 L 256 -62 L -250 -62 Z", "#1d4fc2")
    shape(c, "M -98 -190 L -20 -190 L -20 -136 L -146 -136 Z", "#1a2233", outline=OUT, ow=5)
    shape(c, "M 0 -190 L 92 -190 Q 108 -188 120 -174 L 150 -136 L 0 -136 Z", "#1a2233", outline=OUT, ow=5)
    line(c, -86, -180, -120, -144, "#5a6a8a", 5, a=160)
    line(c, 20, -180, 4, -144, "#5a6a8a", 5, a=160)
    text(c, "ПОЛИЦИЯ", 0, -70, 20, "#ffffff", "black")
    rr(c, 232, -118, 22, 18, 6, "#fff3c8", outline=OUT, ow=4)
    rr(c, -252, -112, 12, 22, 4, "#ff3b30", outline=OUT, ow=4)
    for wx in (-150, 160):
        circ(c, wx, -38, 44, "#15161c", outline=OUT)
        circ(c, wx, -38, 18, "#8d93a0")
        circ(c, wx, -38, 6, "#15161c")
    rr(c, -52, -236, 44, 24, 8, mixc("#7a1a1a", "#ff3b30", flash), outline=OUT, ow=5)
    rr(c, -4, -236, 44, 24, 8, mixc("#16245e", "#3d7bff", 1 - flash), outline=OUT, ow=5)
