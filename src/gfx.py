"""Small drawing toolkit over skia: shapes, text, cached sprites, lighting.

Performance notes (CPU raster, measured): 1:1 image blits are cheap in any blend mode,
scaled blits are cheap only in SrcOver, full-frame gradients and blurs are expensive.
So anything static is cached as an image and lighting is applied with pre-rendered light maps.
"""
import math
import os

import numpy as np
import skia

W, H = 1080, 1920
PAD = 60  # overscan of parallax backdrops
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "#12131b"  # outline ink
LIN = skia.SamplingOptions(skia.FilterMode.kLinear)
NEAREST = skia.SamplingOptions()
PLUS = skia.BlendMode.kPlus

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


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = clamp(x)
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


def rnd(i):
    """Deterministic hash → [-1, 1]."""
    x = math.sin(i * 12.9898) * 43758.5453
    return (x - math.floor(x)) * 2 - 1


def rnd01(i):
    return rnd(i) * 0.5 + 0.5


# ---------- colour / paint ----------
def col(c, a=255):
    if isinstance(c, str):
        c = c.lstrip("#")
        c = (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
    return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(clamp(a, 0, 255)))


def mixc(c1, c2, x):
    a, b = col(c1), col(c2)
    f = lambda s: int(lerp((a >> s) & 255, (b >> s) & 255, clamp(x)))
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


def circ(c, x, y, r, color=None, a=255, outline=None, ow=6, oa=255):
    if color is not None:
        c.drawCircle(x, y, r, P(color, a))
    if outline is not None:
        c.drawCircle(x, y, r, S(outline, ow, oa))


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


def arc(c, x, y, r, a0, sweep, color, w=6, a=255):
    c.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), a0, sweep, False, S(color, w, a))


_glows = {}


def glow(c, x, y, r, color, a=255, blend=None, ry=None):
    """Soft radial light. Drawn from a small cached sprite (always SrcOver: it is the only cheap scaled blend)."""
    if a <= 1 or r <= 0:
        return
    k = col(color)
    if k not in _glows:
        s = skia.Surface(256, 256)
        cv = s.getCanvas()
        cv.clear(0)
        sh = skia.GradientShader.MakeRadial((128, 128), 128, [col(color, 255), col(color, 90), col(color, 0)], [0.0, 0.45, 1.0])
        cv.drawCircle(128, 128, 128, skia.Paint(Shader=sh, AntiAlias=True))
        _glows[k] = s.makeImageSnapshot()
    ry = ry or r
    c.drawImageRect(_glows[k], skia.Rect.MakeLTRB(x - r, y - ry, x + r, y + ry), LIN, skia.Paint(Alphaf=clamp(a / 255)))


def shadow(c, x, y, rx, ry, a=120):
    glow(c, x, y, rx, "#000000", a, ry=ry)


def grad(c, x, y, w, h, c1, c2, a1=255, a2=255, horiz=False, blend=None):
    pts = [(x, y), (x + w, y)] if horiz else [(x, y), (x, y + h)]
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear(pts, [col(c1, a1), col(c2, a2)]))
    if blend:
        p.setBlendMode(blend)
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), p)


def vgrad(c, c1, c2, y0=0, y1=H, a1=255, a2=255):
    """Fill the whole canvas with a vertical gradient (for cached backdrops)."""
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [col(c1, a1), col(c2, a2)])))


def tint(c, color, a, blend=None):
    if a > 1:
        c.drawPaint(skia.Paint(Color=col(color, a)))


class layer:
    """`with layer(c, alpha=…):` — isolated group, optionally faded."""

    def __init__(self, c, alpha=1.0, blur=0, bounds=None):
        self.c, self.alpha, self.blur, self.bounds = c, alpha, blur, bounds

    def __enter__(self):
        p = skia.Paint(Alphaf=clamp(self.alpha))
        if self.blur > 0.3:
            p.setImageFilter(skia.ImageFilters.Blur(self.blur, self.blur))
        self.c.saveLayer(self.bounds, p)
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


class clip:
    """`with clip(c, x, y, w, h, r):` — rounded-rect clip."""

    def __init__(self, c, x, y, w, h, r=0):
        self.c, self.a = c, (x, y, w, h, r)

    def __enter__(self):
        x, y, w, h, r = self.a
        self.c.save()
        self.c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), True)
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


def blur_image(img, sigma):
    s = skia.Surface(img.width(), img.height())
    cv = s.getCanvas()
    cv.clear(0)
    cv.drawImage(img, 0, 0, NEAREST, skia.Paint(ImageFilter=skia.ImageFilters.Blur(sigma, sigma, skia.TileMode.kClamp)))
    return s.makeImageSnapshot()


def cached(key, fn, w=W, h=H, blur=0):
    """Render a static picture once and reuse it as an image."""
    if key not in _cache:
        s = skia.Surface(int(w), int(h))
        cv = s.getCanvas()
        cv.clear(0)
        fn(cv)
        img = s.makeImageSnapshot()
        _cache[key] = blur_image(img, blur) if blur else img
    return _cache[key]


