"""Character sheet for a quick visual check of the cast and props."""
import skia

from gfx import *
import chars

s = skia.Surface(W, H)
c = s.getCanvas()
c.clear(col("#232838"))
cast = [
    (lambda: chars.marina(c, look=(0.5, 0), mouth="open", mo=0.7), 270, 330),
    (lambda: chars.misha(c, wide=1), 800, 330),
    (lambda: chars.sergeant(c, radio=True), 270, 980),
    (lambda: chars.robe_man(c), 800, 980),
]
for fn, x, y in cast:
    with xf(c, x, y, 1.15):
        fn()
with xf(c, 200, 1640, 1.0):
    chars.son(c)
with xf(c, 480, 1640, 0.7):
    chars.phone(c, pressed=4, screen_text="112")
with xf(c, 700, 1500, 0.55):
    chars.point_hand(c)
with xf(c, 900, 1860, 0.6):
    chars.patrol_car(c, 1.0)
with xf(c, 900, 1560, 1.0):
    chars.misha(c, smile=True, body=False)
s.makeImageSnapshot().save("/tmp/cast.png", skia.kPNG)
print("ok")
