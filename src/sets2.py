"""Part 2: new sets, props and people, and the layer builders its shots are assembled from.

A builder (`v_…` = a full view, `o_…` = something laid over it) returns `f(c, t, u, d)`; scenes2.py lists them per shot.
Times passed to builders are absolute film times (from `at(…)`).
"""
from stage import *
from stage import _bg_tower, _bg_street, _store
from shared import *
from shared import _bg_radio, _door_macro, _bg_play, _corr_side

ROBE, COAT, JACKET = chars.ROBE, ("#23262f", "#3a4050"), "#2f4aa0"
MAN_SKIN, SERG_SKIN = "#e8c4a6", "#e9bd98"
LAMP = (330, 318)


def val(x, t):
    return x(t) if callable(x) else x


# =====================================================================
# People
# =====================================================================
def op3(c, look=(0, 0), blink=0.0, brow=0.0, mouth="flat", mo=0.0, headset=False, tilt=0.0):
    """The operator of line 3: tired, unshaven, short dark hair."""
    skin, hair = "#dcb594", "#201c1e"
    chars.neck_torso(c, "#2b3a55", skin, wide=1.1)
    shape(c, "M -62 150 L 0 235 L 62 150 Q 0 185 -62 150 Z", "#c9d6ea", outline=OUT)
    rr(c, 70, 300, 96, 50, 10, "#c8262e", outline=OUT, ow=5)
    text(c, "112", 118, 339, 36, "#ffffff", "black")
    with chars._tilt(c, tilt):
        chars.head_base(c, skin=skin)
        with clip(c, -100, -125, 200, 242, 90):
            oval(c, 0, 96, 86, 46, "#3a4a66", a=44)
        chars.face(c, look=look, blink=blink, brow=brow, mouth=mouth, mo=mo, iris="#3d4c5e", browc=hair, skin=skin, bags=True)
        shape(c, "M -104 -24 C -118 -152 118 -152 104 -24 C 92 -84 44 -108 0 -106 C -44 -108 -92 -84 -104 -24 Z", hair, outline=OUT)
        shape(c, "M -70 -98 C -40 -120 10 -124 46 -112", outline="#3a3436", ow=6)
        if headset:
            chars.headset(c)


def op3_back(c):
    shape(c, "M -62 150 Q -180 158 -204 262 L -222 900 L 222 900 L 204 262 Q 180 158 62 150 Z", "#2b3a55", outline=OUT)
    rr(c, -34, 90, 68, 90, 20, "#c9a487", outline=OUT)
    shape(c, "M -74 146 Q 0 118 74 146 L 66 178 Q 0 150 -66 178 Z", "#c9d6ea", outline=OUT)
    for sgn in (-1, 1):
        circ(c, sgn * 102, 8, 22, "#cfa98a", outline=OUT)
    rr(c, -104, -128, 208, 248, 94, "#cfa98a", outline=OUT)
    with clip(c, -104, -128, 208, 248, 94):
        rr(c, -110, -134, 220, 176, 0, "#201c1e")
    rr(c, -104, -128, 208, 248, 94, outline=OUT)
    shape(c, "M -118 -6 C -132 -186 132 -186 118 -6", outline=OUT, ow=24)
    shape(c, "M -118 -6 C -132 -186 132 -186 118 -6", outline="#3a4050", ow=13)
    for sgn in (-1, 1):
        rr(c, sgn * 118 - 20, -34, 40, 86, 16, "#2b303c", outline=OUT)


def man_back(c):
    """The man in his coat, seen from behind."""
    skin, hair = "#d9b596", "#5d5650"
    shape(c, "M -62 150 Q -190 158 -210 262 L -228 1400 L 228 1400 L 210 262 Q 190 158 62 150 Z", COAT[0], outline=OUT)
    line(c, 0, 240, 0, 1400, OUT, 5, a=150)
    rr(c, -34, 96, 68, 80, 20, skin, outline=OUT)
    shape(c, "M -84 150 Q 0 116 84 150 L 100 212 Q 0 172 -100 212 Z", COAT[1], outline=OUT)
    for sgn in (-1, 1):
        circ(c, sgn * 100, 8, 24, skin, outline=OUT)
    rr(c, -100, -125, 200, 242, 90, skin, outline=OUT)
    with clip(c, -100, -125, 200, 242, 90):
        rr(c, -110, -62, 220, 200, 0, hair)
        oval(c, 0, -70, 78, 34, skin)
    rr(c, -100, -125, 200, 242, 90, outline=OUT)


def misha_hood(c, look=(0, 0), blink=0.0, brow=-0.6, mouth="flat", mo=0.0, wide=0.0, tilt=0.0):
    """Misha in the other boy's jacket, the hood pulled down to his eyes."""
    dark = "#263c86"
    chars.neck_torso(c, JACKET, wide=0.9)
    shape(c, "M -78 150 Q 0 232 78 150 Q 100 196 62 232 Q 0 262 -62 232 Q -100 196 -78 150 Z", dark, outline=OUT)
    line(c, 0, 250, 0, 1400, OUT, 5)
    with chars._tilt(c, tilt):
        shape(c, "M -150 150 C -196 -40 -152 -200 0 -200 C 152 -200 196 -40 150 150 Z", dark, outline=OUT)
        chars.misha(c, look=look, blink=blink, brow=brow, mouth=mouth, mo=mo, wide=wide, body=False)
        shape(c, "M -136 96 C -180 -60 -142 -180 0 -180 C 142 -180 180 -60 136 96 C 134 -24 96 -70 0 -72 C -96 -70 -134 -24 -136 96 Z",
              JACKET, outline=OUT)
        shape(c, "M -96 -124 C -50 -156 50 -156 96 -124", outline="#4a66c0", ow=7)


def finger_up(c, t, t0, cx, cy, s, skin, sleeve, cuff):
    """A finger raised to the lips of a head drawn at (cx, cy) with scale s, from time t0."""
    if t0 is None or t < t0 - 0.1:
        return
    k = ss(t - t0 + 0.1, 0, 0.25)
    chars.LIGHT = -1
    with xf(c, cx + 8, cy + s * 40 + (1 - k) * 900, 0.62 * s, 4):
        chars.point_hand(c, skin=skin, sleeve=sleeve, cuff=cuff)


