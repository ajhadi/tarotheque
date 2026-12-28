"""Gold objects drawn by hand on the painted cards: crowns, tiara, chalice, coin, staff head, patterns. Local shapes are placed with at()."""
import cv2, numpy as np, math
from fig import S, CW, CH, KY, X0, X1, Y0, Y1, GOLD, INK, G, u8, disk
import pen
def at(c, pts, u, v, k=1.0, rot=0, flip=False):
    """Local points (card units around 0, 0) -> pixel polyline at picture position (u, v)."""
    x, y = float(c.x(u)), float(c.y(v)); a = math.radians(rot); p = np.array(pts, float)[:, :2] * k
    if flip: p[:, 0] *= -1
    return np.float32(np.stack([x + p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), y + p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a)], 1) * S)
def smooth(pts, closed=True, n=8):
    p = [tuple(q) for q in pts]
    if closed: p = [p[-1]] + p + [p[0], p[1]]; s = pen.sample([q[:2] for q in p], n); return s[n:-n]
    return pen.sample([q[:2] for q in p], n)
def fill(polys):
    a = np.zeros((CH, CW), np.uint8)
    for p in polys: cv2.fillPoly(a, [np.int32(np.round(p * 16))], 1, shift=4)
    return a > 0
def lines(polys, w):
    a = np.zeros((CH, CW), np.uint8); cv2.polylines(a, [np.int32(np.round(p * 16)) for p in polys], False, 1, max(1, round(w * S)), cv2.LINE_8, 4); return a > 0
def dab(c, polys, col, clip=None, w=0):
    """Paint polygons (or lines of width w) in one colour, working only in the small window they need."""
    v = np.vstack(polys); g = round(w * S) + 4; x0, y0 = [max(int(t) - g, 0) for t in v.min(0)]; x1, y1 = min(int(v[:, 0].max()) + g, CW), min(int(v[:, 1].max()) + g, CH)
    if x1 <= x0 or y1 <= y0: return
    a = np.zeros((y1 - y0, x1 - x0), np.uint8); q = [np.int32(np.round((p - [x0, y0]) * 16)) for p in polys]
    if w: cv2.polylines(a, q, False, 1, max(1, round(w * S)), cv2.LINE_8, 4)
    else: [cv2.fillPoly(a, [p], 1, shift=4) for p in q]
    m = a > 0; m = m if clip is None else m & clip[y0:y1, x0:x1]; c.fixed[y0:y1, x0:x1][m] = c.col(col); c.paint[y0:y1, x0:x1][m] = True
