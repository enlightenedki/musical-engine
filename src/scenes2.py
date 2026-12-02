"""Part 2, the finale: shots, HUD and end card.

Each shot is a stack of layers from sets2 pinned to a word of the voiceover:
    SH(time, view, overlay, …, zoom=, tr=, grade=, loc=, name=)
tr = how we cut into it (see stage.shot), loc = where we are (for the ambience, see audio2.py).
"""
from sets2 import *
from sets2 import _bg_stairwell

NAME = "sbros_part2_final_60fps"
SIZE_LIMIT = 250e6  # too long for the 50 MB zip of part 1: delivered as one video file under this size
CRF = 24  # nine minutes at part 1's CRF 18 come to about 360 MB; this lands near 200 MB without a second encode
A, E = at, end


STAMPS, POPS = [], []  # when stamps land and labels pop in: audio2.py puts a sound on each


def SH(t0, *layers, zoom=(1.0, 1.05), tr="cut", grade=None, loc="ops", name=None):
    def fn(c, t, u, d):
        for f in layers:
            f(c, t, u, d)
    for f in layers:
        STAMPS.extend(getattr(f, "hits", ()))
        POPS.extend(t0 + 0.2 if x is None else max(x, t0) for x in getattr(f, "pops", ()))
    SHOTS.append({"t0": t0, "fn": fn, "zoom": zoom, "tr": tr, "grade": grade, "name": name or f"s{len(SHOTS):03d}", "loc": loc})


def ramp(a, b, t0, t1):
    return lambda t: lerp(a, b, ss(t, t0, t1))


def step(a, b, t0):
    return lambda t: a if t < t0 else b


def taps(*times):
    return lambda t: max([clamp(1 - abs(t - x) / 0.14) for x in times] + [0.0])


def interp(t, pts):
    return float(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))


# ---------------------------------------------------------------- story clocks (dramatic time)
T_END = A("endcard")
BUSY1, BUSY2 = A("busy1"), A("busy2")
T_CD = A("n10", "30") - 0.05  # the 30-second plate comes up
T_TAKEN = A("n12", "вызов")  # Marina has the call
RES0, RES1 = A("n16", "12"), A("n30", "девять")
T_NEW = A("n40", "через")


def e03(t):
    """Seconds the silent call has been ringing on line 3."""
    return interp(t, [(A("n10"), 0), (A("n11", "20"), 20), (A("n11", "25"), 25), (E("n11") + 0.3, 28.7), (A("n12"), 29)])


def call2(t):
    return 29 + max(t - A("n12"), 0)


def rescue_s(t):
    """Seconds until the rescue team arrives."""
    if t < RES1:
        return lerp(720, 540, clamp((t - RES0) / (RES1 - RES0)))
    return max(540 - (t - RES1) * 1.6, 300)


def new_s(t):
    return interp(t, [(A("n40", "в"), 24), (A("n40", "29"), 29), (A("n40", "30"), 30), (A("n41", "первую") - 0.1, 30), (A("n41", "первую") + 0.05, 31)])


# the phone line as the monitors show it
LINE_DEAD += [(0.0, A("n02") - 0.05), (BUSY1 + 1.15, A("n10") - 0.03), (BUSY2 + 1.25, T_NEW)]
LINE_BUSY += [(BUSY1, BUSY1 + 1.15), (BUSY2, BUSY2 + 1.25)]
LINE_BREATH += [(A("n02"), BUSY1, 0.2, 0.78), (A("n10"), A("n24"), 0.2, 0.78), (A("n24", "дыхание"), BUSY2, 0.5, 2.3)]
LINE_TALK += [(A(i), E(i)) for i in ("h01", "h02", "h03", "h04")]
LINE_HITS += [(A("n14", "шаги"), 0.6), (A("n14", "два"), 0.7), (A("n19", "три"), 0.45), (A("n19", "пять"), 0.25),
              (A("n24", "щелчок") + 0.25, 0.9), (A("n24", "шорох"), 0.35), (A("n24", "шорох") + 0.2, 0.3)]
BLINK_RED = lambda t: RED if (t * 3.2) % 1.0 < 0.5 else "#7a2a2a"


# ---------------------------------------------------------------- what the monitors show
def b_rewind(c, t, u, d):
    text(c, "ЗАПИСЬ ВЫЗОВА", 540, 480, 34, "#f0d890", "mono", ls=4)
    text(c, "-0:%02d" % round(10 * ss(u, 0.0, d * 0.7)), 540, 730, 210, "#ffffff", "mono")
    for i in range(3):
        x = 440 + i * 100 - 60 * ((t * 3) % 1.0)
        poly(c, [(x + 60, 820), (x, 870), (x + 60, 920)], YEL, a=255 - i * 60)
    wave(c, 150, 1000, 780, 90, t, YEL)


def b_sim(c, t, u, d):
    rows = (("НОМЕР", "НЕ ОПРЕДЕЛЁН", "#ffffff"), ("SIM-КАРТА", "ОТСУТСТВУЕТ", RED), ("КУДА", "112", GRN))
    for i, (k, v, vc) in enumerate(rows):
        card_row(c, 510 + i * 190, k, v, vc, 255 * ss(u, 0.05 + i * 0.25, 0.2 + i * 0.25))


def b_ended(c, t, u, d):
    glow(c, 540, 700, 760, RED, 40)
    text(c, "ВЫЗОВ", 540, 560, 120, RED, "black")
    text(c, "ЗАВЕРШЁН", 540, 690, 120, RED, "black")
    rr(c, 200, 820, 680, 120, 24, "#232a3a", outline=OUT, ow=7)
    text(c, "ПЕРЕЗВОНИТЬ", 540, 902, 62, "#5c6680", "black")
    x = ss(u, 0.5, 0.75)
    if x > 0:
        line(c, 240, 880, 240 + 600 * x, 880, RED, 14)
    text(c, "ОБРАТНЫЙ ВЫЗОВ НЕВОЗМОЖЕН", 540, 1010, 34, RED, "mono", a=255 * x)


def b_ring(c, t, u, d):
    on = (t * 3.2) % 1.0 < 0.5
    glow(c, 540, 700, 700, RED, 70 if on else 20)
    for k in range(3):
        r = 120 + ((u * 0.9 + k / 3) % 1.0) * 190
        c.drawCircle(540, 650, r, S(RED, 8, 190 * (1 - (r - 120) / 190)))
    circ(c, 540, 650, 118, RED if on else "#7a1c1c", outline=OUT, ow=8)
    oval(c, 540, 600, 80, 30, "#ffffff", a=40)
    text(c, "112", 540, 690, 110, "#ffffff", "black")
    text(c, "НОМЕР НЕ ОПРЕДЕЛЁН", 540, 900, 46, "#dfe7f5", "mono", ls=2)
    wave(c, 150, 990, 780, 90, t, RED)


def b_board(hot=None):
    return lambda c, t, u, d: lines_board(c, t, hot and (hot[0], val(hot[1], t), hot[2]))


def b_transfer(c, t, u, d):
    k = ss(t, T_TAKEN, A("n12", "у") + 0.3)
    for x, name, colr in ((150, "Л-03", mixc("#4a1218", "#1a1c26", k)), (590, "Л-07", mixc("#1a1c26", "#12305a", k))):
        rr(c, x + 6, 550, 340, 220, 24, "#000000", a=90)
        rr(c, x, 540, 340, 220, 24, colr, outline=OUT, ow=8)
        text(c, name, x + 170, 690, 110, "#ffffff", "black")
    if k > 0:
        glow(c, 760, 650, 300, GRN, 110 * k)
        line(c, 500, 650, 500 + 60 * k, 650, GRN, 18)
        poly(c, [(552 + 30 * k, 618), (598 + 30 * k, 650), (552 + 30 * k, 682)], GRN)
    text(c, "0:29", 540, 990, 170, mixc(RED, GRN, k), "mono")


def b_breath(c, t, u, d):
    text(c, "ВРЕМЯ ВЫЗОВА", 540, 480, 34, "#a0c8f0", "mono", ls=4)
    text(c, mmss(call2(t)), 540, 700, 230, "#ffffff", "mono")
    wave(c, 150, 900, 780, 200, t, CYAN, window=3.4)
    plate(c, "ДЫХАНИЕ", 800, 1010, 30, INK, CYAN, "mono", pad=16, a=255 * (0.55 + 0.45 * pulse(t, 0.78)))


def b_line(color=CYAN):
    return lambda c, t, u, d: wave(c, 130, 760, 820, 420, t, val(color, t), window=2.6, lw=7)


def b_rescue(c, t, u, d):
    text(c, "ДО ПРИБЫТИЯ", 540, 480, 34, "#f0d890", "mono", ls=4)
    text(c, mmss(rescue_s(t)), 540, 720, 230, "#ffffff", "mono")
    plate(c, "СТАЛЬ РЕЖУТ БОЛГАРКОЙ", 540, 900, 38, INK, YEL, "mono", ls=1)


def b_dead(c, t, u, d):
    text(c, "НЕТ", 540, 610, 150, "#5a6078", "black")
    text(c, "СВЯЗИ", 540, 770, 150, "#5a6078", "black")
    wave(c, 150, 900, 780, 60, t, "#5a6078")


