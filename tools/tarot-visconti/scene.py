"""Landscape and furniture of the painted cards, drawn new. Positions in card units unless noted."""
import cv2, numpy as np, math, random
from fig import S, CW, CH, X0, X1, Y0, Y1, u8
def blade(x, y, a, L, w, bend=0, both=False):
    """Pointed brush stroke as a pixel polygon: start, direction in degrees, length, width, sideways bend."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); t = np.linspace(0, 1, 9); px = x + c * L * t - s * bend * 4 * t * (1 - t); py = y + s * L * t + c * bend * 4 * t * (1 - t); r = w / 2 * (np.sin(np.pi * t) ** .7 if both else (1 - t) ** .75); dx, dy = np.gradient(px), np.gradient(py); q = np.hypot(dx, dy) + 1e-6
    return np.vstack([np.stack([px - dy / q * r, py + dx / q * r], 1), np.stack([px + dy / q * r, py - dx / q * r], 1)[::-1]]) * S
def put(c, polys, col, clip=None):
    a = np.zeros((CH, CW), np.uint8)
    for p in polys: cv2.fillPoly(a, [np.int32(np.round(p * 16))], 1, shift=4)
    m = a > 0; m = m if clip is None else m & clip; c.flat(m, col); return m
def band(c, top, col, bottom=Y1 + 2):
    """Area below a wavy line: top = list of (x, y) in card units."""
    import pen; p = pen.sample([(X0 - 4, top[0][1])] + top + [(X1 + 4, top[-1][1])], 8); a = np.zeros((CH, CW), np.uint8); cv2.fillPoly(a, [np.int32(np.round(np.array(p + [(X1 + 4, bottom), (X0 - 4, bottom)]) * S * 16))], 1, shift=4); m = a > 0; c.flat(m, col); return m
G1 = dict(base="#6f9549", dark="#4c7a3b", deep="#33562f", light="#93b25c", tip="#b9c878")
def meadow(c, y0, pal=G1, n=1.0, seed=0, wave=4, tufts=1.0, line=None):
    """Grass from y0 down: brush strokes that get longer towards the front, and tufts."""
    r = random.Random(f"{c.slug}{seed}"); H = Y1 - y0; top = line or [(x, y0 + r.uniform(-wave, wave)) for x in range(X0, X1 + 1, 53)]; m = band(c, top, pal["base"]); area = H * (X1 - X0) / 1e4
    def many(k, L0, L1, w0, w1, col, up=0):
        out = []
        for _ in range(int(k * area * n)): t = r.random() ** .8; y = y0 + 6 + t * (H - 6); z = .55 + .6 * t; out.append(blade(r.uniform(X0 - 20, X1), y, r.uniform(-7, 7), r.uniform(L0, L1) * z, r.uniform(w0, w1) * z, r.uniform(-4, 4), True))
        put(c, out, col, m)
    many(9, 40, 110, 5, 10, pal["dark"]); many(7, 30, 80, 3, 7, pal["light"]); many(5, 26, 70, 3, 6, pal["deep"]); many(5, 20, 60, 2, 4, pal["dark"])
    d, l, t2 = [], [], []
    for _ in range(int(3.2 * area * tufts)):
        t = r.random() ** .85; x, y, z = r.uniform(X0 + 6, X1 - 6), y0 + 16 + t * (H - 22), .6 + .6 * t; k = r.randint(3, 6)
        for i in range(k): a = -90 + (i - (k - 1) / 2) * r.uniform(11, 17); q = blade(x + (i - k / 2) * 1.6, y, a, r.uniform(11, 20) * z, 3 * z, r.uniform(-3, 3)); (d if r.random() < .55 else l if r.random() < .6 else t2).append(q)
    put(c, d, pal["deep"], m); put(c, l, pal["light"], m); put(c, t2, pal["tip"], m); return m
def hedge(c, y0, y1, pal=G1, seed=1, x0=X0, x1=X1, step=27, trunk=True):
    """Row of round dark trees behind the meadow."""
    r = random.Random(f"{c.slug}h{seed}"); clip = np.zeros((CH, CW), bool); clip[:, int(x0 * S):int(x1 * S)] = True; H = y1 - y0; a = np.zeros((CH, CW), np.uint8); a[int((y0 + H * .35) * S):int(y1 * S)] = 1; base = (a > 0) & clip; c.flat(base, "#274429"); blobs, hi, lo = [], [], []
    x = x0 - 8
    while x < x1 + 10:
        R = r.uniform(.8, 1.15) * step * .62; y = y0 + H * .34 + r.uniform(-3, 3); b = np.zeros((CH, CW), np.uint8); t = np.linspace(0, 2 * np.pi, 26)[:-1]; rr = R * (1 + .1 * np.sin(5 * t + r.random() * 6)); blobs.append(np.stack([x + rr * np.cos(t), y + rr * np.sin(t)], 1) * S)
        for _ in range(9): t = r.uniform(np.pi * .95, np.pi * 1.95); q = r.uniform(.25, .82) * R; hi.append(blade(x + q * math.cos(t), y + q * math.sin(t), r.uniform(-60, 40), R * .5, 3.4, 1.5, True))
        for _ in range(5): t = r.uniform(0, np.pi); q = r.uniform(.2, .8) * R; lo.append(blade(x + q * math.cos(t), y + q * math.sin(t), r.uniform(-30, 30), R * .5, 3.4, 1, True))
        x += step * r.uniform(.8, 1.05)
    put(c, blobs, "#2f5530", clip); put(c, lo, "#234026", clip); put(c, hi, "#5b8a45", clip)
    if trunk: put(c, [blade(x0 + i * step * .3, y1 + 2, -90 + r.uniform(-3, 3), H * r.uniform(.3, .46), 3, 0) for i in range(int((x1 - x0) / (step * .3)) + 1)], "#7a9a58", clip)
    return base
def hills(c, tops, y1, col=("#2d3a78", "#46589f", "#1f2954"), seed=3):
    """Blue hills in the distance: tops = list of outlines [(x, y), ...] from back to front, each filled down to y1."""
    r = random.Random(f"{c.slug}hills{seed}")
    for i, t in enumerate(tops):
        import pen; p = pen.sample(t, 8); a = np.zeros((CH, CW), np.uint8); cv2.fillPoly(a, [np.int32(np.round(np.array(p + [(t[-1][0], y1), (t[0][0], y1)]) * S * 16))], 1, shift=4); m = a > 0; m[int(y1 * S):] = False; c.flat(m, col[0]); q = np.array(p)
        out, lo = [], []
        for _ in range(int((t[-1][0] - t[0][0]) / 5)):
            k = r.randrange(2, len(q) - 2); x, y = q[k]; d = q[min(k + 2, len(q) - 1)] - q[k - 2]; an = math.degrees(math.atan2(d[1], d[0])); g = r.random(); (out if g < .5 else lo).append(blade(x + r.uniform(-6, 6), y + 5 + g * (y1 - y) * .8, an * (1 - g * .6), r.uniform(20, 46), r.uniform(2.4, 5), r.uniform(-3, 3), True))
        put(c, out, col[1], m); put(c, lo, col[2], m)
DARKHILL = ("#3b3e2d", "#60613c", "#272b20")
def rocks(c, line, y1, col=("#46512f", "#8d8c52", "#262d1d", "#5d6a3a"), seed=0, n=1.0):
    """Layers of low rock and fields in the middle distance, below a wavy line down to y1."""
    r = random.Random(f"{c.slug}rocks{seed}"); m = band(c, line, col[0], y1); m[int(y1 * S):] = False; y0 = min(p[1] for p in line); q = {k: [] for k in (1, 2, 3)}
    for _ in range(int((y1 - y0) * 1.5 * n)):
        t = r.random(); y = y0 + t * (y1 - y0); k = r.choice((1, 1, 2, 2, 2, 3, 3)); q[k].append(blade(r.uniform(X0 - 30, X1), y, r.uniform(-5, 4), r.uniform(50, 150), r.uniform(2, 4) if k == 1 else r.uniform(4, 9), r.uniform(-4, 4), True))
    for k in (3, 2, 1): put(c, q[k], col[k], m)
    return m
def flowers(c, spots, k=1.0, col=("#e0c95e", "#a8812c", "#3f6b36", "#a9b85c")):
    """Clumps of small yellow flowers in the grass; places in card units."""
    r = random.Random(c.slug + "fl"); lf, l2, pt, mid = [], [], [], []
    for x, y in spots:
        for a in range(-170, 0, 17): (lf if r.random() < .6 else l2).append(blade(x, y + 5 * k, a + r.uniform(-6, 6), r.uniform(20, 34) * k, 5 * k, r.uniform(-2, 2)))
        for dx, dy in ((-20, -10), (0, -20), (20, -12), (-9, 0), (11, 1)):
            cx, cy = x + dx * k + r.uniform(-2, 2), y + dy * k + r.uniform(-2, 2); a0 = r.uniform(0, 70)
            for i in range(5): a = math.radians(a0 + i * 72); pt.append(np.float32([(cx + 4.4 * k * math.cos(a) + 3.3 * k * math.cos(t), cy + 4 * k * math.sin(a) + 3 * k * math.sin(t)) for t in np.linspace(0, 6, 9)]) * S)
            mid.append(np.float32([(cx + 2 * k * math.cos(t), cy + 2 * k * math.sin(t)) for t in np.linspace(0, 6, 8)]) * S)
    put(c, lf, col[2]); put(c, l2, col[3]); put(c, pt, col[0]); put(c, mid, col[1])
def cliff(c, y0, seed=0, col=("#8a3a42", "#5c2430", "#b0606180"[:7], "#3a1820")):
    """The meadow breaks off at the lower edge of the card: red rock with grass hanging over it."""
    r = random.Random(f"{c.slug}cliff{seed}"); m = band(c, [(x, y0 + r.uniform(-3, 3)) for x in range(X0, X1 + 1, 40)], col[0]); H = Y1 - y0; d, l, k = [], [], []
    x = X0 - 6
    while x < X1 + 6:
        w = r.uniform(7, 22); g = r.random(); q = np.float32([(x, y0 - 6), (x + w * r.uniform(.5, .9), y0 - 6), (x + w * r.uniform(.35, .8), Y1 + 4), (x + r.uniform(-3, 3), Y1 + 4)]) * S; (d if g < .42 else l if g < .72 else k if g < .84 else []).append(q); x += w
    put(c, d, col[1], m); put(c, l, col[2], m); put(c, k, col[3], m); s, g1, g2, g3 = [], [], [], []
    for x in np.arange(X0 - 40, X1 + 10, 21): s.append(blade(x + r.uniform(-8, 8), y0 + r.uniform(2, 7), r.uniform(-3, 5), r.uniform(50, 100), r.uniform(7, 12), 2, True)); (g1 if r.random() < .5 else g2).append(blade(x + r.uniform(-8, 8), y0 + r.uniform(-7, 2), r.uniform(-3, 6), r.uniform(50, 105), r.uniform(8, 13), r.uniform(1, 4), True)); g3.append(blade(x + r.uniform(-8, 8), y0 + r.uniform(-9, -1), r.uniform(-3, 5), r.uniform(26, 60), r.uniform(2, 4), 2, True))
    put(c, s, "#2d1a1c"); put(c, g1, "#6f9549"); put(c, g2, "#8fa653"); put(c, g3, "#c2bd68"); return m