def goldshape(c, m, edge=1.5, depth=6, tone=(.3, .62)): return c.gold(m, depth=depth, edge=edge, tone=tone)
FLEUR = [(0, -30), (5, -24), (4, -18), (10, -20), (14, -14), (9, -9), (4, -10), (4, 0), (-4, 0), (-4, -10), (-9, -9), (-14, -14), (-10, -20), (-4, -18), (-5, -24)]
def crown(c, u, v, w, h=1.0, bend=6, points=5, spread=1.0, rot=0, gems=True, body=None):
    """Open crown: band of width w around (u, v), leaves standing on it."""
    r = w / 2; arc = lambda x, d: d - bend * (1 - (x / r) ** 2); top, polys = [], []; k = r / 42 * 1.0
    for i in range(points):
        t = 2 * i / (points - 1) - 1; x = t * r * .93; s = 1 - .35 * abs(t); kx = k * s; q = [(p[0] * kx, p[1] * k * h * (1.05 if i % 2 == points // 2 % 2 else .78)) for p in FLEUR]; a = math.radians(t * 20 * spread); q = [(x + p[0] * math.cos(a) - p[1] * math.sin(a), arc(x, -4 * k) + p[0] * math.sin(a) + p[1] * math.cos(a)) for p in q]; polys.append(at(c, smooth(q), u, v, 1, rot))
    xs = np.linspace(-r, r, 13); band = [(x, arc(x, -6 * k)) for x in xs] + [(x, arc(x, 6 * k)) for x in xs[::-1]]; polys2 = [at(c, band, u, v, 1, rot)]
    if body: polys.append(at(c, [(-r, arc(-r, 0)), (-r * 1.02, -body), (r * 1.02, -body), (r, arc(r, 0))], u, v, 1, rot))
    goldshape(c, fill(polys), 1.4, 4); goldshape(c, fill(polys2), 1.2, 4)
    c.pressed([at(c, [(x, arc(x, -3.6 * k)) for x in xs], u, v, 1, rot), at(c, [(x, arc(x, 3.6 * k)) for x in xs], u, v, 1, rot)], fill(polys2), 1.0)
    if gems:
        for i in range(points * 2 - 1): t = 2 * (i + .5) / (points * 2 - 1) - 1; x = t * r; c.flat(fill([at(c, [(x + 2.1 * k * math.cos(q), arc(x, 0) + 2.1 * k * math.sin(q)) for q in np.linspace(0, 6.28, 9)], u, v, 1, rot)]), GOLD["dark"])
def tiara(c, u, v, w=88, h=128, rot=0):
    """Papal tiara: white cap with three crowns; (u, v) = middle of the lower edge."""
    r = w / 2; cap = [(-r, 0), (-r * .98, -h * .22), (-r * .78, -h * .5), (-r * .5, -h * .76), (-r * .2, -h * .9), (0, -h * .93), (r * .2, -h * .9), (r * .5, -h * .76), (r * .78, -h * .5), (r * .98, -h * .22), (r, 0), (r * .5, -8), (0, -11), (-r * .5, -8)]
    m = fill([at(c, smooth(cap), u, v, 1, rot)]); c.flat(c.rim(m, 1.5), INK); c.flat(m, "#ece2c8"); sh = fill([at(c, smooth([(r * .55, -4), (r * .62, -h * .4), (r * .3, -h * .82), (r * .6, -h * .7), (r * .95, -h * .25), (r * .96, -3)]), u, v, 1, rot)]) & m; c.flat(sh, "#cdbf9d"); c.flat(lines([at(c, [(-r * .3, -h * .1), (-r * .28, -h * .5), (-r * .1, -h * .85)], u, v, 1, rot), at(c, [(r * .22, -h * .1), (r * .22, -h * .5), (r * .08, -h * .85)], u, v, 1, rot)], 1) & m, "#cdbf9d")
    U = lambda y: (u + (-y * -math.sin(math.radians(rot))) / 1.2, v)
    for y, ww, b in ((h * .74, w * .56, 3.5), (h * .42, w * .84, 5), (h * .04, w * 1.06, 8)):
        a = math.radians(rot); du, dv = (y * math.sin(a)), (-y * math.cos(a)); crown(c, float(c.u(float(c.x(u)) + du)), v + dv / KY, ww, 1.12, b, 5, 1.5, rot)
    a = math.radians(rot); k = (h * .93 + 5); x, y = float(c.x(u)) + k * math.sin(a), float(c.y(v)) - k * math.cos(a); q = np.zeros((CH, CW), np.uint8); cv2.circle(q, (round(x * S), round(y * S)), round(5.5 * S), 1, -1); goldshape(c, q > 0, 1.3, 4)
def sunmotif(R, k=8, turn=0, n=5, inner=.34):
    """Pressed sun as polylines: k bundles of rays with wavy flames between them."""
    out = []; step = 360 / k; gap = R * (.078 if k <= 6 else .062); pol = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    for i in range(k):
        a = turn + i * step; co, si = math.cos(math.radians(a)), math.sin(math.radians(a))
        for j in range(n): o = (j - (n - 1) / 2) * gap; r1 = math.sqrt(max((R * .97) ** 2 - o * o, 1)) * (1 - .05 * abs(j - (n - 1) / 2)); r0 = R * (inner + .06 * abs(j - (n - 1) / 2)); out.append([(co * r0 - si * o, si * r0 + co * o), (co * r1 - si * o, si * r1 + co * o)])
        q = lambda r, d: pol(R * r, a + step / 2 + d); out.append(pen.sample([(0, 0), q(.13, -40), q(.27, 14), q(.42, -9), q(.58, 7), q(.72, -4), q(.82, 5), q(.82, 13), q(.74, 13)], 4))
    return out
def disc(c, u, v, r, k=6, turn=0, edge=1.6):
    """Gold coin or orb with a pressed sun; r in card units."""
    m = fill([at(c, [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 60)], u, v)]); c.gold(m, depth=r * .3, edge=edge, tone=(.25, .7)); inner = fill([at(c, [(r * .95 * math.cos(t), r * .95 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 60)], u, v)])
    if k: c.pressed([at(c, q, u, v) for q in sunmotif(r * .9, k, turn)], inner, 1.2)
    c.flat(c.rim(inner, 1) & m, GOLD["dark"]); return m
def rings(c, u, v, r, clip, w=1.3):
    """The three linked rings of the Sforza family."""
    q = [];
    for a in (-90, 30, 150):
        x, y = r * .62 * math.cos(math.radians(a)), r * .62 * math.sin(math.radians(a))
        for rr in (r * .62, r * .5): q.append(at(c, [(x + rr * math.cos(t), y + rr * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 30)], u, v))
        q.append(at(c, [(x + r * .62 * math.cos(math.radians(a)), y + r * .62 * math.sin(math.radians(a))), (x + r * .85 * math.cos(math.radians(a)), y + r * .85 * math.sin(math.radians(a)))], u, v))
    c.pressed(q, clip, w)
def crownsprig(c, u, v, k, clip, w=1.3):
    """Ducal crown with a palm and a laurel branch, pressed into gold cloth."""
    q = [[(-20, 0), (-10, 3), (0, 4), (10, 3), (20, 0)], [(-20, 5), (-10, 8), (0, 9), (10, 8), (20, 5)], [(-20, 5), (-21, 0), (-24, -9), (-16, -4), (-12, -13), (-7, -3), (0, -14), (7, -3), (12, -13), (16, -4), (24, -9), (21, 0), (20, 5)]]
    palm = pen.sample([(-4, -2), (-10, -18), (-24, -34)], 5); laurel = pen.sample([(4, -2), (10, -18), (24, -34)], 5); q += [palm, laurel]
    for i in range(3, len(palm), 1): x, y = palm[i]; q += [[(x, y), (x - 9, y - 1), (x - 14, y + 5)], [(x, y), (x + 1, y - 9), (x + 6, y - 13)]]
    for i in range(3, len(laurel), 2):
        x, y = laurel[i]
        for a in (-150, -10): b = math.radians(a); q.append([(x + 6 * math.cos(b) + 6 * math.cos(t) * math.cos(b) - 2.6 * math.sin(t) * math.sin(b), y + 6 * math.sin(b) + 6 * math.cos(t) * math.sin(b) + 2.6 * math.sin(t) * math.cos(b)) for t in np.linspace(0, 2 * np.pi, 10)])
    c.pressed([at(c, p, u, v, k) for p in q], clip, w)
def chalice(c, u, v, k=1.0, rot=0, flip=False):
    """Tall covered cup with a spire; (u, v) = middle of the foot."""
    R = [(0, -330), (4, -318), (3, -308), (7, -300), (4, -292), (9, -262), (18, -232), (30, -206), (38, -198), (44, -192), (44, -184), (52, -178), (62, -166), (63, -150), (52, -136), (44, -132), (44, -122), (40, -106), (28, -88), (16, -78), (10, -72), (9, -64), (18, -58), (20, -50), (12, -44), (8, -38), (9, -26), (18, -14), (38, -8), (40, 0), (0, 3)]
    out = [(x, y, 0) for x, y in R]; poly = out + [(-x, y, 0) for x, y, _ in reversed(out) if x]; m = fill([at(c, smooth(poly, True, 5), u, v, k, rot, flip)]); c.gold(m, depth=12, edge=1.7, tone=(.28, .62)); q = []
    for y, w, b in ((-196, 40, 6), (-188, 44, 6), (-182, 46, 6), (-134, 46, 7), (-126, 43, 7), (-74, 12, 2), (-44, 12, 2), (-8, 36, 5), (-3, 38, 5), (-262, 8, 2), (-300, 6, 1)): q.append([(-w, y), (-w * .5, y + b * .8), (0, y + b), (w * .5, y + b * .8), (w, y)])
    for x in (-38, -19, 0, 19, 38): q.append([(x + 8 * math.cos(t), -156 + 9 * math.sin(t) + 5 * (1 - (x / 60) ** 2)) for t in np.linspace(0, 2 * np.pi, 14)])
    for x in (-22, -8, 8, 22): q.append([(x, -194), (x * .8, -222), (x * .35, -262), (x * .1, -296)])
    for x in (-24, -10, 10, 24): q.append([(x * 1.4, -122), (x, -100), (x * .4, -80)])
    for x in (-14, 14): q.append([(x * 2.2, -8), (x, -20), (x * .5, -36)])
    c.pressed([at(c, pen.sample(p, 4) if len(p) < 8 else p, u, v, k, rot, flip) for p in q], m, 1.3); return m
def staffhead(c, u, v, k=1.0, rot=0):
    """Gold baluster on a staff; (u, v) = lower end, grows upwards."""
    prof = [(0, 5), (5, 12), (14, 16.5), (24, 15), (32, 8), (38, 6.5), (46, 9), (58, 14), (72, 21), (82, 26), (92, 26.5), (104, 21), (116, 15), (126, 10), (134, 7), (140, 9), (147, 15), (157, 17.5), (167, 13), (172, 5)]
    m = fill([at(c, smooth([(w, -y) for y, w in prof] + [(-w, -y) for y, w in reversed(prof)]), u, v, k, rot)]); c.gold(m, depth=7, edge=1.6, tone=(.3, .62)); q = [[(-w, -y), (0, -y + 5), (w, -y)] for y, w in ((15, 16), (20, 16), (68, 20), (74, 22), (100, 23), (106, 21), (154, 17), (159, 17), (40, 8), (131, 9))] + [[(-8, -64), (-3, -50), (1, -65), (6, -51)], [(-10, -112), (-5, -123), (1, -110), (7, -122)]]
    c.pressed([at(c, pen.sample(p, 4), u, v, k, rot) for p in q], m, 1.2); return m
def rod(c, u0, v0, u1, v1, w=8, cols=("#c98a35", "#e8c25a", "#f3dd92")):
    """Straight staff with a light side."""
    a, b = np.array([float(c.x(u0)), float(c.y(v0))]), np.array([float(c.x(u1)), float(c.y(v1))]); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); q = lambda s, t: np.float32([a + n * s, b + n * s, b + n * t, a + n * t]) * S; m = fill([q(-w / 2, w / 2)]); c.flat(c.rim(m, 1.4), INK); c.flat(m, cols[1]); c.flat(fill([q(w * .16, w / 2)]), cols[0]); c.flat(fill([q(-w * .3, -w * .08)]), cols[2]); return m
def border(c, s, w=13, clip=None, step=13, closed=False, geo=None):
    """Pressed border along an edge: two lines with small rings between them."""
    p = (geo or c).pts(s, True, closed); d = np.gradient(p, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6); q = [p + n * w * S * .5, p - n * w * S * .5, p + n * w * S * .34, p - n * w * S * .34]; L = np.cumsum(np.r_[0, np.hypot(*np.diff(p, axis=0).T)]); r = w * .2 * S
    for t in np.arange(step * S / 2, L[-1], step * S): x, y = np.interp(t, L, p[:, 0]), np.interp(t, L, p[:, 1]); q.append(np.float32([(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 9)]))
    c.pressed([np.float32(v) for v in q], np.ones((CH, CW), bool) if clip is None else clip, 1.1)
def eagle(c, u, v, k, clip, col="#1d1613", flip=False):
    """Black heraldic eagle, head to the left; (u, v) = middle of the body, about 150 x 170 card units."""
    P = [];  add = lambda pts, m=False: P.append(at(c, smooth([((-x if m != flip else x), y) for x, y in pts]), u, v, k))
    add([(-2, -52), (6, -38), (10, -14), (12, 10), (8, 30), (0, 44), (-8, 30), (-12, 10), (-10, -14), (-8, -38)])
    add([(6, -44), (4, -66), (-2, -80), (-14, -86), (-24, -80), (-34, -76), (-42, -66), (-34, -68), (-26, -66), (-30, -60), (-20, -60), (-14, -50), (-10, -40)])
    for m in (False, True):
        add([(4, -40), (16, -54), (26, -74), (40, -92), (54, -98), (62, -90), (58, -80), (50, -78), (54, -66), (46, -48), (34, -30), (20, -12), (8, 0)], m)
        for i, (x, y, L, a) in enumerate(((54, -72, 66, 80), (47, -60, 66, 86), (39, -46, 58, 92), (30, -32, 48, 97), (21, -20, 36, 102))):
            b = math.radians(a); d, n = (math.cos(b), math.sin(b)), (-math.sin(b), math.cos(b)); w = 4.2; add([(x - n[0] * w, y - n[1] * w), (x + d[0] * L * .6 - n[0] * w, y + d[1] * L * .6 - n[1] * w), (x + d[0] * L, y + d[1] * L), (x + d[0] * L * .6 + n[0] * w * .8, y + d[1] * L * .6 + n[1] * w * .8), (x + n[0] * w, y + n[1] * w)], m)
        add([(6, 24), (18, 28), (30, 36), (38, 48), (34, 54), (24, 44), (12, 38), (4, 34)], m)
        for a, L in ((-20, 22), (20, 24), (62, 20), (150, 13)):
            b = math.radians(a); d, n = (math.cos(b), math.sin(b)), (-math.sin(b), math.cos(b)); x, y = 36, 51; add([(x - n[0] * 3.4, y - n[1] * 3.4), (x + d[0] * L * .6 - n[0] * 2.6, y + d[1] * L * .6 - n[1] * 2.6), (x + d[0] * L, y + d[1] * L), (x + d[0] * L * .6 + n[0] * 2, y + d[1] * L * .6 + n[1] * 2), (x + n[0] * 3.4, y + n[1] * 3.4)], m)
        add([(1, 34), (9, 50), (12, 66), (22, 78), (30, 74), (32, 82), (24, 90), (12, 84), (5, 68), (-1, 52)], m)
    add([(-5, 38), (5, 38), (5, 66), (9, 86), (0, 100), (-9, 86), (-5, 66)])
    m = fill(P) & clip; c.flat(m, col); c.pressed([at(c, [((-x if flip else x), y) for x, y in q], u, v, k) for q in ([(-14, -74), (-12, -75), (-10, -73), (-12, -71), (-14, -74)], [(-5, -20), (0, -15), (5, -20)], [(-6, -6), (0, 0), (6, -6)], [(-6, 8), (0, 14), (6, 8)], [(-4, 22), (0, 27), (4, 22)])], m, 1.1, False); return m
def fringe(c, s, L, step, clip, bend=3, start=0, both=False, w=1.2, turn=0):
    """Fur or feather edge: short strokes across a line (picture coordinates), pointing to its left side."""
    p = c.pts(s, True, False); d = np.gradient(p, axis=0); n = np.stack([d[:, 1], -d[:, 0]], 1) / (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6); t = np.stack([-n[:, 1], n[:, 0]], 1); K = np.cumsum(np.r_[0, np.hypot(*np.diff(p, axis=0).T)]); out = []
    for q in np.arange(step * S / 2, K[-1], step * S):
        i = min(int(np.searchsorted(K, q)), len(p) - 1); a = math.radians(turn); nn = n[i] * math.cos(a) + t[i] * math.sin(a); r = c.rng.uniform(.85, 1.08); out.append(np.float32([p[i] + nn * start * S, p[i] + nn * L * .5 * S * r + t[i] * bend * S, p[i] + nn * L * S * r]))
    c.pressed([np.float32(pen.sample([tuple(k) for k in o], 5)) for o in out], clip, w); return out
def ribbonring(c, u, v, R, w, clip, n=6, turn=0, col=("#2f4088", "#1a2450", "#5a72b4")):
    """Blue ribbon laid in a ring, pinched where its parts meet. R: outer radius in card units."""
    t = np.linspace(0, 2 * np.pi, 145); q = np.abs(((np.degrees(t) - turn) % (360 / n)) - 180 / n) / (180 / n); p = w * .3 * np.clip((q - .72) / .28, 0, 1) ** 1.5
    ring = lambda r: at(c, [(a * math.cos(b), a * math.sin(b)) for a, b in zip(r, t)], u, v); o, i = ring(R - p), ring(R - w + p); a = np.zeros((CH, CW), np.uint8); cv2.fillPoly(a, [np.int32(np.round(o * 16))], 1, shift=4); cv2.fillPoly(a, [np.int32(np.round(i * 16))], 0, shift=4); m = (a > 0) & clip
    c.flat(m, col[0]); hi = ring(R - w * .3 - p * .8); c.flat(lines([hi[k * 24 // 1 + 4: k * 24 + 20] for k in range(6)], 1.8) & m, col[2]); c.flat(lines([o, i], 1.5) & clip, col[1])
    for k in range(n): b = math.radians(turn + k * 360 / n + 180 / n + 180 / n); c.flat(lines([at(c, [((R - w * .8) * math.cos(b - .03), (R - w * .8) * math.sin(b - .03)), ((R - w * .2) * math.cos(b + .03), (R - w * .2) * math.sin(b + .03))], u, v)], 1.4) & m, col[1])
    return m
def suncloth(c, u, v, R, clip, k=8, turn=0, spots=True):
    """Sun of hatched rays that fills a ring, with small blue dots between the rays."""
    c.pressed([at(c, q, u, v) for q in sunmotif(R, k, turn, 5, .3)], clip, 1.15)
    if spots: c.flat(fill([at(c, [(R * .5 * math.cos(math.radians(turn + (i + .5) * 360 / k)) + 2.6 * math.cos(t), R * .5 * math.sin(math.radians(turn + (i + .5) * 360 / k)) + 2.6 * math.sin(t)) for t in np.linspace(0, 6, 9)], u, v) for i in range(k)]) & clip, "#2f4088")
def feathers(c, rows, clip, w=1.3):
    """Pressed feather rows: every row is (inner line, outer line, number of feathers); feathers run from one line to the other."""
    out = []
    for a, b, n in rows:
        p, q = c.pts(a, True, False), c.pts(b, True, False); g = lambda s, t: np.array([np.interp(t, np.linspace(0, 1, len(s)), s[:, k]) for k in (0, 1)])
        for i in range(n):
            t0, t1, tm = i / n, (i + 1) / n, (i + .5) / n; a0, a1, b0, b1, bm = g(p, t0), g(p, t1), g(q, t0), g(q, t1), g(q, tm); d = bm - g(p, tm); e = lambda s, r, k: s + (r - s) * k
            out += [np.float32(pen.sample([tuple(a0), tuple(e(a0, b0, .55)), tuple(e(a0, b0, .9)), tuple(bm + d * .06), tuple(e(a1, b1, .9)), tuple(e(a1, b1, .55)), tuple(a1)], 6)), np.float32([g(p, tm) + d * .12, g(p, tm) + d * .9])]
    c.pressed(out, clip, w)
def wheel(c, cx, cy, rx, ry, k=.74, n=10, turn=9):
    """Cart wheel seen from the side at a slant; centre and radii in card units."""
    e = lambda q, a=0, b=2 * np.pi, m=90: np.float32([(cx + rx * q * math.cos(t), cy + ry * q * math.sin(t)) for t in np.linspace(a, b, m)]) * S
    ring = fill([e(1)]) & ~fill([e(k)]); sp = []
    for i in range(n):
        a = math.radians(turn + i * 360 / n); d = np.array([-math.sin(a) * rx / ry, math.cos(a)]); p0, p1 = np.array([cx + rx * .1 * math.cos(a), cy + ry * .1 * math.sin(a)]), np.array([cx + rx * (k + .03) * math.cos(a), cy + ry * (k + .03) * math.sin(a)]); sp.append(np.float32([p0 - d * 6, p1 - d * 4, p1 + d * 4, p0 + d * 6]) * S)
    s = fill(sp); hub = fill([e(.2)]); m = ring | s | hub; c.flat(c.rim(m, 1.6), INK); c.flat(s, "#dd9f34"); c.flat(fill([np.float32([q[0], q[1], (q[1] + q[2]) / 2 * .5 + q[1] * .5, (q[0] + q[3]) / 2 * .5 + q[0] * .5]) for q in sp]), "#f2cf6c"); c.flat(ring, "#e3a83e"); c.flat(fill([e(.99)]) & ~fill([e(.945)]), "#f4d67c"); c.flat(fill([e(k + .055)]) & ~fill([e(k)]), "#b87927"); c.flat(lines([e(k + .07), e(.93)], 1.2), "#8a5a1e"); c.flat(hub, "#e3a83e"); c.flat(lines([e(.2), e(.11)], 1.4), "#8a5a1e"); c.flat(fill([e(.08)]), "#8a5a1e")
    for i in range(28): t = i * 2 * np.pi / 28; c.flat(fill([np.float32([(cx + rx * .87 * math.cos(t) + 2.6 * math.cos(q), cy + ry * .87 * math.sin(t) + 2.6 * math.sin(q)) for q in np.linspace(0, 6, 9)]) * S]), "#f7e3a0")
    return m
def smallsun(c, u, v, r, clip, w=1.4, col=None):
    """Simple pressed sun for cloth: ring, eight straight rays and eight wavy ones."""
    q = [[(r * .26 * math.cos(t), r * .26 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 18)], [(r * .1 * math.cos(t), r * .1 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 10)]]
    for i in range(8):
        a = i * math.pi / 4; q.append([(r * .38 * math.cos(a), r * .38 * math.sin(a)), (r * math.cos(a), r * math.sin(a))]); b = a + math.pi / 8; f = lambda k, d: (r * k * math.cos(b + d), r * k * math.sin(b + d)); q.append(pen.sample([f(.36, 0), f(.5, .16), f(.66, -.13), f(.84, .07)], 4))
    if col: c.flat(lines([at(c, p, u, v) for p in q], w) & clip, col); return
    c.pressed([at(c, p, u, v) for p in q], clip, w)
def brocade(c, clip, kinds=("rings", "crown"), step=80, size=1.0, dx=0, dy=0, cut=None):
    """Regular cloth pattern: motifs on a staggered grid, cut off at the edge of the cloth."""
    free = clip if cut is None else clip & ~cut; ys, xs = np.nonzero(clip); x0, x1, y0, y1 = xs.min() / S, xs.max() / S, ys.min() / S, ys.max() / S; j = 0; y = y0 + step * .3 + dy
    while y < y1 + step * .3:
        i = 0; x = x0 + dx % step - step + (j % 2) * step / 2
        while x < x1 + step * .4:
            r = step * .36; a, b, e, f = [int(max(q, 0) * S) for q in (y - r, y + r, x - r, x + r)]; w = free[a:b, e:f]
            if w.size and w.sum() / (4 * r * r * S * S) > .42:
                u, v = float(c.u(x)), (y - Y0) / KY; k = kinds[(i + j) % len(kinds)] if len(kinds) > 1 else kinds[0]
                if k == "rings": rings(c, u, v, step * .33 * size, clip)
                elif k == "crown": crownsprig(c, u, v + step * .12, step / 74 * size, clip)
                elif k == "sun": smallsun(c, u, v, step * .37 * size, clip)
                elif k == "bigsun": c.pressed([at(c, q, u, v) for q in sunmotif(step * .44 * size, 8, 0, 3, .3)], clip, 1.25)
            i += 1; x += step
        j += 1; y += step * .8
def cloth(c, m, pal, folds=(), depth=7, edge=1.7, side=1):
    """Painted cloth in the manner of c.gold: pal = (base, shade, light, dark line)."""
    old = dict(GOLD); GOLD.update(mid=pal[0], light=pal[0], shade=pal[1], lite=pal[2], dark=pal[3]); c.gold(m, folds, depth, edge, side=side); GOLD.update(old); return m
ORANGE = ("#c97b42", "#9c5228", "#e3a468", "#6b3216"); BLUECLOTH = ("#2a3f85", "#1b2a5e", "#4d66ad", "#121b3f"); GREENCLOTH = ("#5f7a35", "#3f5626", "#93a850", "#26371a"); WHITECLOTH = ("#ece4d0", "#cfc3a5", "#faf6ea", "#8f8263"); REDCLOTH = ("#b03a30", "#7d2320", "#d2695a", "#4f1414")
GOTHIC = {"r": (6, [[(1, 0), (1, 9), (2.5, 10)], [(1, 8), (3, 10), (5, 8.6)]]), "e": (7, [[(5.5, 2), (3.5, 0), (1, 2), (1, 8), (3.5, 10), (5.5, 8), (1.4, 5)]]), "g": (7.5, [[(5.5, 8.5), (3.5, 10), (1, 8), (1, 3), (3, 1.2), (5.5, 3)], [(5.5, 10), (5.5, -1), (3.5, -4), (1, -2.6)]]),
          "n": (7.8, [[(1, 0), (1, 10)], [(1, 8.2), (3.5, 10), (5.5, 8), (5.5, 1), (6.6, 0)]]), "o": (7.4, [[(3.3, 10), (1, 8), (1, 2), (3.3, 0), (5.6, 2), (5.6, 8), (3.3, 10)]]), "a": (7.4, [[(1.2, 8.2), (3, 10), (5.2, 8.4), (5.2, 1.2), (6.2, 0)], [(5.2, 5.8), (2.2, 5), (1, 2.8), (2.4, 0), (5.2, 1.8)]]),
          "b": (7.4, [[(1, 15), (1, 2), (3.3, 0), (5.6, 2), (5.6, 7.6), (3.4, 9.6), (1, 8)]]), "v": (7.4, [[(1, 10), (1, 3), (3.2, 0), (5.6, 3), (5.6, 8), (4.4, 10)]]), "i": (4.4, [[(1.6, 10), (1.6, 1), (2.6, 0)], [(1.2, 12.6), (2.2, 13.4)]]), "s": (6.4, [[(5, 9), (3.2, 10), (1.2, 8), (4.8, 3.4), (3, 0), (.8, 1.4)]]),
          "u": (7.6, [[(1, 10), (1, 2), (3.2, 0), (5.4, 2)], [(5.4, 10), (5.4, 1), (6.5, 0)]]), "m": (11.2, [[(1, 0), (1, 10)], [(1, 8.2), (3.2, 10), (5, 8), (5, 0)], [(5, 8.2), (7.2, 10), (9, 8), (9, 1), (10, 0)]]), " ": (4.5, [])}
def writing(line, text, size, start=.5, up=0):
    """Letters along a pixel polyline; start: place of the middle of the text (0 to 1); returns polylines."""
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]; k = size / 10 * S; total = sum(GOTHIC[ch][0] for ch in text) * k; pos = L[-1] * start - total / 2; out = []
    def place(d, h): d = np.clip(d, 0, L[-1]); x, y = np.interp(d, L, line[:, 0]), np.interp(d, L, line[:, 1]); x2, y2 = np.interp(min(d + 6, L[-1]), L, line[:, 0]), np.interp(min(d + 6, L[-1]), L, line[:, 1]); x1, y1 = np.interp(max(d - 6, 0), L, line[:, 0]), np.interp(max(d - 6, 0), L, line[:, 1]); q = math.hypot(x2 - x1, y2 - y1) + 1e-6; return (x + (y2 - y1) / q * h, y - (x2 - x1) / q * h)
    for ch in text:
        for s in GOTHIC[ch][1]: out.append(np.float32([place(pos + x * k, (y - 5) * k + up * S) for x, y in s]))
        pos += GOTHIC[ch][0] * k
    return out
def scroll(c, s, w, text, size, start=.5, w2=None, turn=False):
    """Gold banner along a line with pressed letters."""
    p = c.pts(s, True, False); m = c.stroke(s, w, w2 or w); c.gold(m, [], 4, 1.5); d = np.gradient(p, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6); c.pressed([p + n * (w / 2 - 3) * S, p - n * (w / 2 - 3) * S], m, 1.1); q = writing(p[::-1] if turn else p, text, size, start); a = lines(q, 2.0) & m; c.flat(a, GOLD["dark"]); return m
def donkey_ear(c, s, inner):
    m = c.area(s); c.gold(m, [], 4, 1.4); c.pressed([c.pts(inner, True, False)], m, 1.4)
def sword(c, u0, v0, u1, v1, w=9, grip=None):
    """Steel blade from the hilt (u0, v0) to the point (u1, v1)."""
    a, b = np.array([float(c.x(u0)), float(c.y(v0))]), np.array([float(c.x(u1)), float(c.y(v1))]); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]]); q = lambda s, t, e=0: np.float32([a + n * s, a + d * (L - w * 1.5) + n * s * .8, b, a + d * (L - w * 1.5) + n * t * .8, a + n * t]) * S
    m = fill([q(-w / 2, w / 2)]); c.flat(c.rim(m, 1.5), INK); c.flat(m, "#aeb4c4"); c.flat(fill([np.float32([a, b, a + d * (L - w * 1.5) + n * w * .4, a + n * w / 2]) * S]) & m, "#7b8298"); c.flat(fill([np.float32([a - n * w * .34, a + d * (L - w * 2.4) - n * w * .3, a + d * (L - w * 2.4) - n * w * .12, a - n * w * .12]) * S]) & m, "#e3e6ee"); return m
def scales(c, u, v, u0, u1, vp, r=33):
    """Balance: beam from u0 to u1 at height v, two gold pans at height vp."""
    for uu in (u0, u1):
        x = float(c.x(uu)); rr = r; P = [c.pts(f"{uu} {v}", False), ]; a = np.float32([x * S, float(c.y(v)) * S]); y = float(c.y(vp)) * S
        st = [np.float32([a, [(x + k * rr) * S, y + (4 if k == 0 else 0) * S]]) for k in (-1, 0, 1)]; m = lines(st, 2.6); c.flat(m & ~(c.paint & False), INK); c.flat(lines(st, 1.3), "#efe2b8"); pan = fill([np.float32([(x + rr * math.cos(t), float(c.y(vp)) + rr * .62 * math.sin(t)) for t in np.linspace(0, np.pi, 24)]) * S]) | fill([np.float32([(x + rr * math.cos(t), float(c.y(vp)) + 5 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 30)]) * S]); c.gold(pan, [], 5, 1.5); c.flat(fill([np.float32([(x + rr * .9 * math.cos(t), float(c.y(vp)) + 3.6 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 30)]) * S]), GOLD["shade"])
    b = np.float32([c.pts(f"{u0 - 4} {v}", False)[0], c.pts(f"{u} {v}", False)[0], c.pts(f"{u1 + 4} {v}", False)[0]]); m = fill([np.float32([b[0] + [0, -2 * S], b[1] + [0, -5 * S], b[2] + [0, -2 * S], b[2] + [0, 2 * S], b[1] + [0, 5 * S], b[0] + [0, 2 * S]])]); goldshape(c, m, 1.5, 3)
def cu(pts): return np.float32(pts) * S
def trumpet(c, p0, p1, w=6.5, bell=27, col=("#2b3a70", "#7387bd", "#18204a")):
    """Long straight trumpet from the mouth p0 to the bell p1 (card units)."""
    a, b = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]]); T = np.r_[np.linspace(0, L - 70, 12), np.linspace(L - 66, L, 14)]; r = np.interp(T, [0, 40, L - 120], [w * .32, w * .5, w * .62]) + np.where(T > L - 70, (bell / 2 - w * .62) * np.clip((T - L + 70) / 70, 0, 1) ** 2.6, 0)
    m = fill([np.vstack([a + d * T[:, None] + n * r[:, None], (a + d * T[:, None] - n * r[:, None])[::-1]]).astype(np.float32) * S]); lip = fill([np.float32([b + n * bell / 2 * math.cos(t) + d * 4 * math.sin(t) for t in np.linspace(0, 2 * np.pi, 30)]) * S]); m |= lip; c.flat(c.rim(m, 1.4), INK); c.flat(m, col[0])
    sg = 1 if n[1] < 0 else -1; c.flat(fill([np.vstack([a + d * T[:, None] + n * r[:, None] * .72 * sg, (a + d * T[:, None] + n * r[:, None] * .3 * sg)[::-1]]).astype(np.float32) * S]) & m, col[1]); c.flat(fill([np.vstack([a + d * T[:, None] - n * r[:, None] * .95 * sg, (a + d * T[:, None] - n * r[:, None] * .5 * sg)[::-1]]).astype(np.float32) * S]) & m, col[2])
    c.flat(lip, col[0]); c.flat(c.rim(cv2.erode(u8(lip), disk(4)) > 0, .9) & lip, col[1])
    for q in (.3, .62): e = a + d * L * q; k = w * .85; g = fill([np.float32([e + n * k - d * 3, e + n * k + d * 3, e - n * k + d * 3, e - n * k - d * 3]) * S]); goldshape(c, g, 1.1, 2)
    return m