def b_timer(c, t, u, d):
    text(c, "ВРЕМЯ ВЫЗОВА", 540, 480, 34, "#a0c8f0", "mono", ls=4)
    text(c, "0:%02d" % new_s(t), 540, 730, 250, "#ffffff", "mono")
    wave(c, 150, 930, 780, 120, t, CYAN, window=3.4)


# ---------------------------------------------------------------- one-off layers
def two_steps(c, t, u, d):
    us = t - A("n16", "двух")
    if us > -0.3:
        for k in range(2):
            a = 255 * ss(us, -0.3 + k * 0.25, -0.15 + k * 0.25)
            with xf(c, 830 + k * 66, 1060 - k * 16, 1.0, 62):
                rr(c, -15, -34, 30, 52, 14, YEL, a=a, outline=OUT, ow=5, oa=a)
                rr(c, -12, 24, 24, 20, 9, YEL, a=a, outline=OUT, ow=5, oa=a)
    if us > 0:
        with xf(c, 800, 940, pop(us), -4):
            plate(c, "2 ШАГА", 0, 0, 58, INK, YEL, outline=OUT, ow=7)


def headset_off(c, t, u, d):
    k = ss(t, A("n27", "снимает"), A("n27", "снимает") + 0.7)
    with xf(c, 540 + 430 * k, 820 - 300 * k, 2.6, 28 * k):
        chars.headset(c)


def photo_card(c, t, u, d):
    with xf(c, 880, 460, 1.0, 5):
        rr(c, -104, -118, 224, 256, 14, "#000000", a=110)
        rr(c, -112, -128, 224, 256, 14, "#9fc4e8", outline=OUT, ow=8)
        with clip(c, -108, -124, 216, 248, 10):
            chars.LIGHT = -1
            with xf(c, 0, 4, 0.78):
                chars.misha(c, smile=True)
        plate(c, "МИША?", 0, 150, 40, INK, YEL, outline=OUT, ow=6)


def fisheye(c, t):
    """What the eye behind the door sees: the landing, dark and empty."""
    c.drawPaint(P("#000000"))
    p = skia.Path()
    p.addCircle(540, 760, 430)
    c.save()
    c.clipPath(p, True)
    c.translate(540, 760)
    c.scale(0.84, 0.84)
    c.translate(-560, -900)
    landing(c, t, 0.5, 0.0, False)
    c.restore()
    sh = skia.GradientShader.MakeRadial((540, 760), 430, [col("#000000", 0), col("#000000", 0), col("#000000", 235)], [0.0, 0.55, 1.0])
    c.drawCircle(540, 760, 430, skia.Paint(Shader=sh, AntiAlias=True))
    c.drawCircle(540, 760, 440, S("#2a1c14", 30))


def empty_stairs(c, t):
    backdrop(c, "stairwell", _bg_stairwell, blur=3)
    glow(c, 160, 300, 900, "#ffe8b0", 80)


def peep_cone(c, t, u, d):
    k = ss(u, 0.0, 0.4)
    cone(c, 330, 720, math.radians(112), 1000 * k, 0.27, "#ffcf70", 120)
    circ(c, 330, 720, 16, "#ffe2a0")


def endcard(c, t, u, d):
    bg_city(c, t, 0, 0)
    tint(c, "#03040a", 150)
    a = 255 * ss(u, 0.15, 0.6)
    glow(c, 540, 820, 800, YEL, 26 * a / 255)
    plate(c, "ЧАСТЬ 2 · ФИНАЛ", 540, 600, 46, "#000000", YEL, "mono", a=a, ls=6)
    text(c, "СБРОС", 540, 830, 190, "#ffffff", "black", a=a)
    text(c, "КОНЕЦ", 540, 980, 120, YEL, "black", a=a)
    a2 = 255 * ss(u, 1.2, 1.7)
    line(c, 340, 1050, 740, 1050, "#3a3f4c", 4, a=a2)
    text(c, "КАКУЮ ИСТОРИЮ", 540, 1120, 38, "#c8d2e0", "mono", a=a2, ls=2)
    text(c, "РАССКАЗАТЬ СЛЕДУЮЩЕЙ?", 540, 1172, 38, "#c8d2e0", "mono", a=a2, ls=2)


def turns31(t):
    return ss(t, A("n31", "один") - 0.1, A("n31", "один") + 0.5) + ss(t, A("n31", "второй") - 0.1, A("n31", "второй") + 0.5)


def turns36(t):
    return ss(t, A("n36") - 0.05, A("n36") + 0.6) + ss(t, A("n36", "второй") - 0.1, A("n36", "второй") + 0.5)


DARK_MAN = dict(mouth="flat", warm=0.2, glint=0.85, side=-1)  # the owner in his unlit hallway
RING_DOOR = dict(color="#ffffff", r0=60, r1=540, n=3, speed=1.25, a=200, arc=(120, 120))  # sound coming out of the storage room

# =====================================================================
# 1. HOOK
# =====================================================================
SH(0.0, v_marina(3.2, 800, brow=-0.9, wide=1.0, mood="tense", shout=0.1), o_stamp("КРИЧИ!", 540, 420, 0.3, size=170),
   zoom=(1.0, 1.06), tr="dip", name="shout")
SH(A("n01", "одно") - 0.05, v_phone(lit_=1.0), o_rings(540, 380, r0=120, r1=640, speed=1.4, arc=(200, 140)),
   o_plate("«КРИЧИ!»", 540, 420, 84, "#ffffff", "#d3202b", face="black"), tr="whipD", loc="closet", name="phone_loud")
SH(A("n01", "и") - 0.05, v_corr(ramp(0, 1, A("n01", "и"), A("n01", "и") + 0.6)), o_rings(1000, 770, **RING_DOOR),
   o_plate("ОН СЛЫШИТ", 400, 420, 52, t0=A("n01", "выдала")), tr="flash", loc="flat", name="hears")
SH(A("n01", "которого") - 0.05, v_poster(), loc="street", zoom=(1.0, 1.06), name="poster")

# =====================================================================
# 2. TEN SECONDS AGO
# =====================================================================
SH(A("n02") - 0.05, v_ui(b_rewind, "ЛИНИЯ 07 · ЗАПИСЬ", YEL), tr="glitch", grade="flashback", name="rewind")
SH(A("n02", "человек") - 0.05, v_corr(0.0), o_tint("#ffd9a0", lambda t: 70 if t < A("n02", "свет") else 0),
   o_plate("СВЕТ ВЫКЛ", 380, 420, 46, t0=A("n02", "свет")), grade="flashback", loc="flat", name="switch")
SH(A("n02", "в", 2) - 0.05, v_man(2.9, 900, look=(0.9, 0.1), squint=0.4, **DARK_MAN), o_rings(820, 900, "#ffffff", 40, 300, 2, 0.8, 120),
   grade="flashback", loc="flat", zoom=(1.0, 1.08), name="listens")
SH(A("m01") - 0.05, v_marina(3.3, 790, brow=-0.9, wide=1.0, mood="tense", shout=A("m01")), tr="flash", grade="flashback", name="shout2")
SH(A("n03") - 0.03, v_boy(1.8, 640, look=(0, 0.6), wide=1.0, mouth="flat", brow=-1.0), o_rings(540, 1090, "#ffffff", 60, 780, 3, 1.3, 170),
   o_plate("НЕ У УХА", 790, 430, 44, INK, GRN, t0=A("n03", "не")), grade="flashback", loc="closet", name="boy_loud")
SH(A("n03", "громкость") - 0.05, v_phone(vol=ramp(0.3, 1, A("n03", "громкость"), A("n03", "максимуме"))),
   o_plate("ГРОМКОСТЬ: MAX", 540, 1060, 54, INK, YEL, t0=A("n03", "максимуме")), grade="flashback", loc="closet", name="volume")
SH(A("n03", "слово") - 0.05, v_corr(ramp(0, 1, A("n03", "слово"), A("n03", "через") + 0.4)), o_rings(1000, 770, **RING_DOOR),
   o_stamp("СЛЫШНО", 400, 430, A("n03", "через"), size=96), grade="flashback", loc="flat", name="through_door")
SH(A("n03", "миша") - 0.05, v_boy(2.6, 740, look=(0, 0.3), wide=1.0, mouth="o", brow=-1.0, tears=0.6), grade="flashback", loc="closet",
   zoom=(1.0, 1.08), name="inhale")
SH(A("n03", "зажимает") - 0.05, v_phone(cover=ramp(0, 1, A("n03", "зажимает"), A("n03", "зажимает") + 0.35), lit_=0.75),
   grade="flashback", loc="closet", name="cover")
SH(A("n03", "и") - 0.05, v_phone(cover=1.0, key="red", press=ramp(0, 1, A("n03", "красную") - 0.12, A("n03", "красную") + 0.06), lit_=0.75),
   o_stamp("СБРОС", 300, 1040, A("n03", "кнопку"), size=100), grade="flashback", loc="closet", name="red_key")
SH(A("n03", "только") - 0.05, v_boy(2.0, 660, look=(0, 0.5), wide=1.0, mouth="flat", brow=-1.0, light=0.3, palm=True),
   grade="flashback", loc="closet", name="phone_quiet")
