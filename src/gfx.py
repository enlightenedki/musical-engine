"""Small drawing toolkit over skia: shapes, gradients, text, caching, easing."""
import math
import os

import numpy as np
import skia

W, H = 1080, 1920
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "#12131b"  # outline ink

_F = os.path.join(ROOT, "assets", "fonts")
FACES = {
    "black": skia.Typeface.MakeFromFile(os.path.join(_F, "Montserrat-Black.ttf")),
    "xbold": skia.Typeface.MakeFromFile(os.path.join(_F, "Montserrat-ExtraBold.ttf")),
    "bold": skia.Typeface.MakeFromFile(os.path.join(_F, "Montserrat-Bold.ttf")),
    "semi": skia.Typeface.MakeFromFile(os.path.join(_F, "Montserrat-SemiBold.ttf")),
    "mono": skia.Typeface.MakeFromFile(os.path.join(_F, "JetBrainsMono-ExtraBold.ttf")),
}
_fonts = {}


def font(face, size):
    k = (face, round(size, 1))
    if k not in _fonts:
        f = skia.Font(FACES[face], size)
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        _fonts[k] = f
    return _fonts[k]


# ---------- math ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, x):
    return a + (b - a) * x


def ss(t, a, b):
    """Smoothstep ramp 0→1 while t goes a→b."""
    if a == b:
        return 1.0 if t >= a else 0.0
    x = clamp((t - a) / (b - a))
    return x * x * (3 - 2 * x)


def pop(u, d=0.22):
    """0→1 with a small overshoot, for stamps and captions."""
    x = clamp(u / d)
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def pulse(t, period=1.0):
    return 0.5 + 0.5 * math.sin(2 * math.pi * t / period)


def noise1(t, seed=0.0):
    """Cheap smooth pseudo-noise in [-1, 1]."""
    return (math.sin(t * 1.7 + seed) + math.sin(t * 2.9 + seed * 2.3) * 0.6 + math.sin(t * 5.3 + seed * 0.7) * 0.3) / 1.9


# ---------- colour / paint ----------
def col(c, a=255):
    if isinstance(c, str):
        c = c.lstrip("#")
        c = (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
    return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(clamp(a, 0, 255)))


def mixc(c1, c2, x):
    a, b = col(c1), col(c2)
    f = lambda s: int(lerp((a >> s) & 255, (b >> s) & 255, x))
    return (f(16), f(8), f(0))


def P(c, a=255, **kw):
    return skia.Paint(AntiAlias=True, Color=col(c, a), **kw)


def S(c, w, a=255, **kw):
    return skia.Paint(AntiAlias=True, Color=col(c, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, **kw)


# ---------- shapes ----------
def rr(c, x, y, w, h, r, color=None, a=255, outline=None, ow=6, oa=255):
    rect = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    if color is not None:
        c.drawRRect(rect, P(color, a))
    if outline is not None:
        c.drawRRect(rect, S(outline, ow, oa))


def circ(c, x, y, r, color=None, a=255, outline=None, ow=6):
    if color is not None:
        c.drawCircle(x, y, r, P(color, a))
    if outline is not None:
        c.drawCircle(x, y, r, S(outline, ow))


def oval(c, x, y, rx, ry, color=None, a=255, outline=None, ow=6):
    rect = skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)
    if color is not None:
        c.drawOval(rect, P(color, a))
    if outline is not None:
        c.drawOval(rect, S(outline, ow))


def mkpath(cmds):
    """cmds: 'M x y L x y Q cx cy x y C c1x c1y c2x c2y x y Z' as a flat list or string."""
    if isinstance(cmds, str):
        cmds = cmds.split()
    p = skia.Path()
    i = 0
    while i < len(cmds):
        k = cmds[i]
        n = {"M": 2, "L": 2, "Q": 4, "C": 6, "Z": 0}[k]
        v = [float(x) for x in cmds[i + 1:i + 1 + n]]
        if k == "M":
            p.moveTo(*v)
        elif k == "L":
            p.lineTo(*v)
        elif k == "Q":
            p.quadTo(*v)
        elif k == "C":
            p.cubicTo(*v)
        else:
            p.close()
        i += 1 + n
    return p


def shape(c, cmds, color=None, a=255, outline=None, ow=6, oa=255):
    p = cmds if isinstance(cmds, skia.Path) else mkpath(cmds)
    if color is not None:
        c.drawPath(p, P(color, a))
    if outline is not None:
        c.drawPath(p, S(outline, ow, oa))
    return p


def poly(c, pts, color=None, a=255, outline=None, ow=6):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    return shape(c, p, color, a, outline, ow)


