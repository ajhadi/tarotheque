"""Shared parts for the card files: list of cards, automatic mask, furniture. Positions are picture coordinates of the straightened scan (446 x 946)."""
import numpy as np
from fig import *
import scene, things
CARDS = {}
def card(slug):
    def reg(f): CARDS[slug] = f; return f
    return reg
def clean(m, small=1500, hole=900):
    """Drop crumbs and fill pin holes (sizes in pixels of the working picture)."""
    m = m.astype(np.uint8)
    for v, a in ((1, small), (0, hole)): n, lb, st, _ = cv2.connectedComponentsWithStats(u8(m == v), connectivity=4); bad = st[:, 4] < a; bad[0] = False; m[bad[lb]] = 1 - v
    return m > 0
def base(slug, xmap=None, sky=4, side=6, **k):
    """Card with its automatic mask, without the slivers that the frame leaves at the edges."""
    c = Card(slug, xmap); m = c.auto(); m[:int(c.y(sky) * S)] = False; m[:, :int(c.x(side) * S)] = False; m[:, int(c.x(446 - side) * S):] = False; return c, clean(m, **k)
def edit(c, m, add=(), sub=(), smooth=False):
    for s in add: m |= c.area(s, smooth)
    for s in sub: m &= ~c.area(s, smooth)
    return m
def slab(c, top, front, seed=0, white="#efe5cd", yellow="#e2a83e", back=None):
    """Hexagonal platform: light floor with a yellow front edge. top and front are straight outlines."""
    r = random.Random(f"{c.slug}slab{seed}"); m = c.poly(white, top, False, w=1.4); x0, x1, y0, y1 = np.where(m.any(0))[0][0] / S, np.where(m.any(0))[0][-1] / S, np.where(m.any(1))[0][0] / S, np.where(m.any(1))[0][-1] / S; n = int((x1 - x0) * (y1 - y0) / 700)
    for col, k in (("#e3d6b6", 1.0), ("#f7f0de", .7)): scene.put(c, [scene.blade(r.uniform(x0 - 30, x1), r.uniform(y0, y1), r.uniform(-3, 3), r.uniform(26, 80), r.uniform(1.6, 3.6), r.uniform(-1, 1), True) for _ in range(int(n * k))], col, m)
    if back: c.poly(yellow, back, False, w=1.2); c.flat(c.area(back, False) & ~cv2.erode(u8(c.area(back, False)), np.ones((1, 1))).astype(bool), yellow)
    if front:
        f = c.poly(yellow, front, False, w=1.4); e = c.area(top, False); d = cv2.distanceTransform(u8(~e), cv2.DIST_L2, 5) / S; c.flat(f & (d < 5) & (d > 1.2), "#f3cf72"); q = d[f].max(); c.flat(f & (d > q * .62), "#c5862e"); c.flat(f & (d > q * .58) & (d <= q * .62), "#8a5a1e")
    return m