SH(BUSY1 - 0.05, v_ui(b_line(RED), "ЛИНИЯ 07 · ТРУБКА", RED), o_plate("КОРОТКИЕ ГУДКИ", 540, 500, 54, face="black", t0=BUSY1),
   tr="glitch", name="busy1")
SH(A("n04") - 0.03, v_boy(2.3, 700, look=(0, 0.4), wide=0.9, mouth="flat", brow=-1.0, light=0.3, palm=True, tears=0.6),
   o_plate("НЕ КРИКНУЛ", 540, 400, 54, t0=A("n04", "не")), loc="closet", name="didnt")
SH(A("n04", "крикнул", 2) - 0.05, v_phone(lit_=0.3), o_stamp("ТЕЛЕФОН", 540, 430, A("n04", "его"), "#d3202b", -5, 130), loc="closet", name="phone_did")
SH(A("n04", "и") - 0.05, v_man(2.6, 900, look=(0.9, 0.2), squint=0.5, brow=0.5, **DARK_MAN),
   o_plate("УСЛЫШАЛ НЕ СЕРЖАНТ", 540, 400, 44, t0=A("n04", "не", 2)), loc="flat", zoom=(1.0, 1.09), name="heard")

# =====================================================================
# 3. WHO HE IS
# =====================================================================
SH(A("n05") - 0.03, v_poster(0.95, city=False), tr="whipL", grade="flashback", loc="none", name="recap_poster")
SH(A("n05", "вечером") - 0.05, v_play(), o_plate("19:00", 250, 380, 84, INK, YEL, face="black"), grade="flashback", loc="street", name="recap_play")
SH(A("n05", "ночью") - 0.05, v_ui(b_sim, "КАРТОЧКА ВЫЗОВА"), grade="flashback", name="recap_sim")
SH(A("n05", "говорить") - 0.05, v_boy(1.8, 660, look=(0, 0.4), wide=0.85), o_rule(A("n05", "один"), A("n05", "два")),
   grade="flashback", loc="closet", name="recap_rule")
SH(A("n05", "оператор") - 0.05, v_marina(2.3, 810, look=(0, 0.05), brow=0.3), o_stamp("КВ. 43", 760, 440, A("n05", "квартиру"), "#1faa5c", -6, 110),
   grade="flashback", name="recap_marina")
SH(A("n06") - 0.03, v_nursery(), o_plate("СЫН ХОЗЯИНА", 700, 420, 40, "#ffffff", "#27345a", t0=A("n06", "сына")), tr="whipR", grade="flashback",
   loc="flat", name="recap_son")
SH(A("n06", "сержант") - 0.05, v_stairs(), o_plate("УШЁЛ", 250, 420, 54, t0=A("n06", "ушел")), grade="flashback", loc="landing", name="recap_left")
SH(A("n06", "а") - 0.05, v_door_in(0.0), o_plate("КЛАДОВКА", 540, 400, 50, t0=A("n06", "в")), tr="glitch", loc="closet", name="closet_now")

# =====================================================================
# 4. HE IS IN NO HURRY
# =====================================================================
SH(A("n07") - 0.03, v_corr(1.0), o_plate("ЗНАЕТ", 380, 420, 54, t0=A("n07", "знает")), o_plate("ТЕЛЕФОН", 930, 400, 32, INK, GRN, t0=A("n07", "телефон")),
   tr="whipL", loc="flat", name="knows")
SH(A("n07", "ключ") - 0.05, v_fn(key_macro), o_plate("КЛЮЧ — У НЕГО", 540, 1060, 50, INK, YEL), loc="flat", name="key")
SH(A("n07", "но") - 0.05, v_door_in(0.0), o_plate("НЕ ОТКРЫВАЕТ", 540, 400, 48, t0=A("n07", "не")), loc="closet", name="not_open")
SH(A("n07", "откроет") - 0.05, v_boy(2.4, 720, look=(0.6, -0.1), wide=1.0, mouth="o", brow=-1.0, tears=0.8, light=0.35),
   o_stamp("КРИК", 540, 440, A("n07", "закричит"), "#d3202b", -4, 170), loc="closet", name="would_scream")
SH(A("n07", "а") - 0.05, v_serg(2.0, 840, look=(0.3, 0.5), dark=40), o_plate("СЕРЖАНТ — В ПОДЪЕЗДЕ", 540, 400, 40, INK, CYAN, t0=A("n07", "еще")),
   tr="whipR", loc="landing", name="still_inside")
SH(A("n07", "он", 2) - 0.05, v_man(3.0, 910, squint=0.3, **{**DARK_MAN, "mouth": "smile"}), o_plate("НЕ ТОРОПИТСЯ", 540, 400, 50, t0=A("n07", "не", 2)),
   loc="flat", zoom=(1.0, 1.09), name="no_hurry")
SH(A("n07", "когда") - 0.05, v_tower(), o_plate("ЖДЁТ, КОГДА УЕДУТ", 540, 420, 44, INK, YEL), tr="whipU", loc="street", name="waits_car")
SH(A("n08") - 0.03, v_stairs(), o_plate("ЭТАЖ 9 ↓", 250, 420, 44, INK, "#c8d2e0", t0=A("n08", "девятый"), until=A("n08", "восьмой")),
   o_plate("ЭТАЖ 8 ↓", 250, 420, 44, INK, "#c8d2e0", t0=A("n08", "восьмой")), tr="whipR", loc="landing", name="floors_down")

# =====================================================================
# 5. THE SECOND CALL
# =====================================================================
SH(A("n09") - 0.03, v_ui(b_ended, "ЛИНИЯ 07", RED, slump=0.6), tr="whipL", name="no_callback")
SH(A("n09", "но") - 0.05, v_phone(lit_=0.9), o_plate("ТОЛЬКО 112", 540, 1060, 56, INK, GRN, face="black", t0=A("n09", "один")), loc="closet", name="one_number")
SH(A("n09", "зеленая") - 0.05, v_phone(lit_=1.0, key="green", press=taps(A("n09", "кнопка") + 0.15, A("n09", "два") + 0.15, A("n09", "раза") + 0.2)),
   o_rings(540, 380, r0=120, r1=640, speed=1.4, arc=(200, 140), t0=A("n09", "раза") + 0.25), loc="closet", zoom=(1.0, 1.07), name="redial")
SH(A("n10") - 0.03, v_ui(b_ring, "ЛИНИЯ 03 · ВХОДЯЩИЙ", BLINK_RED, back="op3"), tr="flash", name="ring03")
SH(A("n10", "только") - 0.05, v_marina(2.6, 820, look=(0, 0.2), brow=-0.6, wide=0.6, mood="tense"),
   o_plate("ЛИНИЯ 07 · ТИШИНА", 540, 400, 40, INK, CYAN, t0=A("n10", "не")), name="not_marina")
SH(A("n10", "система") - 0.05, v_ui(b_board((3, "ВХОДЯЩИЙ ВЫЗОВ", RED)), "ЛИНИИ · СМЕНА 3"),
   o_plate("ДОЛЬШЕ ВСЕХ", 760, 420, 36, INK, YEL, t0=A("n10", "дольше")), tr="whipR", name="board")
SH(A("n10", "третья") - 0.05, v_op3(2.3, 830, look=(0.1, 0.4), brow=0.1), o_plate("ЛИНИЯ 03", 540, 400, 56, INK, "#b9c6e2", face="black"),
   tr="whipL", name="op3")
SH(A("n10", "в") - 0.05, v_ui(b_line(), "ЛИНИЯ 03 · ТРУБКА", back="op3"), o_plate("ТИШИНА", 540, 500, 54, INK, CYAN, t0=A("n10", "тишина")), name="silence03")
SH(A("n10", "для") - 0.05, v_op3(2.9, 870, look=(0.3, 0.5), brow=0.3), o_plate("КАРМАН?", 760, 420, 56, INK, YEL, face="black", t0=A("n10", "карман")),
   zoom=(1.0, 1.07), name="pocket")
SH(T_CD, v_finger(ramp(0.15, 0.5, T_CD, E("n10") + 0.3), op=True), tr="whipD", name="finger03")
SH(A("n11") - 0.03, v_marina(3.2, 850, look=lambda t: (0.95 * ss(t, A("n11"), A("n11") + 0.5), 0.0), brow=-0.5, wide=0.6, mood="tense"), name="looks_over")
SH(A("n11", "20") - 0.05, v_ui(b_board((3, lambda t: "ТИШИНА · 0:%02d" % int(e03(t)), RED)), "ЛИНИИ · СМЕНА 3", RED), name="board_count")
SH(A("n11", "третий") - 0.05, v_ui(b_sim, "ЛИНИЯ 03 · КАРТОЧКА ВЫЗОВА", RED, back="op3"), name="card03")
SH(A("n11", "палец") - 0.05, v_finger(ramp(0.5, 0.93, A("n11", "палец"), E("n11") + 0.25), op=True), zoom=(1.0, 1.08), name="finger03b")
SH(A("m02") - 0.03, v_marina(3.0, 800, look=(0.8, 0.0), brow=0.6, wide=0.8, mood="red", shout=A("m02"), after="talk"), tr="flash", name="mine")
SH(A("n12") - 0.03, v_ui(b_transfer, "ПЕРЕВОД ВЫЗОВА", GRN), o_stamp("ПЕРЕХВАЧЕН", 540, 430, A("n12", "у") + 0.35, "#1faa5c", -4, 92), name="transfer")
SH(A("n12", "в") - 0.05, v_ui(b_breath, "ЛИНИЯ 07 · ВЫЗОВ АКТИВЕН"), name="breath")
SH(A("n12", "это") - 0.05, v_boy(2.1, 660, look=(0, 0.4), wide=1.0, tears=0.8, light=0.8), o_plate("МИША", 300, 450, 76, INK, YEL, face="black", rot=-5),
   loc="closet", zoom=(1.0, 1.08), name="its_him")