def line(c, x1, y1, x2, y2, color, w=6, a=255):
    c.drawLine(x1, y1, x2, y2, S(color, w, a))


def glow(c, x, y, r, color, a=255, blend=None):
    sh = skia.GradientShader.MakeRadial((x, y), r, [col(color, a), col(color, a * 0.35), col(color, 0)], [0.0, 0.45, 1.0])
    p = skia.Paint(Shader=sh, AntiAlias=True)
    if blend:
        p.setBlendMode(blend)
    c.drawCircle(x, y, r, p)


def grad(c, x, y, w, h, c1, c2, a1=255, a2=255, horiz=False, blend=None):
    pts = [(x, y), (x + w, y)] if horiz else [(x, y), (x, y + h)]
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear(pts, [col(c1, a1), col(c2, a2)]))
    if blend:
        p.setBlendMode(blend)
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), p)


def tint(c, color, a, blend=skia.BlendMode.kSrcATop):
    """Recolour whatever is already in the current layer."""
    c.drawPaint(skia.Paint(Color=col(color, a), BlendMode=blend))


class layer:
    """`with layer(c, alpha=…):` — isolated group, optionally faded."""

    def __init__(self, c, alpha=1.0, blur=0):
        self.c, self.alpha, self.blur = c, alpha, blur

    def __enter__(self):
        p = skia.Paint(Alphaf=clamp(self.alpha))
        if self.blur > 0.3:
            p.setImageFilter(skia.ImageFilters.Blur(self.blur, self.blur))
        self.c.saveLayer(None, p)
        return self.c

    def __exit__(self, *a):
        self.c.restore()


class xf:
    """`with xf(c, x, y, scale, rot_deg):` — local transform."""

    def __init__(self, c, x=0, y=0, s=1.0, rot=0.0, sx=None, sy=None):
        self.c, self.a = c, (x, y, s, rot, sx, sy)

    def __enter__(self):
        x, y, s, rot, sx, sy = self.a
        self.c.save()
        self.c.translate(x, y)
        if rot:
            self.c.rotate(rot)
        self.c.scale(sx if sx is not None else s, sy if sy is not None else s)
        return self.c

    def __exit__(self, *a):
        self.c.restore()


# ---------- text ----------
def tw(s, size, face="black", ls=0.0):
    return font(face, size).measureText(s) + ls * max(len(s) - 1, 0)


def text(c, s, x, y, size, color="#ffffff", face="black", align="c", a=255, ls=0.0, outline=None, ow=8):
    """Draw on baseline y. Returns width."""
    f = font(face, size)
    w = tw(s, size, face, ls)
    x0 = x - w / 2 if align == "c" else (x - w if align == "r" else x)
    if ls:
        cx = x0
        for ch in s:
            if outline:
                c.drawString(ch, cx, y, f, S(outline, ow, a))
            c.drawString(ch, cx, y, f, P(color, a))
            cx += f.measureText(ch) + ls
    else:
        if outline:
            c.drawString(s, x0, y, f, S(outline, ow, a))
        c.drawString(s, x0, y, f, P(color, a))
    return w


# ---------- caching ----------
_cache = {}


def cached(key, fn, w=W, h=H):
    """Render a static picture once and reuse it as an image."""
    if key not in _cache:
        s = skia.Surface(int(w), int(h))
        cv = s.getCanvas()
        cv.clear(0)
        fn(cv)
        _cache[key] = s.makeImageSnapshot()
    return _cache[key]


def blit(c, img, x=0, y=0, a=255, scale=1.0):
    p = skia.Paint(Alphaf=clamp(a / 255))
    if scale == 1.0:
        c.drawImage(img, x, y, skia.SamplingOptions(skia.FilterMode.kLinear), p)
    else:
        c.drawImageRect(img, skia.Rect.MakeXYWH(x, y, img.width() * scale, img.height() * scale),
                        skia.SamplingOptions(skia.FilterMode.kLinear), p)


def grain_images(n=6):
    rng = np.random.default_rng(3)
    out = []
    for _ in range(n):
        g = rng.integers(0, 255, (H // 3, W // 3), dtype=np.uint8)
        arr = np.zeros((H // 3, W // 3, 4), np.uint8)
        v = np.where(g > 127, 255, 0).astype(np.uint8)
        arr[..., 0] = arr[..., 1] = arr[..., 2] = v
        arr[..., 3] = (np.abs(g.astype(np.int16) - 127) * 0.11).astype(np.uint8)
        out.append(skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType))
    return out