def portrait(c, t, draw, bg, light, rim=None, cx=540, cy=860, s=2.0, seed=1.0):
    """A figure in head units over a backdrop bg(c, dx, dy), lit by a light map, swaying slightly."""
    sx, sy = 7 * noise1(t * 0.3, seed), 4 * noise1(t * 0.26, seed + 3)
    bg(c, -sx, -sy)

    def fig(cv):
        with xf(cv, cx + sx * 0.4, cy + 1.2 * math.sin(t * 1.2), s):
            draw(cv)

    lit(c, record(fig), light, rim=rim)


# =====================================================================
# Sets
# =====================================================================
def _bg_stairwell(c):
    c.drawPaint(P("#151c30"))
    rr(c, 640, 300, 300, 430, 6, "#0c1226", outline=OUT, ow=8)
    line(c, 790, 300, 790, 730, OUT, 6)
    line(c, 640, 515, 940, 515, OUT, 6)
    glow(c, 790, 520, 620, "#5a78d8", 100)
    for k in range(-2, 10):
        x, y = -PAD + k * 150, 1560 - k * 100
        rr(c, x, y, 156, 900, 0, "#0c101c", outline=OUT, ow=6)
        line(c, x + 8, y + 7, x + 148, y + 7, "#232b42", 5)
    for k in range(10):
        x = -PAD + 60 + k * 150
        line(c, x, 1250 - (x + PAD) * 0.667, x, 1530 - (x + PAD) * 0.667, "#2a3450", 8)
    line(c, -PAD - 20, 1264, W + PAD, 475, "#3a4668", 18)


def bg_stairwell(dark=0):
    def f(c, dx, dy):
        backdrop(c, "stairwell", _bg_stairwell, dx, dy, blur=7)
        tint(c, "#03040a", dark)
    return f


def bg_hall(warm=1.0):
    return lambda c, dx, dy: hall_bg(c, warm, dx, dy)


def _landing(c):
    """Landing of the 11th floor: flat 43, the sensor lamp over it, the flight going up on the right."""
    vgrad(c, "#3a3644", "#201e28", 200, 1300)
    c.drawRect(skia.Rect.MakeLTRB(-PAD, 1300, W + PAD, H + PAD), P("#131218"))
    for k in range(-6, 14):
        line(c, 540 + (k - 4) * 70, 1300, 540 + (k - 4) * 300, H + PAD, "#1c1a22", 5)
    line(c, -PAD, 1300, W + PAD, 1300, OUT, 8)
    p = ["M", 560, 1300]
    for k in range(7):
        x, y = 560 + k * 90, 1300 - k * 95
        p += ["L", x, y - 95, "L", x + 90, y - 95]
    p += ["L", W + PAD, 635, "L", W + PAD, 1300, "Z"]
    shape(c, p, "#1b1924", outline=OUT, ow=8)
    for k in range(7):
        line(c, 568 + k * 90, 1212 - k * 95, 642 + k * 90, 1212 - k * 95, "#2e2b38", 5)
    rr(c, 128, 500, 404, 812, 6, "#15131a", outline=OUT, ow=8)
    rr(c, 150, 520, 360, 780, 4, "#4a2626", outline=OUT, ow=8)
    rr(c, 180, 560, 300, 300, 4, outline=OUT, ow=4, oa=120)
    rr(c, 180, 900, 300, 360, 4, outline=OUT, ow=4, oa=120)
    rr(c, 270, 440, 120, 56, 10, "#c9a24a", outline=OUT, ow=6)
    text(c, "43", 330, 484, 44, INK, "black")
    circ(c, 330, 720, 12, "#15141a", outline="#c9a24a", ow=4)
    rr(c, 462, 880, 26, 90, 10, "#c9a24a", outline=OUT, ow=5)
    rr(c, 160, 1306, 340, 30, 6, "#2a2630")
    rr(c, LAMP[0] - 80, LAMP[1] - 18, 160, 36, 14, "#8d8a80", outline=OUT, ow=6)
    circ(c, LAMP[0] + 124, LAMP[1], 14, "#2a2d36", outline=OUT, ow=5)


def landing(c, t, light=1.0, door=0.0, serg=True, people=None, boy_look=(0.0, 0.2), hand=0.0):
    """light = the sensor lamp (0 dark … 1 on); door = how far flat 43 is open; people = None | "out" | "lock"."""
    blit(c, cached("landing", _landing))
    L = clamp(light)
    lq = round(L * 4) / 4
    lm = radial_light(("landing", lq), LAMP[0], LAMP[1] + 60, 1500, mixc("#3a3f5c", "#fff0d0", lq), mixc("#101220", "#4a4458", lq))
    chars.LIGHT = -1
    if serg:  # one flight up, in the shadow of the upper landing, keeping perfectly still
        def fig(cv):
            with xf(cv, 912, 505, 0.5):
                for sgn in (-1, 1):
                    rr(cv, sgn * 52 - 46, 500, 92, 300, 26, "#141c30", outline=OUT, ow=8)
                    rr(cv, sgn * 52 - 52, 780, 118, 44, 16, "#0a0a0e", outline=OUT, ow=8)
                cv.save()
                cv.clipRect(skia.Rect.MakeLTRB(-400, -400, 400, 560))
                chars.sergeant(cv, look=(-0.8, 0.7), radio=True)
                cv.restore()
        lit(c, record(fig), radial_light(("landserg", lq), LAMP[0], LAMP[1] + 60, 1500, "#8a8fa8", mixc("#262a40", "#4a4e66", lq)),
            rim=(8, -4, "#7f9cf0", 0.6))
        shadow(c, 960, 640, 300, 420, 70 * L)
    for k in range(7):  # banister in front of the upper flight
        x = 605 + k * 90
        line(c, x, 1040 - (x - 560) * 1.056, x, 1205 - k * 95, "#2a3450", 7)
    line(c, 560, 1040, W + PAD, 1040 - (W + PAD - 560) * 1.056, "#3a4668", 14)
    tint(c, "#03040a", 196 * (1 - L))
    if L < 0.98:
        glow(c, 1010, 420, 560, "#3a55a8", 70 * (1 - L))  # what little the stair window gives
    if door > 0.01:  # the flat's own light in the doorway and across the floor
        w = 360 * clamp(door)
        with clip(c, 150, 520, w, 780):
            grad(c, 150, 520, 360, 780, "#ffcf8a", "#7a4a30")
            glow(c, 330, 700, 420, "#fff0c8", 150)
        shape(c, ["M", 150, 1300, "L", 150 + w, 1300, "L", 150 + w + 420, H, "L", -160, H, "Z"], "#ffc070", a=70)
    if people:
        def fig2(cv):
            if people == "lock":
                with xf(cv, 330, 742, 0.6):
                    man_back(cv)
                    line(cv, 150, 330, 215, 250, OUT, 62)  # the arm reaching for the lock
                    line(cv, 150, 330, 215, 250, COAT[0], 50)
            else:
                chars.ROBE = COAT
                with xf(cv, 400, 742, 0.6):
                    chars.robe_man(cv, look=(0.5, 0.5), mouth="flat", glint=0.6)
                chars.ROBE = ROBE
            with xf(cv, 596, 1010, 0.46):
                misha_hood(cv, look=boy_look, wide=0.6, blink=blink(t, 0.4))
            if hand > 0:  # the sergeant's hand comes down on his shoulder
                hx, hy = 436 + (1 - hand) * 240, 846 - (1 - hand) * 320
                line(cv, hx + 330, hy - 430, hx + 44, hy - 56, OUT, 88)
                line(cv, hx + 330, hy - 430, hx + 44, hy - 56, "#1c2742", 76)
                line(cv, hx + 64, hy - 82, hx + 40, hy - 50, "#27345a", 82)
                with xf(cv, hx, hy, 1.0, -38):
                    rr(cv, -66, -22, 30, 62, 13, SERG_SKIN, outline=OUT, ow=5)
                    for k in range(4):
                        rr(cv, -44 + k * 22, 28, 21, 64, 10, SERG_SKIN, outline=OUT, ow=5)
                    rr(cv, -46, -42, 92, 92, 30, SERG_SKIN, outline=OUT, ow=7)
        with clip(c, -10, 0, W + 20, 1300):
            lit(c, record(fig2), lm, rim=(-8, -4, "#ffc070", 0.5 * clamp(door + L)))
    if L > 0.02:
        rr(c, LAMP[0] - 80, LAMP[1] - 18, 160, 36, 14, "#fff3c8", a=255 * L)
        glow(c, LAMP[0], LAMP[1] + 60, 760, "#ffe8b0", 150 * L)
        cone(c, LAMP[0], LAMP[1], math.pi / 2, 1200, 0.5, "#fff2c0", 46 * L)
    circ(c, LAMP[0] + 124, LAMP[1], 5, "#ff4b3b" if L > 0.5 else "#5a1a16")