# =====================================================================
# 6. BOTH ARE SILENT
# =====================================================================
SH(A("n13") - 0.03, v_marina(3.4, 870, look=(0, 0.2), brow=-0.6, wide=0.5, mouth=step("o", "flat", A("n13", "и")), mood="tense"), name="opens_mouth")
SH(A("n13", "каждое") - 0.05, v_corr(1.0), o_rings(1000, 770, **{**RING_DOOR, "a": 130}), o_plate("ВСЁ СЛЫШНО", 400, 420, 46, t0=A("n13", "слышно")),
   loc="flat", name="hears_all")
SH(A("n13", "всю") - 0.05, v_split(v_boy(1.4, 620, cx=270, look=(0.3, 0.4), wide=0.9, mouth="flat", light=0.6),
                                  v_marina(1.9, 800, cx=830, look=(-0.2, 0.1), brow=-0.5, mood="tense")),
   o_plate("МОЛЧИТ", 270, 420, 40, INK, GRN), o_mic(830, 440, 0.9, True, t0=A("n13", "теперь")), tr="flash", loc="split", name="both_silent")
SH(A("n13", "сержант") - 0.05, v_serg(2.3, 860, look=(0.3, 0.5), brow=0.3, dark=40), o_plate("НЕ ПОВЕРИЛ", 540, 400, 46, t0=A("n13", "не")),
   tr="whipR", loc="landing", name="serg_doubt")
SH(A("n13", "пусть") - 0.05, v_radio("ЛИНИЯ 07", "line"), o_plate("112 → РАЦИЯ", 540, 330, 36, INK, CYAN), loc="landing", name="patch")
SH(A("m03") - 0.03, v_marina(2.9, 830, cx=500, look=(0.2, 0.1), brow=0.3, mouth="talk", mood="tense"), name="m_listen")
SH(A("n14") - 0.03, v_radio("КВАРТИРА 43", "line"), o_plate("ТОЛЬКО ПРИЁМ", 540, 330, 36, INK, CYAN), tr="whipL", loc="landing", name="radio_line")
SH(A("n14", "шестой") - 0.05, v_stairs(speed=0.0, tone="#16203a"), o_plate("ЭТАЖ 6", 250, 420, 44, INK, "#c8d2e0"), loc="landing", name="floor6")
SH(A("n14", "в") - 0.05, v_ui(b_line(), "ЛИНИЯ 07 · ТРУБКА"), o_plate("ШАГИ", 540, 500, 54, INK, CYAN, t0=A("n14", "шаги")),
   o_plate("2", 760, 500, 54, INK, YEL, face="black", t0=A("n14", "два")), name="steps")
SH(A("n14", "и") - 0.05, v_serg(3.0, 900, look=(0.5, 0.7), brow=-0.3, dark=60), o_plate("НЕ ДЕТСКИЙ", 540, 400, 50, t0=A("n14", "не")),
   loc="landing", zoom=(1.0, 1.08), name="serg_hears")

# =====================================================================
# 7. THE VOICE
# =====================================================================
SH(A("h01") - 0.03, v_man(2.6, 880, look=(0.7, 0.3), **{**DARK_MAN, "mouth": "talk"}), o_plate("У ДВЕРИ КЛАДОВКИ", 540, 400, 38, "#ffffff", "#5c2132"),
   tr="flash", loc="flat", name="man_speaks")
SH(A("h01", "тебя") - 0.05, v_boy(2.3, 700, look=(0.7, -0.1), wide=1.0, mouth="flat", brow=-1.0, tears=1.0, light=0.5), loc="closet", name="boy_listens")
SH(A("h01", "положи") - 0.05, v_man(3.0, 920, look=(0.6, 0.3), hush=A("h01", "только"), **{**DARK_MAN, "mouth": "talk"}), loc="flat",
   zoom=(1.0, 1.08), name="man_hush")
SH(A("b_no") - 0.5, v_boy(2.0, 650, look=(0.5, 0.1), wide=1.0, beeps="b_no", brow=-0.9, mouth="flat", tears=0.8), o_legend(),
   o_stamp("НЕТ", 790, 470, A("b_no", None, 2) + BEEP_LEN + 0.12, "#d3202b", 7), loc="closet", name="boy_no")
SH(A("n15", "только") - 0.05, v_serg(3.1, 900, look=(0.4, 0.6), brow=-0.6, dark=60), o_plate("«ТОЛЬКО ТИХО»", 540, 400, 60, "#ffffff", "#5c2132", face="black"),
   tr="flash", loc="landing", zoom=(1.0, 1.1), name="two_words")
SH(A("n15", "эти") - 0.05, v_man(2.5, 840, look=(0, -0.1), mouth="smile", hush=A("n15", "эти") + 0.25), o_plate("КВ. 43 · 3 МИНУТЫ НАЗАД", 540, 400, 36, INK, YEL),
   tr="glitch", grade="flashback", loc="flat", name="flash_door")
SH(A("n15", "а") - 0.05, v_poster(0.95, city=False), o_stamp("МИША", 700, 470, A("n15", "имя") + 0.3, "#d3202b", 6, 110), tr="whipR", loc="none", name="name_poster")
SH(A("n15", "сержант", 2) - 0.05, v_stairs(speed=-1.9, tone="#16203a"), o_plate("ЭТАЖ 6 ↑", 250, 420, 44, INK, YEL),
   o_plate("5 ЭТАЖЕЙ ВВЕРХ", 620, 1060, 44, INK, YEL, t0=A("n15", "пять")), tr="glitch", loc="landing", name="turns_back")

# =====================================================================
# 8. STOP
# =====================================================================
SH(A("m04") - 0.03, v_marina(3.0, 810, look=(0, 0.1), brow=0.7, wide=0.6, mood="red", shout=A("m04"), after="talk"), tr="flash", name="stop")
SH(A("n16") - 0.03, v_doormacro(), o_stamp("СТАЛЬ", 430, 900, A("n16", "стальная"), "#5a6070", -5, 130), loc="landing", name="steel")
SH(A("n16", "спасатели") - 0.05, v_ui(b_rescue, "СПАСАТЕЛИ · В ПУТИ", YEL), tr="whipL", name="rescue")
SH(A("n16", "а") - 0.05, v_corr(1.0), o_fn(two_steps), tr="whipR", loc="flat", name="two_steps")
SH(A("n16", "позвонить") - 0.05, v_doormacro(hand=ramp(0, 0.85, A("n16", "позвонить"), A("n16", "значит") + 0.3)),
   o_stamp("НЕ ЗВОНИТЬ", 430, 900, A("n16", "ты"), "#d3202b", -5, 92), loc="landing", name="dont_ring")
SH(A("n16", "а", 2) - 0.05, v_boy(2.5, 740, look=(0.6, 0.0), wide=1.0, mouth="flat", brow=-1.0, tears=1.0, light=0.35),
   o_plate("НЕ ОДИН", 540, 400, 54, t0=A("n16", "не")), loc="closet", zoom=(1.0, 1.1), name="not_alone")
SH(A("n17") - 0.03, v_marina(3.3, 860, look=(-0.5, -0.5), brow=-0.2, mood="warm"), tr="whipL", name="thinks")
SH(A("n17", "о", 2) - 0.05, v_nursery(), o_plate("ЗА СТЕНОЙ", 700, 420, 44, "#ffffff", "#27345a", t0=A("n17", "за")), loc="flat", name="other_boy")
SH(A("n17", "при") - 0.05, v_man(2.6, 870, look=(0.3, 0.2), hush=A("n17", "только"), **{**DARK_MAN, "mouth": "smile", "warm": 0.3}), loc="flat", name="whispers")
SH(A("n17", "сын") - 0.05, v_nursery(dark=70, close=True), o_plate("НЕ ЗНАЕТ", 720, 420, 46, "#ffffff", "#27345a", t0=A("n17", "не")), loc="flat", name="son_unaware")
SH(A("n17", "значит") - 0.05, v_marina(2.2, 1010, look=(0, -0.2), brow=0.3, mood="tense"),
   o_cards([("СЫН — ЗА СТЕНОЙ", A("n17", "значит"), "#27345a"), ("ЗДЕСЬ — НИЧЕГО", A("n17", "ничего"), "#27345a"),
            ("МИШУ УВЕЗЁТ", A("n17", "увезет"), "#d3202b"), ("ДВЕРЬ ОТКРОЕТ САМ", A("n17", "откроет"), "#1faa5c")], y0=370, size=48),
   zoom=(1.0, 1.06), name="deduction")