def plume(c, u0, v0, u1, v1, w=15, bend=0, col=("#ece4d0", "#a8977a", "#fbf7ea")):
    """White feather from its foot (u0, v0) to its tip (u1, v1), picture coordinates; width in card units."""
    a, b = np.array([float(c.x(u0)), float(c.y(v0))]), np.array([float(c.x(u1)), float(c.y(v1))]); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]]); t = np.linspace(0, 1, 30); mid = a + d * L * t[:, None] + n * (bend * 4 * t * (1 - t))[:, None]; r = w / 2 * np.clip(t / .22, 0, 1) ** .8 * np.sin(np.pi * np.clip(.5 + t * .5, 0, 1)) ** .55 + .8
    P = np.vstack([mid + n * r[:, None], (mid - n * r[:, None])[::-1]]).astype(np.float32) * S; dab(c, [np.vstack([P, P[:1]])], INK, None, 2.6); dab(c, [P], col[0]); q = []; x0, y0 = [max(int(k) - 4, 0) for k in P.min(0)]; clip = np.zeros((CH, CW), np.uint8) if not hasattr(c, "_pl") else c._pl; c._pl = clip; cv2.fillPoly(clip, [np.int32(np.round(P * 16))], 1, shift=4)
    for k in np.arange(.14, .97, 5.2 / L):
        p = np.array([np.interp(k, t, mid[:, i]) for i in (0, 1)]); e = min(k + 9 / L, 1); pe = np.array([np.interp(e, t, mid[:, i]) for i in (0, 1)]); re = np.interp(e, t, r)
        for sg in (1, -1): q.append(np.float32([p, pe + n * re * .94 * sg]) * S)
    cl = clip.view(bool); dab(c, q, col[1], cl, 1.0); dab(c, [mid.astype(np.float32) * S], col[3] if len(col) > 3 else "#5a4630", cl, 1.7); cv2.fillPoly(clip, [np.int32(np.round(P * 16))], 0, shift=4)