def lock_macro(c, t, turns, dark=0.0):
    """The lock of flat 43, close; turns = how far the key has gone round (0…2)."""
    c.drawPaint(P("#3a1e1e"))
    for x in range(30, W, 46):
        line(c, x + 8 * rnd(x), 0, x + 8 * rnd(x + 3), H, "#000000", 3, a=26)
    rr(c, 276, 420, 540, 700, 44, "#000000", a=90)
    rr(c, 264, 404, 540, 700, 44, "#c9a24a", outline=OUT, ow=10)
    rr(c, 284, 424, 500, 120, 30, "#ffffff", a=40)
    circ(c, 534, 690, 150, "#8d94a6", outline=OUT, ow=10)
    circ(c, 534, 690, 118, "#6a7184", outline=OUT, ow=6)
    with xf(c, 534, 690, 1.0, turns * 360):
        rr(c, -17, -96, 34, 192, 14, "#15141a")
    rr(c, 440, 930, 190, 96, 18, "#15141a", outline=OUT, ow=6)
    rr(c, 448, 938, 174 * clamp(turns / 2), 80, 12, "#c8d0dc")  # the bolt going home
    tint(c, "#03040a", 200 * dark)


def phone_macro(c, t, lit_=1.0, key=None, press=0.0, cover=0.0, vol=0.0, screen="112"):
    """Misha's phone in the dark of the storage room; key = "green" | "red" being pressed, cover = his palm over the speaker."""
    backdrop(c, "store", _store, blur=5)
    tint(c, "#04050a", 170)
    glow(c, 540, 700, 820, "#9dffb4", 80 * lit_)
    shadow(c, 560, 800, 330, 520, 150)
    with xf(c, 540, 770, 2.25, -4):
        chars.phone(c, lit=lit_, screen_text=screen)
        for sx, name, colr, hot in ((-62, "green", "#1b7a44", "#5dffa0"), (62, "red", "#8a1a22", "#ff6a6a")):
            on = key == name and press > 0.5
            circ(c, sx, -21, 17, hot if on else colr, outline=OUT, ow=4)
        if vol > 0:  # volume bar across the screen
            for k in range(6):
                rr(c, -58 + k * 20, -86 - k * 7, 14, 16 + k * 7, 3, "#12301c", a=255 if k < round(vol * 6) else 60)
    skin, skd = "#cdbb9e", "#8a7a62"
    if key:
        kx, ky = (398, 724) if key == "green" else (682, 704)
        tx, ty = kx + 46 * (1 - press) + 26, ky + 60 * (1 - press) + 70
        with xf(c, 830, 1560, 1.0, -14):
            rr(c, -250, -330, 640, 1100, 150, skin, outline=OUT, ow=8)
        line(c, 830, 1400, tx, ty, OUT, 150)
        line(c, 830, 1400, tx, ty, skin, 134)
        with xf(c, tx, ty, 1.0, -40):
            rr(c, -40, -52, 80, 70, 30, "#e6dcc8", outline=OUT, ow=5)
        if press > 0.5:
            glow(c, kx, ky, 170, "#5dffa0" if key == "green" else "#ff6a6a", 150)
    if cover > 0:  # the other hand clamped over the speaker
        with xf(c, 520, 290 - (1 - cover) * 420, 1.0, 6):
            rr(c, -330, -330, 560, 400, 120, skin, outline=OUT, ow=8)
            for k in range(4):
                rr(c, -300 + k * 128, 20, 118, 150, 56, skin, outline=OUT, ow=7)
                line(c, -270 + k * 128, 96, -212 + k * 128, 96, skd, 5)