SH(A("n18") - 0.03, v_tower(), o_plate("ЕСЛИ ПОВЕРИТ", 540, 420, 52, INK, YEL), tr="whipU", loc="street", name="if_believes")
SH(A("m05") - 0.03, v_marina(2.4, 810, look=(0.1, 0.1), brow=0.5, mouth="talk", mood="tense"), tr="whipD", name="order")

# =====================================================================
# 9. A WHISPER
# =====================================================================
SH(A("n19") - 0.03, v_street(540, 540), o_stamp("ХЛОП", 720, 560, A("n19", "дверцей") + 0.25, "#27345a", 6, 110),
   o_plate("В МАШИНЕ — ОДИН", 540, 400, 44, INK, YEL, t0=A("n19", "за")), tr="whipR", loc="street", name="door_slam")
SH(A("n19", "синие") - 0.05, v_tower(car=lambda t: 1 - ss(t, A("n19", "синие"), A("n19", "без") + 0.4)), loc="street", name="leaves")
SH(A("n19", "без") - 0.05, v_serg(2.6, 880, look=(-0.6, 0.3), brow=0.2, dark=150), o_plate("ОСТАЛСЯ", 540, 400, 54, INK, CYAN), loc="landing", name="stays")
SH(A("n19", "шаги") - 0.05, v_ui(b_line(), "ЛИНИЯ 07 · ТРУБКА"), o_plate("ШАГИ УХОДЯТ", 540, 500, 50, INK, CYAN, t0=A("n19", "уходят", 2)), name="steps_away")
SH(A("n19", "в", 2) - 0.05, v_curtain(t0=A("n19", "в", 2), t1=E("n19")), loc="street", zoom=(1.0, 1.0), name="curtain")
SH(A("n20") - 0.03, v_marina(2.9, 830, look=(0, 0.1), brow=-0.3, mood="tense"), o_mic(830, 440, 0.9, True, t0=A("n20"), flip=A("n20", "несколько")), name="unmute")
SH(A("n20", "недавно") - 0.05, v_marina(3.6, 880, look=(0, 0.25), brow=-0.6, mood="tense"), o_plate("ШЁПОТОМ", 540, 400, 56, INK, CYAN, t0=A("n20", "шепотом")),
   zoom=(1.0, 1.08), name="lean_in")
SH(A("m06") - 0.03, v_marina(3.6, 880, look=(0, 0.25), brow=-0.6, mouth="talk", mood="tense"), name="w1")
SH(A("m06", "не") - 0.05, v_boy(2.2, 680, look=(0, 0.5), wide=0.9, tears=0.8, light=0.7), loc="closet", name="w2")
SH(A("m06", "иди") - 0.05, v_marina(3.2, 860, cx=500, look=(0, 0.2), brow=-0.4, mouth="talk", mood="tense"), name="w3")
SH(A("m06", "за") - 0.05, v_boy(2.6, 740, look=(0, 0.4), wide=1.0, mouth="flat", tears=0.6, light=0.7), loc="closet", zoom=(1.0, 1.07), name="w4")
SH(A("m06", "понял") - 0.05, v_marina(3.7, 890, look=(0, 0.25), brow=-0.7, mouth="talk", mood="tense"), name="w5")
SH(A("b_yes") - 0.45, v_boy(2.0, 650, look=(0, 0.3), wide=0.85, beeps="b_yes", tears=0.5), o_legend(),
   o_stamp("ДА", 790, 470, A("b_yes") + BEEP_LEN + 0.12, "#1faa5c"), loc="closet", name="boy_yes")

# =====================================================================
# 10. THIRTY SECONDS
# =====================================================================
SH(A("n21") - 0.03, v_stairs(speed=-1.2, tone="#0e1424", dark=110), o_plate("БЕЗ ФОНАРЯ", 600, 420, 44, INK, "#c8d2e0", t0=A("n21", "без")),
   tr="whipU", loc="landing", name="climbs")
SH(A("n21", "говорить") - 0.05, v_serg(2.8, 890, look=(0.2, -0.4), brow=0.3, dark=170), o_plate("НИ СЛОВА", 540, 400, 54, t0=A("n21", "нельзя")),
   loc="landing", name="serg_mute")
SH(A("n21", "но") - 0.05, v_marina(2.5, 820, look=(0, 0.1), brow=0.3), tr="whipL", name="she_can")
SH(A("m07") - 0.03, v_marina(2.7, 830, look=(0.1, 0.1), brow=0.2, mouth="talk", mood="tense"), name="m_rule")
SH(A("m07", "кнопка") - 0.05, v_radio("МАРИНА · 112", "talk", dark=0.35), o_rule(A("m07", "один"), A("m07", "два"), "1 ЩЕЛЧОК — ДА", "2 ЩЕЛЧКА — НЕТ"),
   loc="landing", name="radio_rule")
SH(A("k_floor") - 0.4, v_radio("МАРИНА · 112", "idle", "k_floor", 0.35), o_stamp("ДА", 780, 470, A("k_floor") + BEEP_LEN + 0.1, "#1faa5c"),
   o_plate("11 ЭТАЖ", 320, 380, 50, INK, YEL, face="black", t0=A("k_floor") + 0.5), loc="landing", name="click_floor")
SH(A("n22") - 0.03, v_landing(1.0, serg=False), o_plate("ДАТЧИК ДВИЖЕНИЯ", 720, 400, 32, INK, YEL, t0=A("n22", "включается")),
   tr="whipR", loc="landing", name="landing_lit")
SH(A("n22", "а") - 0.05, v_doormacro(peep=0.9), o_plate("ГЛАЗОК", 660, 760, 46, INK, YEL, t0=A("n22", "глазок")), loc="landing", zoom=(1.0, 1.1), name="peephole")
SH(A("n22", "горит") - 0.05, v_landing(1.0, serg=False, zoom=(1.25, 420, 860)), o_plate("СВЕТ = КТО-ТО ЕСТЬ", 540, 400, 44, t0=A("n22", "значит")),
   loc="landing", name="light_means")
SH(A("n22", "гаснет") - 0.05, v_landing(1.0, serg=False), o_plate("ГАСНЕТ ЧЕРЕЗ 0:30", 600, 1060, 50, INK, YEL, face="black", t0=A("n22", "через")),
   o_plate("НЕ ШЕВЕЛИТЬСЯ", 600, 400, 44, t0=A("n22", "если")), loc="landing", name="thirty")
SH(A("n22", "сержант") - 0.05, v_landing(1.0, zoom=(1.5, 800, 760)), o_plate("НА ПРОЛЁТ ВЫШЕ", 540, 400, 44, INK, CYAN, t0=A("n22", "на", 2)),
   loc="landing", name="one_up")
SH(A("n22", "тот") - 0.05, v_landing(1.0), o_fn(peep_cone), o_plate("СМОТРИТ ВНИЗ", 330, 1100, 40, INK, YEL, t0=A("n22", "смотрит")), loc="landing", name="looks_down")
SH(A("n22", "и") - 0.05, v_serg(3.0, 900, look=(-0.6, 0.6), brow=0.3, dark=30), o_plate("ЗАМЕР", 540, 400, 56, INK, CYAN, face="black"),
   loc="landing", zoom=(1.0, 1.0), name="freezes")
SH(A("n23") - 0.03, v_landing(lambda t: 1.0 if t < A("n23", "темно") else max(0.0, 1 - (t - A("n23", "темно")) / 0.1)),
   o_big(lambda t: "28" if t < A("n23", "29") else ("29" if t < A("n23", "темно") else ""), 330, 1010, 260, YEL), loc="landing", name="dark_now")

# =====================================================================
# 11. NOT MISHA
# =====================================================================
SH(A("n24") - 0.03, v_ui(b_line(), "ЛИНИЯ 07 · ТРУБКА"), o_plate("ЩЕЛЧОК", 300, 500, 46, INK, CYAN, t0=A("n24", "щелчок")),
   o_plate("ЗАМОК", 760, 500, 54, t0=A("n24", "замок")), o_plate("ШОРОХ", 540, 1020, 44, INK, CYAN, t0=A("n24", "шорох")), tr="dip", name="click")
SH(A("n24", "и") - 0.05, v_ui(b_line(step(CYAN, RED, A("n24", "ровное"))), "ЛИНИЯ 07 · ДЫХАНИЕ", step(CYAN, RED, A("n24", "ровное"))),
   o_plate("НЕ ЧАСТОЕ", 300, 500, 40, INK, CYAN, t0=A("n24", "частое"), until=A("n24", "ровное")),
   o_plate("НЕ ТИХОЕ", 780, 500, 40, INK, CYAN, t0=A("n24", "тихое"), until=A("n24", "ровное")),
   o_plate("РОВНОЕ", 540, 500, 64, face="black", t0=A("n24", "ровное")), name="even_breath")
SH(A("n24", "так") - 0.05, v_marina(3.6, 880, look=(0, 0.2), brow=-0.9, wide=1.0, mood="tense"), o_plate("НЕ МИША", 540, 400, 60, face="black", t0=A("n24", "не", 4)),
   zoom=(1.0, 1.1), name="not_misha")
