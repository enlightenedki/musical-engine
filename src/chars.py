"""Cut-out characters and props. Head units: half-width = 100, origin at head centre."""
import math

import skia

from gfx import *

SKIN = "#f1c9a5"
MOUTH = "#5a1420"


def eye(c, x, y, r, look=(0, 0), blink=0.0, iris="#5b4a3a", skin=SKIN, squint=0.0, tight=False, side=1):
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
    ix, iy = x + look[0] * r * 0.4, y + look[1] * r * 0.4
    circ(c, ix, iy, r * 0.54, iris)
    circ(c, ix, iy, r * 0.29, "#0c0c10")
    circ(c, ix - r * 0.17, iy - r * 0.19, r * 0.12, "#ffffff")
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


def mouth_shape(c, y, kind="flat", mo=0.0):
    if kind == "open" and mo < 0.12:
        kind = "flat"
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
        oval(c, 0, y, rx, ry, outline=OUT, ow=6)


def face(c, kid=False, look=(0, 0), blink=0.0, brow=0.0, mouth="flat", mo=0.0, tight=False, wide=0.0,
         iris="#5b4a3a", browc="#3a2a26", skin=SKIN, squint=0.0, bags=False, nose=True):
    ex, ey, r = (46, 2, 38) if kid else (43, -8, 33)
    r *= 1 + 0.14 * wide
    for sgn in (-1, 1):
        eye(c, sgn * ex, ey, r, look, blink, iris, skin, squint, tight, sgn)
        by = ey - r - (10 if tight else 15) - 6 * wide
        d = -brow * 11
        line(c, sgn * (ex + 25), by + d * 0.6, sgn * (ex - 22), by - d, browc, 10)
        if bags:
            shape(c, ["M", sgn * ex - 20, ey + r + 7, "Q", sgn * ex, ey + r + 15, sgn * ex + 20, ey + r + 7], outline="#b98f76", ow=4)
    if nose:
        ny = 26 if kid else 22
        shape(c, ["M", -5, ny, "Q", 9, ny + 9, -3, ny + 17], outline=mixc(skin, OUT, 0.55), ow=5)
    mouth_shape(c, 66 if kid else 72, mouth, mo)


def head_base(c, kid=False, skin=SKIN):
    for sgn in (-1, 1):
        circ(c, sgn * (106 if kid else 100), 8, 24, skin, outline=OUT)
    if kid:
        rr(c, -110, -112, 220, 222, 106, skin, outline=OUT)
        for sgn in (-1, 1):
            circ(c, sgn * 70, 52, 20, "#e89a8c", a=70)
    else:
        rr(c, -100, -125, 200, 242, 90, skin, outline=OUT)


def neck_torso(c, color, skin=SKIN, wide=1.0):
    rr(c, -34, 90, 68, 90, 20, mixc(skin, OUT, 0.18), outline=OUT)
    w = 190 * wide
    shape(c, ["M", -62, 150, "Q", -w + 20, 158, -w, 262, "L", -w - 14, 1400, "L", w + 14, 1400, "L", w, 262,
              "Q", w - 20, 158, 62, 150, "Q", 0, 185, -62, 150, "Z"], color, outline=OUT)
    for sgn in (-1, 1):  # arm seams
        line(c, sgn * (w - 62), 330, sgn * (w - 58), 1400, OUT, 5, a=170)


# ---------- cast ----------
def marina(c, look=(0, 0), blink=0.0, brow=0.0, mouth="flat", mo=0.0, wide=0.0, body=True):
    hair = "#3b2a2a"
    if body:
        neck_torso(c, "#1f2d4d")
        shape(c, "M -62 150 L 0 235 L 62 150 Q 0 185 -62 150 Z", "#c9d6ea", outline=OUT)
        shape(c, "M -62 150 L -92 205 L -22 262 L 0 235 Z", "#182340", outline=OUT)
        shape(c, "M 62 150 L 92 205 L 22 262 L 0 235 Z", "#182340", outline=OUT)
        rr(c, 70, 300, 96, 50, 10, "#c8262e", outline=OUT, ow=5)
        text(c, "112", 118, 339, 36, "#ffffff", "black")
    circ(c, -8, -168, 52, hair, outline=OUT)
    oval(c, 0, -30, 114, 128, hair, outline=OUT)
    head_base(c)
    face(c, look=look, blink=blink, brow=brow, mouth=mouth, mo=mo, wide=wide, iris="#4a6a58", browc=hair, bags=True)
    shape(c, "M -103 -18 C -112 -132 -42 -150 8 -140 C 70 -150 112 -112 103 -18 C 96 -70 62 -100 22 -106 C -18 -70 -68 -58 -103 -18 Z", hair, outline=OUT)
    # headset
    shape(c, "M -116 -6 C -130 -182 130 -182 116 -6", outline=OUT, ow=24)
    shape(c, "M -116 -6 C -130 -182 130 -182 116 -6", outline="#3a4050", ow=13)
    for sgn in (-1, 1):
        rr(c, sgn * 116 - 19, -32, 38, 82, 16, "#2b303c", outline=OUT)
    circ(c, 116, -8, 5, "#4fd0ff")
    shape(c, "M 116 44 Q 110 108 52 104", outline=OUT, ow=11)
    shape(c, "M 116 44 Q 110 108 52 104", outline="#3a4050", ow=5)
    oval(c, 46, 103, 14, 10, "#2b303c", outline=OUT, ow=5)