def star6(px, py, r, rot=0): return [np.float32([(px - r * S * math.cos(a), py - r * S * math.sin(a)), (px + r * S * math.cos(a), py + r * S * math.sin(a))]) for a in (math.radians(90 + rot), math.radians(30 + rot), math.radians(-30 + rot))]
def tassel(px, py, k=1.0):
    """Little gold crown with rays below it, as on the dress of The Star."""
    q = lambda p: np.float32([(px + x * k * S, py + y * k * S) for x, y in p]); return [q(pen.sample([(-w, y + 1.4), (0, y - .8), (w, y + 1.4)], 4)) for w, y in ((2.2, -9), (4.6, -5.6), (6.6, -2))] + [q([(x, 1), (x * 1.12, L)]) for x, L in ((-5.4, 8), (-2.7, 12), (0, 20), (2.7, 13), (5.4, 9))]
def doublelines(c, clip, L, gap=4.4, w=1.25, col="#e2b865"):
    out = []
    for s in L: p = c.pts(s, True, False); d = np.gradient(p, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6); out += [p + n * gap / 2 * S, p - n * gap / 2 * S]
    c.flat(lines(out, w) & clip, col)
def cord(c, L, w=6, col=("#efe9e6", "#5b66b2", "#a9add2")):
    """Twisted white and blue cord along lines in picture coordinates."""
    P = [c.pts(s, True, False) for s in L]; m = lines(P, w); c.flat(c.rim(m, 1.3), INK); c.flat(m, col[0]); tw = []
    for p in P:
        K = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; d = np.gradient(p, axis=0); d = d / (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6); n = np.stack([-d[:, 1], d[:, 0]], 1)
        for q in np.arange(4 * S, K[-1], 6.4 * S): i = min(int(np.searchsorted(K, q)), len(p) - 1); tw.append(np.float32([p[i] + n[i] * w * .5 * S - d[i] * 2.6 * S, p[i] - n[i] * w * .5 * S + d[i] * 2.6 * S]))
        c.flat(lines([p + n * w * .36 * S], 1.4) & m, col[2])
    c.flat(lines(tw, 1.7) & m, col[1]); return m
def raystar(c, u, v, tips, w=11, core=9):
    """Star of long flat gold rays; tips in picture coordinates."""
    o = np.array([float(c.x(u)), float(c.y(v))]); A, B = [], []
    for a, b in tips: t = np.array([float(c.x(a)), float(c.y(b))]); d = (t - o) / np.linalg.norm(t - o); n = np.array([-d[1], d[0]]); L = np.linalg.norm(t - o); k = o + d * min(L * .28, 26); A.append(np.float32([o, k + n * w / 2, t, k - n * w / 2]) * S); B.append(np.float32([o, k - n * w / 2, t]) * S)
    m = fill(A); c.flat(c.rim(m, 1.3), INK); c.flat(m, "#efcf77"); c.flat(fill(B) & m, "#c99438"); c.flat(lines([np.float32([o, np.array([float(c.x(a)), float(c.y(b))])]) * S for a, b in tips], .9) & m, "#8a5a1e"); q = fill([np.float32([o + core * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(0, 6.1, 24)]) * S]); goldshape(c, q, 1.2, 3); return m