SH(A("n24", "телефон") - 0.05, v_man(2.3, 870, cx=470, look=(0.5, 0.1), squint=0.4, phone=True, **DARK_MAN), tr="flash", loc="flat", name="has_phone")
SH(A("n24", "и", 3) - 0.05, v_man(3.0, 920, cx=440, look=(0.6, 0.1), squint=0.5, phone=True, **DARK_MAN), o_plate("СЛУШАЕТ", 380, 400, 54, t0=A("n24", "слушает")),
   loc="flat", zoom=(1.0, 1.08), name="listening")
SH(A("n25") - 0.03, v_split(v_marina(1.9, 800, cx=250, look=(0.3, 0.1), brow=-0.6, wide=0.6, mood="tense"),
                           v_man(1.8, 820, cx=770, look=(-0.3, 0.1), squint=0.4, phone=True, **DARK_MAN)), tr="flash", loc="split", name="two_silent")
SH(A("h02") - 0.03, v_man(2.9, 910, cx=450, look=(0.2, 0.0), phone=True, **{**DARK_MAN, "mouth": "talk"}), loc="flat", zoom=(1.0, 1.08), name="allo")
SH(A("n26") - 0.03, v_marina(2.5, 1010, look=(0, 0.15), brow=-0.7, wide=0.7, mood="red"),
   o_cards([("ОТВЕТИТЬ", A("n26") + 0.05, "#27345a"), ("УЗНАЕТ ГОЛОС", A("n26", "узнает"), "#d3202b"), ("ПОЙМЁТ: ЕГО СЛУШАЮТ", A("n26", "поймет"), "#d3202b")],
           y0=470, size=46), name="answer")
SH(A("n26", "промолчать") - 0.05, v_man(2.4, 1030, cx=470, look=(0.5, 0.1), squint=0.5, phone=True, **DARK_MAN),
   o_cards([("ПРОМОЛЧАТЬ", A("n26", "промолчать"), "#27345a"), ("112 НЕ МОЛЧИТ", A("n26", "не"), "#d3202b"),
            ("МОЛЧИТ — КТО ПОДСЛУШИВАЕТ", A("n26", "кто"), "#d3202b")], y0=470, size=40), loc="flat", name="silent")

# =====================================================================
# 12. THE THIRD VOICE
# =====================================================================
SH(A("n27") - 0.03, v_marina(2.6, 820, look=(0.6, 0.0), brow=0.3, mood="tense", headset=False), o_fn(headset_off), tr="whipL", name="takes_off")
SH(A("n27", "и") - 0.05, v_op3(2.6, 840, look=(-0.6, -0.2), brow=-0.7, headset=True), o_plate("ЛИНИЯ 03", 540, 400, 50, INK, "#b9c6e2", face="black"),
   tr="whipR", name="puts_on")
SH(A("n27", "того") - 0.05, v_finger(0.9, op=True), o_plate("ЧУТЬ НЕ СБРОСИЛ", 540, 1060, 44, t0=A("n27", "не")), tr="glitch", grade="flashback", name="almost_reset")
SH(A("m08") - 0.03, v_marina(3.0, 840, cx=480, look=(0.7, 0.0), brow=0.4, mouth="talk", mood="tense", headset=False), tr="glitch", name="say_usual")
SH(A("o01") - 0.05, v_op3(2.7, 850, look=(0, 0.3), brow=0.2, headset=True, speak=(A("o01"), E("o01"))), name="op3_speaks")
SH(A("verdict") - 0.1, v_man(2.4, 1030, cx=470, look=(0.5, 0.1), squint=0.4, phone=True, **DARK_MAN),
   o_cards([("ГОЛОС — МУЖСКОЙ", A("verdict") + 0.1, "#27345a"), ("УСТАЛЫЙ", A("verdict") + 0.8, "#27345a"), ("НЕ ТОТ, ЧТО КРИЧАЛ", A("verdict") + 1.45, "#1faa5c")],
           y0=400, size=44), loc="flat", name="verdict")
SH(A("h03") - 0.03, v_man(2.8, 900, cx=450, look=(0.1, 0.0), phone=True, **{**DARK_MAN, "mouth": "talk", "glint": 0.6}), loc="flat", name="sorry")
SH(A("o02") - 0.05, v_op3(3.0, 870, look=(0.1, 0.4), brow=0.4, headset=True, speak=(A("o02"), E("o02"))),
   o_stamp("ШТРАФ", 760, 450, A("o02", "штраф"), "#d3202b", 6, 100), name="fine")
SH(A("h04") - 0.03, v_man(3.0, 910, cx=450, look=(0, 0), phone=True, **{**DARK_MAN, "mouth": "talk", "glint": 0.5}), loc="flat", zoom=(1.0, 1.07), name="goodnight")
SH(BUSY2 - 0.05, v_ui(b_line(RED), "ЛИНИЯ 07 · ТРУБКА", RED, back="op3"), o_plate("КОРОТКИЕ ГУДКИ", 540, 500, 54, face="black", t0=BUSY2), tr="glitch", name="busy2")
SH(A("n28") - 0.03, v_fn(lambda c, t: battery_macro(c, t, ss(t, A("n28", "вынимает"), A("n28", "батарею") + 0.3))),
   o_plate("ТЕЛЕФОН ВЫКЛЮЧЕН", 540, 400, 44, t0=A("n28", "батарею") + 0.4), loc="flat", name="battery")
SH(A("n28", "для") - 0.05, v_man(2.3, 1050, look=(0.2, 0.3), squint=0.4, **DARK_MAN),
   o_cards([("НОВЫЙ ОПЕРАТОР", A("n28", "новый"), "#27345a"), ("ПРО КЛАДОВКУ НЕ ЗНАЕТ", A("n28", "не"), "#27345a"),
            ("ТА, ЧТО КРИЧАЛА, — ЗНАЕТ", A("n28", "знает", 2), "#d3202b"), ("НАРЯД ВЕРНЁТСЯ", A("n28", "наряд"), "#d3202b")], y0=390, size=42),
   loc="flat", name="adds_up")
SH(A("n28", "а") - 0.05, v_tower(car=0.0, lights=0.0), o_plate("ДВОР ПУСТ", 540, 420, 56, INK, YEL, face="black", t0=A("n28", "пуст")), tr="whipU",
   loc="street", name="yard_empty")
SH(A("n28", "значит") - 0.05, v_man(3.2, 930, squint=0.5, brow=0.6, **{**DARK_MAN, "warm": 0.15, "glint": 0.9}),
   o_stamp("СЕЙЧАС", 540, 430, A("n28", "сейчас", 2), "#d3202b", -4, 150), loc="flat", zoom=(1.0, 1.1), name="now")
SH(A("n28", "ушей") - 0.05, v_ui(b_dead, "ЛИНИЯ 07", "#5a6078", slump=0.8), tr="whipD", name="no_ears")
SH(A("n28", "остался") - 0.05, v_radio("СЕРЖАНТ", "idle", dark=0.5), loc="landing", name="only_serg")

# =====================================================================
# 13. BLIND
# =====================================================================
SH(A("n29") - 0.03, v_landing(0.0), o_plate("НА ПРОЛЁТ ВЫШЕ", 760, 400, 36, INK, CYAN, t0=A("n29", "на")), tr="dip", loc="landing", name="in_dark")
SH(A("m09") - 0.03, v_marina(3.2, 860, look=(0, 0.2), brow=-0.5, mouth="talk", mood="tense"), name="door_q")
SH(A("k_no1") - 0.4, v_radio("МАРИНА · 112", "idle", "k_no1", 0.6), o_stamp("НЕТ", 780, 470, A("k_no1", None, 2) + BEEP_LEN + 0.1, "#d3202b", 7),
   loc="landing", name="click_no1")
SH(A("n30", "минута") - 0.05, v_landing(0.0), o_big(step("+1:00", "+2:00", A("n30", "две")), 330, 1010, 150, "#c8d2e0"), loc="landing", name="minutes")
SH(A("n30", "если") - 0.05, v_marina(3.4, 870, look=(0.3, 0.3), brow=-0.9, wide=0.4, mood="tense"), o_plate("А ЕСЛИ ОШИБЛАСЬ?", 540, 400, 46, t0=A("n30", "ошиблась")),
   name="doubt")
SH(A("n30", "эта") - 0.05, v_doormacro(dark=0.7), o_plate("НЕ ОТКРОЕТСЯ", 430, 900, 46, t0=A("n30", "не")), loc="landing", name="door_shut")
SH(A("n30", "а") - 0.05, v_ui(b_rescue, "СПАСАТЕЛИ · В ПУТИ", YEL), name="rescue9")
SH(A("n30", "три") - 0.05, v_landing(0.0, zoom=(1.5, 800, 760)), o_big("+3:00", 540, 1050, 150, "#c8d2e0"), loc="landing", name="three_min")
SH(A("m10") - 0.03, v_marina(3.7, 890, look=(0, 0.25), brow=-0.9, wide=0.5, mouth="talk", mood="tense"), name="serg_q")
SH(A("k_no2") - 0.4, v_radio("МАРИНА · 112", "idle", "k_no2", 0.6), o_stamp("НЕТ", 780, 470, A("k_no2", None, 2) + BEEP_LEN + 0.1, "#d3202b", 7),
   loc="landing", name="click_no2")