def battery_macro(c, t, out):
    """The phone on his palm, the back cover off; out 0…1 = the battery coming away."""
    c.drawPaint(P("#0c0709"))
    glow(c, 540, 760, 900, "#6a2a34", 70)
    rr(c, 130, 1290, 860, 800, 70, ROBE[0], outline=OUT, ow=10)
    rr(c, 100, 1240, 920, 120, 30, ROBE[1], outline=OUT, ow=10)
    rr(c, 170, 520, 760, 800, 170, "#d9b596", outline=OUT, ow=10)
    for k in range(3):
        shape(c, ["M", 260, 900 + k * 120, "Q", 540, 860 + k * 120, 820, 910 + k * 120], outline="#b08f76", ow=5)
    with xf(c, 470, 880, 2.0, -8):
        rr(c, -95, -190, 190, 380, 36, "#2a2e3a", outline=OUT, ow=7)
        rr(c, -72, -90, 144, 210, 10, "#0e1014", outline=OUT, ow=5)
        for k in range(3):
            rr(c, -48 + k * 36, -82, 22, 12, 3, "#c9a24a")
        circ(c, 0, -140, 16, "#111318", outline=OUT, ow=4)
    with xf(c, lerp(486, 760, out), lerp(900, 560, out), 2.0, lerp(-8, 16, out)):
        rr(c, -62, -4, 132, 192, 10, "#000000", a=90)
        rr(c, -68, -96, 132, 192, 10, "#3a4050", outline=OUT, ow=6)
        rr(c, -68, -96, 132, 44, 10, "#4a5264")
        text(c, "3.7V", -2, 30, 34, "#c8d2e0", "mono")
        for k in range(3):
            rr(c, -46 + k * 36, -92, 22, 10, 3, "#c9a24a")


def cuffs_macro(c, t, k):
    """Two wrists in coat sleeves and the handcuffs closing on them; k 0…1."""
    backdrop(c, "landing_soft", _landing, blur=16)
    tint(c, "#05060c", 150)
    glow(c, 540, 760, 760, "#7f9cf0", 50)
    for sgn in (-1, 1):
        with xf(c, 540 + sgn * 150, 800, 1.0, sgn * 24):
            rr(c, -110, -900, 220, 900, 60, COAT[0], outline=OUT, ow=10)
            rr(c, -120, -70, 240, 90, 26, COAT[1], outline=OUT, ow=10)
            rr(c, -78, 0, 156, 250, 70, "#d9b596", outline=OUT, ow=10)
    gap = lerp(60, 0, k)
    for sgn in (-1, 1):
        x = 540 + sgn * 132
        c.drawArc(skia.Rect.MakeLTRB(x - 118, 760 - gap, x + 118, 996 - gap), 180, 180, False, S(OUT, 46))
        c.drawArc(skia.Rect.MakeLTRB(x - 118, 760 - gap, x + 118, 996 - gap), 180, 180, False, S("#c8d0dc", 30))
        c.drawArc(skia.Rect.MakeLTRB(x - 118, 760, x + 118, 996), 0, 180, False, S(OUT, 46))
        c.drawArc(skia.Rect.MakeLTRB(x - 118, 760, x + 118, 996), 0, 180, False, S("#aab4c4", 30))
        c.drawArc(skia.Rect.MakeLTRB(x - 104, 772 - gap, x + 104, 980 - gap), 200, 60, False, S("#ffffff", 6, 150))
    for i in range(3):
        oval(c, 500 + i * 40, 880, 26, 16, outline=OUT, ow=16)
        oval(c, 500 + i * 40, 880, 26, 16, outline="#aab4c4", ow=8)


def key_macro(c, t):
    blit(c, cached("corr_side_b", lambda cv: _corr_side(cv), blur=10))
    tint(c, "#05060c", 110)
    glow(c, 560, 720, 700, "#ffd890", 60 + 20 * pulse(t, 1.6))
    with xf(c, 560, 700, 1.0, -22 + 3 * math.sin(t * 1.4)):
        rr(c, -34, -40, 68, 520, 24, "#c9a24a", outline=OUT, ow=10)
        for k in range(3):
            rr(c, 30, 300 + k * 56, 60 - k * 12, 34, 6, "#c9a24a", outline=OUT, ow=8)
        circ(c, 0, -150, 150, "#c9a24a", outline=OUT, ow=10)
        circ(c, 0, -150, 66, "#0c0608", outline=OUT, ow=10)
        arc(c, 0, -150, 118, 200, 80, "#ffe9a8", 12)
    with xf(c, 330, 520, 1.0, 30):  # thumb and forefinger
        rr(c, -330, -90, 420, 150, 70, MAN_SKIN, outline=OUT, ow=10)
        rr(c, -360, 80, 400, 150, 70, MAN_SKIN, outline=OUT, ow=10)
        rr(c, -900, -160, 560, 460, 60, ROBE[0], outline=OUT, ow=10)


def mic_icon(c, x, y, s, muted, a=255):
    with xf(c, x, y, s):
        circ(c, 4, 6, 74, "#000000", a=a * 0.4)
        circ(c, 0, 0, 74, INK, a=a * 0.94, outline=RED if muted else GRN, ow=7, oa=a)
        rr(c, -17, -46, 34, 60, 17, "#ffffff", a=a)
        arc(c, 0, -4, 32, 20, 140, "#ffffff", 7, a=a)
        line(c, 0, 28, 0, 46, "#ffffff", 7, a=a)
        if muted:
            line(c, -46, -46, 46, 46, RED, 13, a=a)


def radio(c, t, label="ОПЕРАТОР 112", mode="talk", clicks=(), dark=0.0):
    """The sergeant's radio in his hand. mode: talk = a voice coming in, line = the phone line patched through, idle."""
    blit(c, cached("bg_radio", _bg_radio))
    tint(c, "#03040a", 150 * dark)
    text(c, label, 540, 520, 38 if len(label) < 14 else 30, CYAN, "mono")
    for k in range(7):
        if mode == "line":
            h = 26 + 300 * line_amp(t - (6 - k) * 0.05) * (0.6 + 0.4 * abs(rnd(k + int(t * 20))))
        elif mode == "talk":
            h = 30 + 170 * abs(noise1(t * 9, k * 1.7)) * (0.25 + 0.75 * talk(t))
        else:
            h = 22
        rr(c, 352 + k * 44, 800 - h / 2, 26, h, 10, CYAN)
    since = min([t - b for b in clicks if t >= b], default=9.0)
    on = since < 0.17
    circ(c, 640, 1090, 16, GRN if on else ("#ff4b3b" if (t * 2) % 1 < 0.6 else "#5a1a16"), outline=OUT, ow=5)
    if since < 0.5:  # the transmit key under his thumb
        glow(c, 320, 820, 260, GRN, 200 * (1 - since / 0.5))
        c.drawCircle(320, 820, 60 + since * 520, S("#bdf7c6", 7, 220 * (1 - since / 0.5)))
    rr(c, 262, 760 + (6 if on else 0), 60, 130, 20, "#3a4050" if not on else GRN, outline=OUT, ow=7)