def misha(c, look=(0, 0), blink=0.0, brow=-0.6, mouth="wavy", mo=0.0, wide=0.0, body=True, tight=False, smile=False):
    hair = "#6b4a32"
    if body:
        neck_torso(c, "#e8862e", wide=0.86)
        shape(c, "M -78 150 Q 0 232 78 150 Q 100 196 62 232 Q 0 262 -62 232 Q -100 196 -78 150 Z", "#d2741f", outline=OUT)
        line(c, 0, 250, 0, 1400, OUT, 5)
    head_base(c, kid=True)
    face(c, kid=True, look=look, blink=blink, brow=0.0 if smile else brow, mouth="smile" if smile else mouth, mo=mo,
         wide=wide, iris="#5d7fa8", browc=hair, tight=tight)
    shape(c, "M -113 -6 C -128 -150 128 -150 113 -6 C 104 -40 92 -58 74 -66 L 58 -40 L 40 -70 L 18 -44 L -4 -72 L -28 -46 L -50 -70 L -70 -46 C -92 -44 -104 -32 -113 -6 Z", hair, outline=OUT)


def son(c, tight=True, blink=0.0):
    hair = "#27221f"
    head_base(c, kid=True)
    face(c, kid=True, tight=tight, blink=blink, brow=0.9 if tight else 0.0, mouth="flat", browc=hair)
    shape(c, "M -113 -4 C -130 -152 130 -152 113 -4 C 100 -52 70 -78 30 -74 L 10 -52 L -10 -76 C -60 -76 -100 -50 -113 -4 Z", hair, outline=OUT)


def sergeant(c, look=(0, 0), blink=0.0, brow=0.2, mouth="flat", mo=0.0, body=True, radio=False):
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
        rr(c, -150, 318, 86, 34, 8, "#27345a", outline=OUT, ow=5)
        text(c, "ПОЛИЦИЯ", -107, 343, 16, "#dfe7f5", "bold")
        if radio:
            rr(c, 84, 250, 62, 112, 12, "#15171d", outline=OUT)
            rr(c, 94, 262, 42, 30, 5, "#2d3440")
            line(c, 128, 250, 128, 196, OUT, 8)
            circ(c, 136, 300, 5, "#ff4b3b")
    head_base(c, skin=skin)
    rr(c, -100, -100, 200, 60, 20, "#2a2422")  # short hair under the cap
    face(c, look=look, blink=blink, brow=brow, mouth=mouth, mo=mo, iris="#4a3b2c", browc="#2a2422", skin=skin)
    # peaked cap
    shape(c, "M -132 -118 C -150 -214 150 -214 132 -118 Z", navy, outline=OUT)
    rr(c, -110, -128, 220, 40, 8, "#b3202a", outline=OUT)
    shape(c, "M -112 -90 Q 0 -66 112 -90 L 100 -72 Q 0 -44 -100 -72 Z", "#0d0f15", outline=OUT)
    oval(c, 0, -150, 17, 21, "#e8c34a", outline=OUT, ow=5)