def blit(c, img, x=0, y=0, a=255, scale=1.0):
    p = skia.Paint(Alphaf=clamp(a / 255))
    if scale == 1.0:
        c.drawImage(img, int(round(x)), int(round(y)), NEAREST, p)
    else:
        c.drawImageRect(img, skia.Rect.MakeXYWH(x, y, img.width() * scale, img.height() * scale), LIN, p)


def backdrop(c, key, fn, dx=0, dy=0, blur=0, a=255):
    """Cached oversize background for parallax: fn draws in frame coordinates and must cover PAD px beyond every edge."""
    def draw(cv):
        cv.translate(PAD, PAD)
        fn(cv)
    img = cached(key, draw, W + 2 * PAD, H + 2 * PAD, blur)
    dx, dy = clamp(dx, -PAD, PAD), clamp(dy, -PAD, PAD)
    blit(c, img, dx - PAD, dy - PAD, a)


# ---------- lighting ----------
def record(fn):
    r = skia.PictureRecorder()
    fn(r.beginRecording(skia.Rect.MakeWH(W, H)))
    return r.finishRecordingAsPicture()


def radial_light(key, x, y, r, near, far, mid=None, mid_at=0.5):
    """Cached opaque light map: multiply it over a figure to light it from (x, y)."""
    def f(cv):
        cols = [col(near), col(mid if mid is not None else mixc(near, far, 0.5)), col(far)]
        cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((x, y), r, cols, [0.0, mid_at, 1.0])))
    return cached(("light", key), f)


def side_light(key, x0, x1, c0, c1):
    def f(cv):
        cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(x0, 0), (x1, 0)], [col(c0), col(c1)])))
    return cached(("light", key), f)


_Q = skia.Surface(W // 4, H // 4)
_MOD = skia.Paint(BlendMode=skia.BlendMode.kModulate)
_DOUT = skia.Paint(BlendMode=skia.BlendMode.kDstOut)
_DIN = skia.Paint(BlendMode=skia.BlendMode.kDstIn)


def lit(c, pic, light=None, rim=None, alpha=1.0):
    """Draw a recorded figure, multiplied by a light map, with an optional rim light.

    rim = (lx, ly, colour, strength): edge light on the side facing (lx, ly), built at quarter resolution.
    """
    c.saveLayer(None, skia.Paint(Alphaf=clamp(alpha)) if alpha < 1 else None)
    c.drawPicture(pic)
    if light is not None:
        c.drawImage(light, 0, 0, NEAREST, _MOD)
    if rim:
        lx, ly, color, strength = rim
        q = _Q.getCanvas()
        q.clear(0)
        q.save()
        q.scale(0.25, 0.25)
        q.drawPaint(P(color))
        q.save()
        q.translate(-lx, -ly)
        q.drawPicture(pic, None, _DOUT)
        q.restore()
        q.drawPicture(pic, None, _DIN)
        q.restore()
        c.drawImageRect(_Q.makeImageSnapshot(), skia.Rect.MakeWH(W, H), LIN, skia.Paint(Alphaf=clamp(strength)))
    c.restore()


# ---------- atmosphere ----------
def motes(c, t, n=26, seed=0.0, color="#ffffff", a=90, box=(0, 300, W, 1500), speed=14, size=(2, 5)):
    """Dust drifting in a light."""
    x0, y0, x1, y1 = box
    for i in range(n):
        k = i * 7.13 + seed
        r1, r2, r3, r4 = rnd01(k + 0.1), rnd01(k + 1.3), rnd01(k + 2.7), rnd01(k + 3.9)
        x = x0 + r1 * (x1 - x0) + 26 * math.sin(t * 0.3 + i)
        y = y0 + ((r2 * (y1 - y0) - t * speed * (0.5 + r3)) % (y1 - y0))
        tw_ = 0.5 + 0.5 * math.sin(t * (0.8 + 0.6 * r4) + i * 2.1)
        c.drawCircle(x, y, lerp(size[0], size[1], r3), P(color, a * tw_))


def grain_images(n=4):
    """Full-size film grain (2 px cells) so it can be blitted 1:1."""
    rng = np.random.default_rng(3)
    out = []
    for _ in range(n):
        g = rng.integers(0, 255, (H // 2, W // 2), dtype=np.uint8)
        g = np.repeat(np.repeat(g, 2, axis=0), 2, axis=1)
        arr = np.zeros((H, W, 4), np.uint8)
        v = np.where(g > 127, 255, 0).astype(np.uint8)
        arr[..., 0] = arr[..., 1] = arr[..., 2] = v
        arr[..., 3] = (np.abs(g.astype(np.int16) - 127) * 0.075).astype(np.uint8)
        out.append(skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType))
    return out