def lines_board(c, t, hot=None, calm=False):
    """The shift's eight lines on a monitor; hot = (line number, status text, colour) of the one that matters."""
    rows = ("ДТП · 04:12", "ПОЖАР · 01:37", "СВОБОДНА · 04:12", "СКОРАЯ · 02:05", "СВОБОДНА · 01:10", "ПЕРЕРЫВ", "СВОБОДНА · 00:41", "ДТП · 00:58")
    for i, s in enumerate(rows):
        x, y = 124 + (i % 2) * 424, 470 + (i // 2) * 148
        colr, fg, st = "#101c36", "#8fb0e0", s
        if hot and hot[0] == i + 1:
            st, colr, fg = hot[1], mixc("#101c36", hot[2], 0.35 + 0.25 * pulse(t, 0.5)), "#ffffff"
            glow(c, x + 204, y + 62, 300, hot[2], 70)
        elif i == 6:
            colr, fg = "#12305a", "#ffffff"
        rr(c, x, y, 408, 124, 16, colr, outline=hot[2] if hot and hot[0] == i + 1 else "#2b4a80", ow=4)
        text(c, f"Л-{i + 1:02d}", x + 22, y + 50, 38, "#ffffff", "black", "l")
        text(c, st, x + 22, y + 98, 27, fg, "mono", "l")
        if i == 6:
            plate(c, "МАРИНА", x + 330, y + 34, 20, INK, CYAN, "mono", pad=10, r=6)


# =====================================================================
# View builders
# =====================================================================
def v_marina(s=2.4, cy=820, cx=540, look=(0, 0.1), brow=-0.3, wide=0.0, mouth="flat", mood="cool", headset=True, shout=None,
             after="o", reach=0.0, typing=0.0):
    """Marina at her desk. mouth="talk" follows the voice track; shout = time she yells (mouth, shake, flash), then `after`."""
    def f(c, t, u, d):
        us = None if shout is None else t - shout
        on = us is not None and 0 <= us < 0.85
        m = "shout" if on else (after if us is not None and us >= 0.85 else val(mouth, t))
        chars.HEADSET = headset
        c.save()
        if on:
            c.translate(int(9 * math.sin(t * 71)), int(7 * math.sin(t * 53)))
        marina_shot(c, t, s, cy, cx, val(look, t), val(brow, t), val(wide, t), m, mood, val(reach, t), typing)
        c.restore()
        chars.HEADSET = True
        if on:
            tint(c, RED, 60 * math.exp(-us / 0.25))
            for k in range(14):
                a = math.radians(k * 360 / 14 + 8)
                r0, r1 = 520 + 60 * rnd(k), 1100
                line(c, cx + r0 * math.cos(a), cy + r0 * math.sin(a) * 1.4, cx + r1 * math.cos(a), cy + r1 * math.sin(a) * 1.4, "#ffffff", 14, a=200)
    return f


def _palm(cv):
    """Misha's hand over the top of the phone (boy_shot head units)."""
    rr(cv, -84, 104, 150, 74, 30, chars.SKIN, outline=OUT, ow=5)
    for k in range(4):
        rr(cv, -80 + k * 36, 150, 32, 40, 14, chars.SKIN, outline=OUT, ow=4)


def v_boy(s=1.8, cy=640, cx=540, look=(0, 0.45), wide=0.7, beeps=None, cover=0.0, light=1.0, brow=-0.7, mouth="wavy", tears=0.0,
          door=False, freeze=False, palm=False):
    def f(c, t, u, d):
        boy_shot(c, 100.0 if freeze else t, s=s, cy=cy, look=val(look, t), wide=wide, beeps=TL.beeps[beeps] if beeps else (),
                 cover=val(cover, t), light=light, brow=brow, mouth=mouth, cx=cx, door=door, tears=tears, extra=_palm if palm else None)
    return f


def v_man(s=1.8, cy=820, cx=540, look=(0, 0), mouth="smile", squint=0.0, warm=1.0, glint=0.35, brow=0.0, side=None, phone=False,
          hush=None, coat=False):
    """The owner of flat 43 in his hallway. phone = Misha's phone at his ear; hush = time he raises a finger to his lips."""
    def f(c, t, u, d):
        cloth = COAT if coat else ROBE
        chars.ROBE = cloth
        man_shot(c, t, s, cy, cx, val(look, t), mouth, val(squint, t), warm, glint, val(brow, t), side)
        chars.ROBE = ROBE
        if phone:
            px, py = cx + 126 * s, cy + 36 * s
            line(c, cx + 250 * s, cy + 520 * s, px + 30, py + 80, OUT, 64 * s)
            line(c, cx + 250 * s, cy + 520 * s, px + 30, py + 80, mixc(cloth[0], "#000000", 0.35), 56 * s)
            glow(c, px - 30, py - 40, 150 * s, "#9dffb4", 90)
            with xf(c, px, py, 0.5 * s, 10):
                chars.phone(c, lit=0.9, screen_text="112")
            for k in range(4):
                rr(c, px + 14 * s, py - 46 * s + k * 34 * s, 62 * s, 30 * s, 14 * s, mixc(MAN_SKIN, "#000000", 0.3), outline=OUT, ow=5)
        finger_up(c, t, hush, cx, cy, s, MAN_SKIN, cloth[0], cloth[1])
    return f


def v_serg(s=2.3, cy=860, cx=540, look=(0, 0), mouth="flat", brow=0.2, dark=110, hush=None, radio_=True):
    """The sergeant in the stairwell."""
    q = round(dark / 60)
    k = q * 60 / 255
    lm = radial_light(("serg2", q), 790, 520, 1500, mixc("#dfe6ff", "#4a5680", k), mixc("#2a3050", "#0c0e18", k))

    def f(c, t, u, d):
        chars.LIGHT = 1
        lk = val(look, t)
        portrait(c, t, lambda cv: chars.sergeant(cv, lk, blink(t, 0.9), val(brow, t), "open" if mouth == "talk" else mouth,
                                                 talk(t) if mouth == "talk" else 0.0, radio=radio_, tilt=1.5 * lk[0]),
                 bg_stairwell(dark), lm, (10, -4, "#6f8fe0", 0.5), cx, cy, s, 14.0)
        finger_up(c, t, hush, cx, cy, s, SERG_SKIN, "#1c2742", "#27345a")
    return f


def v_hood(s=2.4, cy=860, cx=540, look=(0, 0), wide=0.6, mouth="flat", brow=-0.5, bg=None, warm=True, radio_at=None):
    """Misha in the hood. radio_at = time the sergeant's radio comes up beside him."""
    lm = radial_light(("hood", warm), 330, 300, 1700, "#fff0d0" if warm else "#dfe6ff", "#3a3450" if warm else "#2a3050")

    def f(c, t, u, d):
        chars.LIGHT = -1
        lk = val(look, t)
        m = val(mouth, t)
        portrait(c, t, lambda cv: misha_hood(cv, lk, blink(t, 0.4), brow, "open" if m == "talk" else m, talk(t) if m == "talk" else 1.0,
                                             val(wide, t), tilt=1.5 * noise1(t * 0.6, 9.0) - 4 * lk[1]),
                 bg or bg_landing(1.0), lm, (-10, -4, "#ffcf8a" if warm else "#7f9cf0", 0.5), cx, cy, s, 5.0)
        if radio_at is not None and t >= radio_at - 0.1:
            k = ss(t, radio_at - 0.1, radio_at + 0.35)
            with xf(c, 890, 1010 + (1 - k) * 700, 1.0, -8):
                line(c, -40, -150, -40, -330, OUT, 22)
                line(c, -40, -150, -40, -330, "#2a2d36", 12)
                rr(c, -110, -160, 220, 420, 28, "#15171d", outline=OUT, ow=9)
                rr(c, -84, -130, 168, 70, 10, "#2d3440", outline=OUT, ow=5)
                for i in range(5):
                    h = 14 + 44 * line_amp(t) * abs(rnd(i + int(t * 20)))
                    rr(c, -64 + i * 30, -96 - h / 2, 16, h, 6, CYAN)
                for y in range(0, 160, 30):
                    line(c, -70, y, 70, y, "#0a0b0f", 9)
                circ(c, 70, 200, 12, GRN)
                rr(c, 40, 250, 240, 700, 60, "#1c2742", outline=OUT, ow=9)
                for i in range(3):
                    rr(c, 60, -20 + i * 78, 110, 66, 32, SERG_SKIN, outline=OUT, ow=8)
    return f


def bg_landing(light=1.0, blur=8):
    def f(c, dx, dy):
        backdrop(c, ("landing_bd", blur), _landing, dx, dy, blur=blur)
        glow(c, LAMP[0] + dx, LAMP[1] + 60 + dy, 900, "#ffe8b0", 120 * light)
        tint(c, "#03040a", 215 * (1 - light))
    return f


def v_fig(draw, bg, light, rim=None, cx=540, cy=860, s=2.0, seed=1.0, side=-1):
    """Any figure: draw(cv, t) in head units."""
    def f(c, t, u, d):
        chars.LIGHT = side
        portrait(c, t, lambda cv: draw(cv, t), bg, light, rim, cx, cy, s, seed)
    return f


def v_op3(s=2.4, cy=830, look=(0, 0.3), brow=0.0, mouth="flat", headset=False, speak=None):
    """The operator of line 3 at his desk; speak = (t0, t1) while his unheard line runs."""
    lm = radial_light(("op3", s, cy), 540 - 140 * s, cy + 300 * s, 900 * s, "#ffffff", "#56669c")

    def draw(cv, t):
        mo, m = 0.0, mouth
        if speak and speak[0] <= t < speak[1]:
            m, mo = "open", 0.25 + 0.6 * abs(math.sin(t * 9.0)) * (0.5 + 0.5 * math.sin(t * 3.1 + 1))
        op3(cv, val(look, t), blink(t, 2.9), val(brow, t), m, mo, headset, tilt=1.2 * noise1(t * 0.4, 3.0))
        desk(cv, t, alarm=0.25)
        chars.marina_arms(cv, t)

    return v_fig(draw, lambda c, dx, dy: ops_bg(c, 0.0, s >= 2.7, dx - 30, dy, "cool"), lm, (10, -7, CYAN, 0.6), 540, cy, s, 21.0)


def v_coat(s=2.6, cy=880, cx=540, look=(0, 0), mouth="flat", squint=0.0, glint=0.6, brow=0.0, hush=None, light=1.0):
    """The man in his coat, out on the landing."""
    lm = radial_light(("coat", light), LAMP[0], LAMP[1], 1900, mixc("#3a3f5c", "#fff0d0", light), mixc("#101220", "#5a4a50", light))

    def f(c, t, u, d):
        lk = val(look, t)

        def draw(cv, t):
            chars.ROBE = COAT
            chars.robe_man(cv, lk, blink(t, 2.2), val(brow, t), ("open" if talk(t) > 0.12 else "flat") if mouth == "talk" else mouth,
                           talk(t) if mouth == "talk" else 0.0, glint=glint, squint=val(squint, t), tilt=1.5 * lk[0])
            chars.ROBE = ROBE
        v_fig(draw, bg_landing(light), lm, (-10, -4, "#ffcf8a", 0.45), cx, cy, s, 11.0)(c, t, u, d)
        finger_up(c, t, hush, cx, cy, s, MAN_SKIN, COAT[0], COAT[1])
    return f


def v_ui(body=None, title=None, accent=CYAN, back="marina", slump=0.0):
    """A monitor seen over the operator's shoulder; body(c, t, u, d) draws on the screen."""
    def f(c, t, u, d):
        acc = val(accent, t)
        ui_view(c, t, acc, slump=slump, back=back == "marina")
        if back == "op3":
            sx = 5 * noise1(t * 0.4, 4.4)

            def fig(cv):
                with xf(cv, 540 + sx, 1716 + 2 * math.sin(t * 1.1), 1.9):
                    op3_back(cv)
            lit(c, record(fig), radial_light("uiback", 540, 1180, 1100, "#dfe6ff", "#3a4268"), rim=(0, -12, acc, 0.85))
        ttl = val(title, t)
        if ttl:
            panel(c, 90, 350, 900, 730, ttl, acc)
        if body:
            body(c, t, u, d)
    return f


def v_stairs(speed=1.5, tone="#1a2236", g=1.9, cx=520, cy=1080, dark=0):
    def f(c, t, u, d):
        stairs_view(c, t, cx=cx, cy=cy, speed=speed, tone=tone, g=g)
        tint(c, "#03040a", dark)
    return f


def v_door_in(light=0.0, feet=(), boy=True, hole=True):
    """From inside the storage room, looking at its door."""
    dim = radial_light(("boyback", "phone"), 540, 1560, 1000, "#b4d6c0", "#10141c")

    def f(c, t, u, d):
        L = val(light, t)
        if L >= 0.5 or not boy:
            return door_inside(c, t, L, val(feet, t), boy)
        door_inside(c, t, L, val(feet, t), False)
        glow(c, 540, 1500, 1000, "#9dffb4", 44 + 6 * math.sin(t * 2.6))
        rr(c, 250, 330, 580, 690, 4, outline="#2c4038", ow=7)
        rr(c, 300, 390, 480, 250, 4, outline="#22322c", ow=5)
        rr(c, 300, 690, 480, 280, 4, outline="#22322c", ow=5)
        if hole:
            circ(c, 780, 700, 16, "#2c4038")
        back_figure(c, t, "boy", 540, 1740, 1.7, "#9dffb4", dim)
    return f


def v_corr(turn=1.0):
    return lambda c, t, u, d: corridor_side(c, t, val(turn, t))


def v_phone(**kw):
    return lambda c, t, u, d: phone_macro(c, t, **{k: val(v, t) for k, v in kw.items()})


def v_radio(label="ОПЕРАТОР 112", mode="talk", clicks=None, dark=0.0):
    return lambda c, t, u, d: radio(c, t, label, mode, TL.beeps[clicks] if clicks else (), dark)


def v_landing(light=1.0, door=0.0, serg=True, people=None, boy_look=(0.0, 0.2), hand=0.0, zoom=None):
    """zoom = (scale, focus x, focus y): push in on a part of the landing."""
    def f(c, t, u, d):
        c.save()
        if zoom:
            z, fx, fy = zoom
            c.translate(540, 800)
            c.scale(z, z)
            c.translate(-fx, -fy)
        landing(c, t, val(light, t), val(door, t), serg, val(people, t), val(boy_look, t), val(hand, t))
        c.restore()
    return f


def v_over(light=1.0, door=0.0, people="lock", boy_look=(0.7, -0.8), hand=0.0):
    """Over the sergeant's shoulder, down at the door of flat 43."""
    inner = v_landing(light, door, False, people, boy_look, hand, zoom=(1.3, 420, 900))

    def f(c, t, u, d):
        inner(c, t, u, d)
        back_figure(c, t, "serg", 800, 1790, 1.75, rimc="#ffe8b0" if val(light, t) > 0.5 else "#5a78d8")
    return f


def v_curtain(z=(1.0, 2.7), pull=(0.0, 1.0), t0=None, t1=None):
    def f(c, t, u, d):
        a, b = (t0, t1) if t0 is not None else (t - u, t - u + d)
        k = ss(t, a, b)
        curtain_view(c, t, lerp(z[0], z[1], k), lerp(pull[0], pull[1], ss(t, a + (b - a) * 0.35, b)))
    return f


def v_tower(car=1.0, lights=1.0):
    """The block from the yard. car: 1 = the patrol car is parked there, →0 = it drives off to the left."""
    def f(c, t, u, d):
        blit(c, cached("bg_tower", _bg_tower))
        k, L = val(car, t), val(lights, t)
        fl = (t * 3.5) % 1.0 < 0.5
        x = lerp(-420, 520, k)
        glow(c, x, 1720, 820, "#ff3b30" if fl else "#3d7bff", 120 * L * clamp(k * 3))
        if k > 0.02:
            with xf(c, x, 1770 + 2 * math.sin(t * 18) * (k < 0.98), 1.0, sx=-1.0, sy=1.0):
                chars.patrol_car(c, (1.0 if fl else 0.0) * L)
    return f


def v_street(x0=540, x1=540, lights=1.0, t0=None, t1=None):
    """The patrol car on the street, side on, moving from x0 to x1 during [t0, t1] (default: the whole shot)."""
    def f(c, t, u, d):
        a, b = (t0, t1) if t0 is not None else (t - u, t - u + d)
        x = lerp(x0, x1, ss(t, a, b))
        backdrop(c, "street", _bg_street, -(x - 460) * 0.05, 0)
        fl = (t * 3.5) % 1.0 < 0.5
        lc = "#ff3b30" if fl else "#3d7bff"
        L = val(lights, t)
        tint(c, lc, 20 * L)
        glow(c, x, 780, 820, lc, 130 * L)
        for (px, py, rx) in ((260, 1560, 240), (820, 1700, 300)):
            glow(c, px, py, rx, lc, 110 * L, ry=40)
        with xf(c, x, 1092 + 2 * math.sin(t * 18), 1.25, sx=-1.25, sy=1.25):
            chars.patrol_car(c, (1.0 if fl else 0.0) * L)
    return f


def v_nursery(dark=0, close=False):
    def f(c, t, u, d):
        bg_nursery(c, -6 * noise1(t * 0.3, 2.0), 0, dark=dark)
        if close:
            shadow(c, 470, 1540, 420, 60, 160)
            with xf(c, 470, 900, 2.1):
                nightstand(c, t)
        else:
            with xf(c, 170, 900, 1.2):
                nightstand(c, t)
            shadow(c, 760, 1270, 500, 60, 150)
            with xf(c, 340, 990, 1.22):
                bed(c, t)
        motes(c, t, 12, seed=8, color="#ffe6b0", a=70, box=(0, 400, 560, 1050), speed=6)
    return f


def v_poster(s=0.95, city=True):
    def f(c, t, u, d):
        if city:
            bg_city(c, t, -10 * noise1(t * 0.3, 1.0), 0)
            beams(c, t)
            glow(c, 540, 680, 780, RED, 50 + 40 * pulse(t, 0.9))
        else:
            c.drawPaint(P("#0a0f1a"))
            glow(c, 540, 730, 700, "#fff0d0", 70)
        k = pop(u, 0.3)
        poster(c, 540, 720 + (1 - k) * 60, s * (0.85 + 0.15 * k), -2.5 + 0.6 * math.sin(t * 0.8))
        if city:
            crowd(c, t, 1990, 7)
    return f


def v_city(n=300):
    def f(c, t, u, d):
        bg_city(c, t, 0, 0)
        beams(c, t * 1.6, 9)
        beams(c, t * 1.3 + 4, 8, 1080)
        k = int(lerp(0, n, ss(u, 0.05, 0.8)))
        text(c, str(k), 546, 700, 330, "#000000", "black", a=120)
        text(c, str(k), 540, 690, 330, "#ffffff", "black", outline=OUT, ow=18)
        plate(c, "ЧЕЛОВЕК ИСКАЛИ", 540, 800, 56, INK, YEL, outline=OUT, ow=7)
        crowd(c, t, 1990, 9, seed=4)
    return f


def v_play():
    def f(c, t, u, d):
        blit(c, cached("bg_play", _bg_play))
        motes(c, t, 14, seed=5, color="#ffb060", a=150, box=(0, 300, W, 1500), speed=-40, size=(4, 8))
    return f


def v_doormacro(dark=0.0, peep=None, hand=None):
    """Door 43 close up. peep(t) = brightness of the light in the peephole; hand(t) 0…1 = a finger nearing the bell."""
    def f(c, t, u, d):
        c.drawPaint(P("#0a090c"))
        blit(c, cached(("door_macro", 2), _door_macro(2)))
        if hand is not None:
            k = val(hand, t)
            chars.LIGHT = -1
            with xf(c, 860 + 150 * (1 - k), 736 + 220 * (1 - k), 1.45, -30):
                chars.point_hand(c, skin=SERG_SKIN, sleeve="#1c2742", cuff="#27345a")
        tint(c, "#03040a", 200 * val(dark, t))
        if peep is not None:
            p = val(peep, t)
            circ(c, 390, 760, 12, mixc("#15141a", "#ffe2a0", p))
            glow(c, 390, 760, 150, "#ffcf70", 190 * p)
    return f


def v_finger(drop=0.5, tremble=0.0, op=False, title=None):
    """The hang-up button; op = the hand is the other operator's."""
    def f(c, t, u, d):
        if op:
            finger_shot(c, t, val(drop, t), tremble, title or "ЛИНИЯ 03 · ТРУБКА", "#2b3a55", "#c9d6ea", "#dcb594")
        else:
            finger_shot(c, t, val(drop, t), tremble, title or "ЛИНИЯ 07 · ТРУБКА")
    return f


def v_split(left, right):
    return lambda c, t, u, d: split(c, lambda: left(c, t, u, d), lambda: right(c, t, u, d))


def v_fn(fn):
    return lambda c, t, u, d: fn(c, t)


# =====================================================================
# Overlays
# =====================================================================
def o_plate(s, x, y, size=44, fg="#ffffff", bg="#d3202b", t0=None, face="mono", rot=0.0, until=None):
    """A label that pops in at t0 (default: 0.2 s into the shot)."""
    def f(c, t, u, d):
        us = u - 0.2 if t0 is None else t - t0
        if us <= 0 or (until is not None and t >= until):
            return
        with xf(c, x, y, pop(us), rot):
            plate(c, val(s, t), 0, 0, size, fg, bg, face, outline=OUT, ow=6, ls=2 if face == "mono" else 0)
    f.pops = (t0,)
    return f


def o_stamp(s, x, y, t0, color="#d3202b", rot=-6, size=120):
    f = lambda c, t, u, d: stamp(c, s, x, y, t - t0, color, rot, size)
    f.hits = (t0,)
    return f


def o_legend():
    return lambda c, t, u, d: legend(c, 255 * ss(u, 0.1, 0.4))


def o_rule(t1, t2, a="1 ГУДОК — ДА", b="2 ГУДКА — НЕТ"):
    def f(c, t, u, d):
        for k, (s, tk, fg, bg) in enumerate(((a, t1, INK, GRN), (b, t2, "#ffffff", "#d3202b"))):
            if t > tk:
                with xf(c, 540, 372 + k * 110, pop(t - tk)):
                    plate(c, s, 0, 0, 62, fg, bg, outline=OUT, ow=7)
    return f


def o_rings(x, y, color="#bdf7c6", r0=80, r1=460, n=3, speed=0.9, a=200, t0=None, until=None, arc=None):
    """Sound spreading from a point: full rings, or arcs when arc = (start angle, sweep)."""
    def f(c, t, u, d):
        if (t0 is not None and t < t0) or (until is not None and t >= until):
            return
        for k in range(n):
            q = (t * speed + k / n) % 1.0
            r = lerp(r0, r1, q)
            p = S(color, 7, a * (1 - q))
            if arc:
                c.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), arc[0], arc[1], False, p)
            else:
                c.drawCircle(x, y, r, p)
    return f