def robe_man(c, look=(0, 0), blink=0.0, brow=0.0, mouth="smile", mo=0.0, body=True, glint=0.35, squint=0.0):
    skin, hair, robe = "#e8c4a6", "#5d5650", "#5c2132"
    if body:
        neck_torso(c, robe, skin, wide=1.04)
        shape(c, "M -62 150 L 0 330 L 62 150 Q 0 185 -62 150 Z", mixc(skin, OUT, 0.12), outline=OUT)
        shape(c, "M -66 148 Q -150 190 -92 300 L -12 520 L 20 470 L -40 250 Z", "#7c3145", outline=OUT)
        shape(c, "M 66 148 Q 150 190 92 300 L 26 462 L -6 420 L 40 250 Z", "#7c3145", outline=OUT)
        rr(c, -196, 620, 392, 34, 12, "#7c3145", outline=OUT)
    head_base(c, skin=skin)
    for sgn in (-1, 1):
        shape(c, ["M", sgn * 100, 0, "C", sgn * 112, -70, sgn * 92, -110, sgn * 60, -118, "C", sgn * 84, -80, sgn * 82, -40, sgn * 100, 0, "Z"], hair, outline=OUT, ow=5)
    shape(c, "M -64 -116 C -30 -146 40 -146 68 -112 C 30 -124 -20 -124 -64 -116 Z", hair, outline=OUT, ow=5)
    face(c, look=look, blink=blink, brow=brow, mouth=mouth, mo=mo, iris="#6b6f78", browc=hair, skin=skin, squint=squint)
    for sgn in (-1, 1):  # glasses
        rr(c, sgn * 43 - 40, -46, 80, 74, 20, "#cfe6ff", a=int(255 * glint * 0.5), outline="#1b1d24", ow=7)
    line(c, -4, -12, 4, -12, "#1b1d24", 7)
    for sgn in (-1, 1):
        line(c, sgn * 83, -14, sgn * 102, -20, "#1b1d24", 6)


# ---------- props ----------
def phone(c, lit=1.0, pressed=None, screen_text=None):
    """Push-button phone, 190x380, origin at centre. pressed = key index 0..11."""
    rr(c, -95, -190, 190, 380, 36, "#2a2e3a", outline=OUT, ow=7)
    rr(c, -74, -162, 148, 112, 12, mixc("#1c2b22", "#bdf7c6", lit), outline=OUT, ow=5)
    if screen_text:
        text(c, screen_text, 0, -96, 30, "#12301c", "mono", a=int(255 * lit))
    rr(c, -34, -36, 68, 30, 14, "#3b4150", outline=OUT, ow=4)
    for i in range(12):
        kx, ky = -62 + (i % 3) * 62, 28 + (i // 3) * 42
        on = pressed == i
        rr(c, kx - 24, ky - 15, 48, 30, 9, "#bdf7c6" if on else mixc("#3b4150", "#7fae8a", 0.25 * lit), outline=OUT, ow=4)
        text(c, "123456789*0#"[i], kx, ky + 8, 20, "#12301c" if on else "#c8d2e0", "bold")


def point_hand(c, skin=SKIN, sleeve="#1f2d4d", cuff="#c9d6ea"):
    """Pointing right hand; fingertip at origin, arm going down."""
    rr(c, -44, 262, 170, 900, 30, sleeve, outline=OUT)
    rr(c, -52, 240, 186, 52, 16, cuff, outline=OUT)
    with xf(c, -54, 172, rot=-28):
        rr(c, -22, -10, 46, 98, 22, skin, outline=OUT)
    rr(c, -34, 110, 144, 150, 42, skin, outline=OUT)
    for k in range(3):
        rr(c, 20 + k * 31, 96, 34, 74, 16, skin, outline=OUT)
    rr(c, -19, 0, 38, 168, 19, skin, outline=OUT)
    shape(c, "M -9 8 Q 0 2 9 8", outline=mixc(skin, OUT, 0.3), ow=4)


def boot(c, color="#0a0a0e"):
    """Side-view boot, sole on y=0, toe to the right."""
    shape(c, "M -60 -170 L 10 -170 L 14 -62 Q 96 -52 104 -8 L 104 0 L -62 0 Z", color)


def patrol_car(c, flash=0.0):
    """Side view, ~520 wide, wheels on y=0, heading right."""
    shape(c, "M -250 -40 L -250 -110 Q -236 -128 -170 -134 L -112 -200 Q -100 -212 -70 -212 L 96 -212 Q 120 -210 138 -190 L 186 -132 Q 250 -122 256 -92 L 256 -40 Z", "#e9edf2", outline=OUT)
    shape(c, "M -250 -92 L 256 -92 L 256 -62 L -250 -62 Z", "#1d4fc2")
    shape(c, "M -98 -190 L -20 -190 L -20 -136 L -146 -136 Z", "#1a2233", outline=OUT, ow=5)
    shape(c, "M 0 -190 L 92 -190 Q 108 -188 120 -174 L 150 -136 L 0 -136 Z", "#1a2233", outline=OUT, ow=5)
    text(c, "ПОЛИЦИЯ", 0, -70, 20, "#ffffff", "black")
    for wx in (-150, 160):
        circ(c, wx, -38, 44, "#15161c", outline=OUT)
        circ(c, wx, -38, 18, "#8d93a0")
    rr(c, -52, -236, 44, 24, 8, mixc("#7a1a1a", "#ff3b30", flash), outline=OUT, ow=5)
    rr(c, -4, -236, 44, 24, 8, mixc("#16245e", "#3d7bff", 1 - flash), outline=OUT, ow=5)