SH(A("n31") - 0.03, v_doormacro(dark=0.8, peep=lambda t: 1.0 - ss(t, A("n31", "гаснет"), A("n31", "гаснет") + 0.12)), loc="landing",
   zoom=(1.0, 1.12), name="peep_out")
SH(A("n31", "изнутри") - 0.05, v_fn(fisheye), o_plate("ПУСТО", 540, 1090, 56, INK, GRN, face="black", t0=A("n31", "пуста")), loc="flat", name="fisheye")
SH(A("n31", "замок") - 0.05, v_fn(lambda c, t: lock_macro(c, t, turns31(t), dark=0.45)), o_plate("1", 760, 480, 70, INK, YEL, face="black", t0=A("n31", "один") + 0.45),
   o_plate("2", 860, 480, 70, INK, YEL, face="black", t0=A("n31", "второй") + 0.45), loc="landing", name="lock_opens")
SH(A("k_yes") - 0.4, v_radio("МАРИНА · 112", "idle", "k_yes", 0.6), o_stamp("ДА", 780, 470, A("k_yes") + BEEP_LEN + 0.1, "#1faa5c"), loc="landing", name="click_yes")

# =====================================================================
# 14. THE DOOR
# =====================================================================
SH(A("n32") - 0.03, v_landing(0.0, door=ramp(0, 1, A("n32"), A("n32", "открывается") + 0.6)), tr="flash", loc="landing", name="door_opens")
SH(A("n32", "человек") - 0.05, v_man(2.2, 860, look=(0.3, 0.2), mouth="flat", warm=0.7, glint=0.6, coat=True),
   o_plate("ПАЛЬТО", 780, 420, 46, INK, YEL, t0=A("n32", "пальто")), o_plate("КЛЮЧИ ОТ МАШИНЫ", 540, 1060, 42, INK, YEL, t0=A("n32", "ключи")),
   loc="landing", name="coat")
SH(A("n32", "за") - 0.05, v_hood(2.6, 880, look=(0, 0.5), wide=0.5, bg=bg_hall(0.7)), o_plate("КУРТКА СЫНА", 540, 400, 46, INK, YEL, t0=A("n32", "куртка")),
   loc="landing", name="hood")
SH(A("n32", "встретят") - 0.05, v_landing(0.0, 1.0, False, "out", zoom=(1.3, 440, 900)), o_plate("ОТЕЦ С СЫНОМ", 620, 400, 50, INK, "#c8d2e0", t0=A("n32", "отец")),
   loc="landing", name="father_son")
SH(A("n32", "свет") - 0.05, v_landing(ramp(0, 1, A("n32", "зажигается"), A("n32", "зажигается") + 0.1), 1.0, True, "out"), loc="landing", name="light_on")
SH(A("n32", "он", 2) - 0.05, v_coat(2.9, 900, look=(-0.7, 0.8), squint=0.3, brow=0.3), loc="landing", zoom=(1.0, 1.07), name="glance_down")
SH(A("n33") - 0.03, v_fn(empty_stairs), o_plate("НИКОГО", 540, 400, 58, INK, GRN, face="black"), loc="landing", name="nobody")
SH(A("n33", "и") - 0.05, v_over(1.0, door=lambda t: 1 - 0.75 * ss(t, A("n33", "к"), A("n33", "запереть"))), loc="landing", name="turns_to_lock")
SH(A("n33", "в") - 0.05, v_nursery(), loc="flat", name="son_sleeps")
SH(A("n34") - 0.03, v_over(1.0, door=0.25), o_plate("6 СТУПЕНЕЙ", 780, 420, 50, INK, YEL, face="black", t0=A("n34", "шесть")), tr="whipL", loc="landing", name="six_steps")
SH(A("n34", "но") - 0.05, v_landing(1.0, 0.25, False, "lock", zoom=(1.6, 360, 900)), o_plate("ЕЩЁ ОТКРЫТА", 560, 400, 50, t0=A("n34", "открыта")), loc="landing", name="still_open")
SH(A("n34", "шаг") - 0.05, v_doormacro(), o_stamp("СТАЛЬ", 430, 900, A("n34", "сталью"), "#5a6070", -5, 130), o_plate("ВДВОЁМ", 540, 400, 56, t0=A("n34", "вдвоем")),
   loc="landing", name="behind_steel")
SH(A("n34", "надо") - 0.05, v_serg(3.0, 900, look=(-0.6, 0.7), brow=0.5, dark=0), o_plate("ЖДАТЬ", 540, 400, 62, INK, CYAN, face="black"), loc="landing",
   zoom=(1.0, 1.08), name="wait")
_up = lambda t: ss(t, A("n34", "миша"), A("n34", "голову") + 0.3)
SH(A("n34", "миша") - 0.05, v_hood(2.7, 900, look=lambda t: (0.5 * _up(t), 0.5 - 1.3 * _up(t)), wide=lambda t: 0.5 + 0.5 * _up(t)), loc="landing", name="looks_up")
SH(A("n34", "и", 2) - 0.05, v_serg(2.4, 820, look=(-0.3, 0.8), brow=0.0, dark=0), o_plate("ЧЕЛОВЕК В ФОРМЕ", 540, 400, 44, INK, CYAN, t0=A("n34", "человека")),
   loc="landing", name="uniform")
SH(A("n35") - 0.03, v_boy(2.0, 650, look=(0, 0.4), wide=1.0, tears=0.8), o_legend(), o_stamp("КРИЧИ!", 540, 470, A("n35", "ждали"), "#d3202b", -5, 150),
   tr="glitch", grade="flashback", loc="closet", name="sound_wanted")
SH(A("n35", "сейчас") - 0.05, v_hood(3.2, 940, look=(0.4, -0.8), wide=1.0), o_plate("ТИШИНА", 540, 400, 66, INK, GRN, face="black", t0=A("n35", "тишина")),
   tr="glitch", loc="landing", zoom=(1.0, 1.08), name="silence")
SH(A("n35", "сержант") - 0.05, v_serg(2.8, 880, look=(-0.3, 0.8), brow=-0.2, dark=0, hush=A("n35", "палец")), loc="landing", name="finger_lips")
SH(A("n35", "и") - 0.05, v_hood(3.0, 920, look=(0.4, -0.8), wide=0.7), o_plate("МОЛЧИТ", 540, 400, 62, INK, GRN, face="black", t0=A("n35", "молчит")),
   loc="landing", name="stays_silent")
SH(A("n35", "это") - 0.05, v_hood(3.5, 960, look=(0.4, -0.8), wide=0.6, mouth="smile"), loc="landing", zoom=(1.0, 1.08), name="best_in_city")
SH(A("n36") - 0.03, v_fn(lambda c, t: lock_macro(c, t, turns36(t))), o_plate("1", 760, 480, 70, INK, YEL, face="black", t0=A("n36") + 0.5),
   o_plate("2", 860, 480, 70, INK, YEL, face="black", t0=A("n36", "второй") + 0.45), loc="landing", name="locks")
SH(A("n36", "ключ") - 0.05, v_over(1.0, 0.0), o_stamp("ЗАПЕРТО", 400, 440, A("n36", "некуда"), "#1faa5c", -5, 100), loc="landing", name="key_pocket")
SH(A("n36", "на") - 0.05, v_landing(1.0, 0.0, False, "lock", hand=ramp(0, 1, A("n36", "на"), A("n36", "рука")), zoom=(1.7, 380, 860)), tr="flash",
   loc="landing", name="hand")
SH(A("n36", "он") - 0.05, v_coat(2.8, 900, look=(0.5, -0.3)), loc="landing", name="calm")
SH(A("n36", "он", 2) - 0.05, v_coat(3.1, 920, look=(0.5, -0.3), glint=0.75), loc="landing", zoom=(1.0, 1.06), name="calm2")
SH(A("h05") - 0.03, v_coat(3.3, 940, look=(0.5, -0.3), mouth="talk", glint=0.75, hush=A("h05") + 0.05), loc="landing", zoom=(1.0, 1.06), name="only_quiet")
SH(A("n37") - 0.03, v_fn(lambda c, t: cuffs_macro(c, t, ss(t, A("n37", "защелкиваются"), A("n37", "защелкиваются") + 0.25))), tr="flash", loc="landing", name="cuffs")
SH(A("n37", "в") - 0.05, v_marina(3.3, 870, look=(0, 0.2), brow=-0.6, wide=ramp(0, 0.9, A("n37", "голос"), A("n37", "голос") + 0.3), mood="tense"),
   tr="whipL", name="hears_voice")
SH(A("n37", "мальчик") - 0.25, v_radio("СЕРЖАНТ", "talk"), o_plate("МАЛЬЧИК У МЕНЯ", 540, 330, 46, INK, GRN, face="black", t0=A("n37", "мальчик")), name="boy_with_me")
SH(A("n37", "сержант") - 0.05, v_hood(2.5, 880, cx=470, look=(0.5, 0.0), wide=0.6, radio_at=A("n37", "подносит")), tr="whipR", loc="landing", name="crouch")