def o_tint(color, a, t0=None, decay=None):
    def f(c, t, u, d):
        us = u if t0 is None else t - t0
        if us >= 0:
            tint(c, color, val(a, t) * (math.exp(-us / decay) if decay else 1.0))
    return f


def o_cards(cards, y0=400, size=54, x=540):
    """A chain of thoughts: (text, time, plate colour), each dropping in under the last."""
    def f(c, t, u, d):
        for i, (s, t0, bg) in enumerate(cards):
            if t > t0:
                with xf(c, x, y0 + i * 100, pop(t - t0)):
                    plate(c, s, 0, 0, size, "#ffffff", bg, outline=OUT, ow=7)
                if i:
                    poly(c, [(x - 20, y0 - 64 + i * 100), (x + 20, y0 - 64 + i * 100), (x, y0 - 44 + i * 100)], "#ffffff")
    f.pops = tuple(t0 for _, t0, _ in cards)
    return f


def o_mic(x, y, s=1.0, muted=True, t0=None, flip=None):
    """Microphone badge; flip = time its state reverses."""
    def f(c, t, u, d):
        us = u - 0.15 if t0 is None else t - t0
        if us <= 0:
            return
        m = muted if flip is None or t < flip else not muted
        k = pop(us) * (1 + 0.25 * math.exp(-max(t - flip, 0) / 0.1) if flip is not None and t >= flip else 1)
        mic_icon(c, x, y, s * k, m)
        plate(c, "МИКРОФОН ВЫКЛ" if m else "МИКРОФОН ВКЛ", x, y + 118 * s, 26, "#ffffff" if m else INK, "#d3202b" if m else GRN, "mono", pad=12, r=8)
    return f


def o_big(s, x=540, y=760, size=300, color="#ffffff", t0=None, face="mono"):
    """Big numerals; s may be a function of time."""
    def f(c, t, u, d):
        if t0 is not None and t < t0:
            return
        st = val(s, t)
        text(c, st, x + 6, y + 10, size, "#000000", face, a=120)
        text(c, st, x, y, size, val(color, t), face, outline=OUT, ow=16)
    return f


def o_wave(x=150, y=900, w=780, h=200, color=CYAN, window=3.4, lw=5):
    return lambda c, t, u, d: wave(c, x, y, w, h, t, val(color, t), window=window, lw=lw)


def o_glow(x, y, r, color, a):
    return lambda c, t, u, d: glow(c, x, y, r, color, val(a, t))


def o_fn(fn):
    return lambda c, t, u, d: fn(c, t, u, d)