# =====================================================================
# 15. THE FIRST WORD
# =====================================================================
SH(A("m11") - 0.03, v_marina(2.2, 820, look=(0, 0.1), brow=-0.4, mouth="talk"), o_fn(photo_card), tr="whipD", name="name_q")
SH(A("n38") - 0.03, v_boy(1.8, 640, look=(0, 0.3), wide=0.85), o_legend(), o_plate("НАЧАЛО НОЧИ", 300, 450, 40, INK, YEL), tr="glitch", grade="flashback",
   loc="closet", name="same_q")
SH(A("n38", "только") - 0.05, v_hood(3.0, 920, cx=480, look=(0.5, 0.0), wide=0.7, radio_at=A("n38", "только") - 2), tr="glitch", loc="landing", name="about_to")
SH(A("k01") - 0.12, v_hood(3.4, 950, cx=490, look=(0.5, 0.0), wide=0.8, mouth="talk", radio_at=A("k01") - 2), o_stamp("ДА", 780, 440, A("k01") + 0.4, "#1faa5c", -6, 180),
   loc="landing", zoom=(1.0, 1.08), name="yes")
SH(A("n39") - 0.03, v_marina(3.3, 870, look=(0, 0.2), brow=-0.5, mouth="smile", mood="warm"), o_plate("ПЕРВОЕ СЛОВО", 540, 400, 56, INK, GRN, face="black"),
   tr="whipL", name="first_word")

# =====================================================================
# 16. THE THIRTY-FIRST SECOND
# =====================================================================
SH(A("n40") - 0.03, v_city(300), tr="whipL", loc="street", name="300")
SH(A("n40", "нашла") - 0.05, v_marina(2.4, 810, look=(0, 0.0), brow=0.3, mouth="smile", mood="warm"), o_glow(540, 700, 900, "#ffd23f", 34), name="one")
SH(A("n40", "та") - 0.05, v_finger(lambda t: 0.9 - 0.3 * ss(t, A("n40", "та"), A("n40", "та") + 1.0), tremble=1.0), tr="glitch", grade="flashback", name="didnt_reset")
SH(A("n40", "теперь") - 0.05, v_finger(ramp(0.3, 1.0, A("n40", "нажимает"), A("n40", "сама")), title="ЛИНИЯ 07 · ВЫЗОВ ЗАКРЫТ"),
   o_stamp("СБРОС", 540, 1040, A("n40", "сама") + 0.1, "#d3202b", -4, 110), tr="glitch", name="resets_herself")
SH(T_NEW - 0.05, v_ui(b_ring, "ЛИНИЯ 07 · ВХОДЯЩИЙ", BLINK_RED), tr="flash", name="new_call")
SH(A("n40", "в") - 0.05, v_ui(b_timer, "ЛИНИЯ 07 · ТРУБКА"), o_plate("ТИШИНА", 800, 1040, 40, INK, CYAN), name="silence_again")
SH(A("n41") - 0.03, v_finger(lambda t: lerp(0.2, 0.85, ss(t, A("n41"), A("n41", "сброс") + 0.3)) - 0.6 * ss(t, A("n41", "марина") - 0.1, A("n41", "марина") + 0.6)),
   o_plate("30 СЕКУНД — СБРОС", 540, 1060, 44, t0=A("n41", "сброс")), name="by_the_book")
T31 = A("n41", "первую") + 0.05
SH(A("n41", "ждет") - 0.05, v_marina(2.9, 1000, look=(0, 0.2), brow=-0.3),
   o_big(step("0:30", "0:31", T31), 540, 560, 190, step("#ffffff", GRN, T31)), zoom=(1.0, 1.1), name="thirty_first")
SH(T_END, o_fn(endcard), zoom=(1.0, 1.03), tr="dip", loc="none", name="endcard")

SHOTS.sort(key=lambda s: s["t0"])
for i, s in enumerate(SHOTS):
    s["t1"] = SHOTS[i + 1]["t0"] if i + 1 < len(SHOTS) else TL.total


# =====================================================================
# HUD
# =====================================================================
def pill(t):
    """Text, text colour and dot colour of the label at the top of the frame."""
    if t < A("n02") - 0.05:
        return "ВЫЗОВ ЗАВЕРШЁН", RED, RED
    if t < BUSY1 + 1.15:
        return "10 СЕКУНД НАЗАД", YEL, YEL
    if t < A("n05") - 0.03:
        return "ВЫЗОВ ЗАВЕРШЁН", RED, RED
    if t < A("n06", "а") - 0.05:
        return "ЧАСТЬ 1 · КОРОТКО", YEL, YEL
    if t < A("n10") - 0.03:
        return "ВЫЗОВ ЗАВЕРШЁН · СВЯЗИ НЕТ", RED, RED
    if t < T_CD:
        return "ЛИНИЯ 03 · ВХОДЯЩИЙ", "#e8eefc", RED
    if t < BUSY2:
        return "112 · ВЫЗОВ " + mmss(call2(t)), "#e8eefc", RED
    if t < A("n37", "в") - 0.05:
        return "ВЫЗОВ ЗАВЕРШЁН", RED, RED
    if t < A("n40") - 0.03:
        return "РАЦИЯ · СЕРЖАНТ НА СВЯЗИ", "#e8eefc", GRN
    if t < T_NEW - 0.05:
        return "МИША НАЙДЕН", GRN, GRN
    if t < A("n40", "в") - 0.05:
        return "112 · ВХОДЯЩИЙ ВЫЗОВ", "#e8eefc", RED
    return "112 · ВЫЗОВ 00:%02d" % new_s(t), "#e8eefc", RED


def draw_hud(c, t):
    if t >= T_END:
        return
    if T_CD <= t < T_TAKEN:  # the other operator's thirty seconds
        e = e03(t)
        rem = max(1, int(math.ceil(30 - e)))
        hot = rem <= 5
        k = pop(t - T_CD, 0.25) * (1 + (0.05 * pulse(t, 0.5) if hot else 0))
        with xf(c, 540, 252, k):
            rr(c, -284, -54, 580, 124, 22, "#000000", a=110)
            rr(c, -290, -62, 580, 124, 22, "#d3202b" if hot else INK, a=245, outline=OUT if hot else RED, ow=6)
            text(c, "ЛИНИЯ 03", -262, -22, 24, "#ffffff", "mono", "l", ls=2, a=200)
            text(c, "ДО СБРОСА", -262, 18, 38, "#ffffff", "mono", "l", ls=2)
            text(c, f"0:{rem:02d}", 262, 32, 92, "#ffffff" if hot else RED, "black", "r")
            rr(c, -262, 36, 300, 8, 4, "#ffffff", a=50)
            rr(c, -262, 36, 300 * clamp(1 - e / 30), 8, 4, "#ffffff" if hot else RED)
    else:
        s, fg, dot = pill(t)
        w = tw(s, 30, "mono", 2) + 86
        rr(c, 540 - w / 2 + 3, 195, w, 56, 14, "#000000", a=90)
        rr(c, 540 - w / 2, 190, w, 56, 14, INK, a=232, outline="#2a3350", ow=3)
        if fg != "#e8eefc" or (t * 1.2) % 1.0 < 0.6:
            circ(c, 540 - w / 2 + 30, 218, 9, dot)
        text(c, s, 540 - w / 2 + 54, 229, 30, fg, "mono", "l", ls=2)
    if RES0 - 0.3 <= t < A("n37") - 0.03:  # the rescue team's clock, from the moment it is named to the arrest
        s = "СПАСАТЕЛИ · " + mmss(rescue_s(t))
        w = tw(s, 24, "mono", 2) + 40
        k = pop(t - RES0 + 0.3, 0.25)
        with xf(c, 540, 282, k):
            rr(c, -w / 2, -22, w, 44, 12, YEL, a=235, outline=OUT, ow=4)
            text(c, s, -w / 2 + 20, 9, 24, INK, "mono", "l", ls=2)
    if A("n26") <= t < A("n27") - 0.05:
        k = pop(t - A("n26"), 0.25)
        parts = (("ОТВЕТИТЬ", YEL), (" ИЛИ ", "#ffffff"), ("МОЛЧАТЬ?", RED))
        w = sum(tw(s, 56) for s, _ in parts)
        with xf(c, 540, 372, k * (1 + 0.012 * math.sin(t * 5))):
            rr(c, -w / 2 - 24, -38, w + 60, 92, 18, "#000000", a=110)
            rr(c, -w / 2 - 30, -46, w + 60, 92, 18, INK, a=245, outline="#ffffff", ow=5)
            x = -w / 2
            for s, colr in parts:
                text(c, s, x, 21, 56, colr, "black", "l")
                x += tw(s, 56)


if __name__ == "__main__":
    for s in SHOTS:
        print(f"{s['t0']:7.2f} {s['t1'] - s['t0']:5.2f} {s['tr']:6s} {s['loc']:8s} {s['name']}")
    print(len(SHOTS), "shots; shortest", min((s["t1"] - s["t0"], s["name"]) for s in SHOTS))
