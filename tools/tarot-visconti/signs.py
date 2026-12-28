"""Suit signs, flowers and ribbons of the number cards, drawn after the originals as vectors. Every sign is placed with its own small unevenness, so that no two look stamped."""
import math, random
from pen import curve, sample, num
GOLD, GDARK, GLITE, GSH, GHI = "#c2943f", "#744a17", "#efd592", "#a97b30", "#d3a853"
BLUE, BDARK, BLITE = "#2f4a8c", "#1e2f60", "#5a78b8"; RED, RDARK, RLITE = "#b8452f", "#8a2f22", "#dd8a68"; HALO, HRED = "#e0ab80", "#b5492f"
GREEN, GRDARK, GRLITE = "#4c7f3c", "#33602f", "#7aa04e"; PAPER, EDGE, WHITE = "#efe3c2", "#e8d8b0", "#f6efdb"
rad = math.radians; pol = lambda r, a, *c: (r * math.cos(rad(a)), r * math.sin(rad(a))) + c
class Pen:
    """Collects path data by layer and style; paths of the same layer and style become one element."""
    def __init__(self): self.q = {}
    def add(self, layer, style, d): self.q.setdefault((layer, style), []).append(d)
    def out(self): return "".join(f"<path {st} d=\"{''.join(d)}\"/>" for (_, st), d in sorted(self.q.items(), key=lambda t: t[0][0]))
fill = lambda c, extra="": f'fill="{c}"{extra}'
line = lambda c, w, extra="": f'fill="none" stroke="{c}" stroke-width="{num(w, 2)}" stroke-linecap="round" stroke-linejoin="round"{extra}'
class Place:
    """Local points -> card units: turned, scaled, moved and slightly bent by a few slow waves."""
    def __init__(s, x, y, k=1.0, rot=0, seed=0, amp=1.1, wave=95, kx=1.0, flip=False):
        s.x, s.y, s.k, s.kx, s.seed = x, y, k, kx * (-1 if flip else 1), str(seed); s.c, s.s = math.cos(rad(rot)), math.sin(rad(rot)); r = random.Random(s.seed); s.r = r; s.w = []
        for _ in range(4): a, L = r.uniform(0, 2 * math.pi), wave * r.uniform(.55, 1.5); s.w.append((math.cos(a) * 2 * math.pi / L, math.sin(a) * 2 * math.pi / L, r.uniform(0, 6.3), amp * r.uniform(.3, .75), r.uniform(0, 6.3)))
    def pt(s, x, y):
        x, y = x * s.k * s.kx, y * s.k; X, Y = s.x + x * s.c - y * s.s, s.y + x * s.s + y * s.c; dx = dy = 0
        for a, b, p, m, q in s.w: v = math.sin(a * X + b * Y + p) * m; dx += v * math.cos(q); dy += v * math.sin(q)
        return X + dx, Y + dy
    def pts(s, p, closed, step=26):
        """A third value 1 marks a corner; long straight sides get points in between so that they bend too."""
        p = [tuple(q) + (0,) * (3 - len(q)) for q in p]; o = []; n = len(p)
        for i in range(n):
            a = p[i]; o.append(a)
            if i == n - 1 and not closed: break
            b = p[(i + 1) % n]; L = math.hypot(b[0] - a[0], b[1] - a[1]) * s.k; m = int(L / step)
            if a[2] and b[2] and m: o += [(a[0] + (b[0] - a[0]) * t / (m + 1), a[1] + (b[1] - a[1]) * t / (m + 1), 0) for t in range(1, m + 1)]
        return [s.pt(x, y) + (c,) for x, y, c in o]
    def d(s, p, closed=True): return curve(s.pts(p, closed), closed)
    def twin(s, seed, amp): t = Place.__new__(Place); t.__dict__.update(s.__dict__); r = random.Random(s.seed + seed); t.w = s.w + [(r.uniform(-1, 1) * .16, r.uniform(-1, 1) * .16, r.uniform(0, 6.3), amp * .5, r.uniform(0, 6.3)) for _ in range(3)]; return t
circle = lambda r, x=0, y=0, n=14, a0=0: [(x + r * math.cos(a0 + i * 2 * math.pi / n), y + r * math.sin(a0 + i * 2 * math.pi / n)) for i in range(n)]
def sym(right): return list(right) + [(-q[0],) + tuple(q[1:]) for q in reversed(right) if abs(q[0]) > .01]
def gold(o, z, P, body, halo=1.0, hi=None, sh=None):
    """Gold leaf shape with the soft red edge of the originals; z: first of its five layers."""
    if halo: o.add(z, fill(HALO, f' stroke="{HALO}" stroke-width="{num(8.4 * halo, 1)}" stroke-linejoin="round"'), P.twin("h", 1.7).d(body)); o.add(z + .1, fill(HRED, f' stroke="{HRED}" stroke-width="{num(4.6 * halo, 1)}" stroke-linejoin="round"'), P.twin("r", .8).d(body))
    o.add(z + .2, fill(GOLD, f' stroke="{GDARK}" stroke-width="1.4"'), P.d(body))
    for q, c in ((hi, GHI), (sh, GSH)):
        for t in q or []: o.add(z + .3, fill(c), P.d(t))
def press(o, z, P, lines, w=1.35, closed=False):
    """Lines pressed into the gold: a dark groove with a light edge."""
    for q in lines: d = P.d(q, closed); o.add(z, line(GLITE, w), curve([(x + .95, y + .95, c) for x, y, c in P.pts(q, closed)], closed)); o.add(z + .01, line(GDARK, w), d)
# ---- cup
def cup(o, z, x, y, k=1.0, stem=167, rot=0, gem=GREEN, seed=0, kx=1.0, amp=1.1):
    """Covered cup: middle of the bowl at (x, y); k = half its width / 100; stem: height of the upper edge of the foot."""
    P = Place(x, y, k, rot, seed, amp, kx=kx); r, F = P.r, stem; j = lambda a: r.uniform(-a, a)
    body = sym([(0, -88.5), (35, -88.5, 1), (60, -66.5), (72, -56, 1), (87, -39), (97, -20), (100.5, -3), (97, 16), (87, 30), (75, 41), (58, 51), (40, 58), (24, 64, 1), (27, 74), (27, 84), (21, 94), (10, 101, 1), (7.8, 112), (7.6, F - 42), (9.5, F - 26), (13, F - 13), (20, F - 4), (32, F + 2), (47, F + 3.5), (64, F, 1), (67, F + 33, 1), (36, F + 56, 1), (0, F + 57)])
    gold(o, z, P, body, 1 if k > .85 else .85, [[(-94, -14), (-97, 0), (-90, 22), (-70, 40), (-44, 52), (-58, 38), (-74, 18), (-80, -6), (-84, -26)], [(-30, -84), (28, -85), (44, -76), (0, -80), (-46, -74)]], [[(90, -26), (97, -2), (88, 26), (64, 45), (34, 57), (56, 38), (74, 16), (81, -8)], [(6, 68), (25, 72), (25, 86), (10, 98)], [(38, F + 22, 1), (63, F + 5, 1), (65, F + 31, 1), (37, F + 48, 1)]])
    cx = [-74 + j(1.5), -46 + j(1.5), -16.5 + j(1.5), 13.5 + j(1.5), 44 + j(1.5), 73 + j(1.5)]; up = lambda t: -10.8 - 10.5 * (t / 76) ** 2; lo = lambda t: 29.5 - 6.5 * (t / 76) ** 2
    s1, s2, arcs = [(-95, -24, 1)], [(95, 7.5, 1)], []
    for i, c in enumerate(cx):
        e = cx[i + 1] if i < 5 else None; b = up(c) + j(.8); s1 += [(c - 11, b - 4.4), (c, b), (c + 11, b - 4.4)] + ([((c + e) / 2, up((c + e) / 2) - 9 + j(1), 1)] if e else []); arcs.append([(c - 9.5, b - 9.5), (c - 7.4, b - 4.6), (c, b - 2.4), (c + 7.4, b - 4.6), (c + 9.5, b - 9.5)])
    s1 += [(95, -24, 1), (62, -11.2), (30, -4.6), (0, -2.6), (-30, -4.6), (-62, -11.2)]
    for i, c in list(enumerate(cx))[::-1]:
        e = cx[i - 1] if i else None; b = lo(c) + j(.8); s2 += [(c + 11, b + 3.4), (c, b), (c - 11, b + 3.4)] + ([((c + e) / 2, lo((c + e) / 2) + 6.4 + j(1), 1)] if e else [])
        arcs.append([(c * .58 + 5.4, 53 - 5 * (c / 76) ** 2), (c * .93 + 10, b + 12), (c + 8.4, b + 5), (c, b + 2.2), (c - 8.4, b + 5), (c * .93 - 10, b + 12), (c * .58 - 5.4, 53 - 5 * (c / 76) ** 2)])
    s2 += [(-95, 7.5, 1), (-62, 14.6), (-30, 19.4), (0, 20.8), (30, 19.4), (62, 14.6)]
    for q in (s1, s2): o.add(z + .4, fill(BLUE, f' stroke="{BDARK}" stroke-width=".9"'), P.d(q))
    for a, b in (((-80, -18.5), (-20, -6.6)), ((14, -6), (66, -13.6))): o.add(z + .41, line(BLITE, 1.3), P.d([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 1.6), b], False))
    band = lambda y0, h, t=97: [(-t, y0 - h), (-t * .55, y0 - h * .32), (0, y0), (t * .55, y0 - h * .32), (t, y0 - h)]; arc = lambda y0, w, h=2.4: [(-w, y0 - h), (0, y0), (w, y0 - h)]
    press(o, z + .5, P, arcs + [band(.4, 19.5), band(3.2, 19), band(15, 15), band(17.8, 15)] + [arc(74.5, 25), arc(77.6, 26), arc(86, 26.5), arc(89, 25)], 1.3 if k > .85 else 1.1)
    hexa = [(-35 + j(1), -79, 1), (34 + j(1), -79.5, 1), (50, -70, 1), (32.5, -53, 1), (-33.5, -52.5, 1), (-51, -69.5, 1)]; o.add(z + .4, fill(gem, f' stroke="{GDARK}" stroke-width="1.5"'), P.d(hexa)); o.add(z + .41, fill("#93b45e"), P.d([(-34, -69), (-12, -73), (20, -72), (36, -69), (12, -66.5), (-14, -67)])); o.add(z + .41, fill(GRDARK), P.d([(-32, -56), (0, -58.5), (31, -56.5), (28, -54.5), (-29, -54)]))
    foot = lambda a, b, c, e: [(-a, F + b, 1), (-c, F + e, 1), (c, F + e, 1), (a, F + b, 1)]
    press(o, z + .5, P, [[(-57, -71, 1), (-37, -48.6, 1), (37, -48.6, 1), (57, -71, 1)], [(-70.5, -56.5, 1), (-38, -31.5, 1), (38, -31.5, 1), (70.5, -56.5, 1)], [(-73, -53.5, 1), (-39, -28, 1), (39, -28, 1), (73, -53.5, 1)], [(-37, -48.6), (-38, -31.5)], [(37, -48.6), (38, -31.5)], [(-54, -70, 1), (-36, -83.5, 1), (35, -84, 1), (54, -71, 1)],
        foot(60, 3, 30, 17.6), foot(63.4, 5.2, 31, 21), foot(65, 29.5, 33, 48), foot(65.8, 33, 34.5, 51.6), [(-30, F + 21), (-27.4, F + 34), (-32, F + 48)], [(30, F + 21), (27.4, F + 34), (32, F + 48)], [(-6, F - 34), (-9, F - 10), (-24, F + 13)], [(6, F - 34), (10, F - 10), (25, F + 13)]], 1.3 if k > .85 else 1.1)
    o.add(z + .6, fill(BLUE, f' stroke="{BDARK}" stroke-width=".9"'), P.d([(1, F - 20, 1), (5.5, F - 2), (17, F + 14.6, 1), (9, F + 12.4), (1.5, F + 8.6), (-6, F + 12.4), (-14.5, F + 14.8, 1), (-3.4, F - 2)])); return body, P
# ---- coin
def coin(o, z, x, y, R, seed=0, turn=None, teeth=26, amp=1.0):
    P = Place(x, y, R / 100, 0, seed, amp, 120); r = P.r; turn = r.uniform(0, 60) if turn is None else turn; ring = "#d4775b"
    o.add(z, fill(ring, f' stroke="{RED}" stroke-width="1.7" fill-rule="evenodd"'), P.d(circle(100)) + P.twin("i", .5).d(circle(82.5)[::-1]))
    for q, c, w in ((94, "#c4593f", 1.6), (91.5, "#e8a888", 3.4), (87, "#c4593f", 1.2)):
        for _ in range(3): a = r.uniform(0, 360); L = r.uniform(70, 150); o.add(z + .1, line(c, w * (.8 + .2 * R / 110)), P.d([pol(q + r.uniform(-1.5, 1.5), a + L * t / 6) for t in range(7)], False))
    t = []
    for i in range(teeth): a = i * 360 / teeth + r.uniform(-1.1, 1.1); h = 180 / teeth; g = r.uniform(-1, 1.4); t += [pol(67.5, a - h * .96, 1), pol(72.8 + g, a - h * .74), pol(76.8 + g, a), pol(72.8 + g, a + h * .74)]
    o.add(z + .2, fill(BLUE, f' stroke="{BDARK}" stroke-width="1"'), P.d(t)); o.add(z + .21, line(BLITE, 1.5), "".join(P.d([pol(72.6, i * 360 / teeth - 3), pol(73.8, i * 360 / teeth + 1.6)], False) for i in range(teeth) if r.random() < .55))
    o.add(z + .3, fill(GOLD, f' stroke="{GDARK}" stroke-width="1.6"'), P.d(circle(57.5))); o.add(z + .31, fill(GHI), P.d([pol(55, 148), pol(55, 185), pol(55, 222), pol(55, 262), pol(55, 290), pol(48, 255), pol(44, 222), pol(47, 185)])); o.add(z + .31, fill(GSH), P.d([pol(55.5, -20), pol(55.5, 10), pol(55.5, 45), pol(55.5, 80), pol(49, 45), pol(50, 10)])); sun(o, z + .4, P, 55, 6, turn); return P
def sun(o, z, P, R, k=6, turn=0, n=5, w=1.15, inner=.34):
    """Pressed sun: bundles of straight rays, wavy flames between them."""
    r, L = P.r, []; step = 360 / k; gap = R * (.082 if k <= 6 else .062)
    for i in range(k):
        a = turn + i * step; co, si = math.cos(rad(a)), math.sin(rad(a))
        for j in range(n): q = (j - (n - 1) / 2) * gap; r1 = math.sqrt(max((R * .97) ** 2 - q * q, 1)) - r.uniform(0, .06) * R; r0 = R * (inner + .06 * abs(j - (n - 1) / 2) + r.uniform(-.03, .03)); L.append([(co * r0 - si * q, si * r0 + co * q), (co * (r0 + r1) / 2 - si * q, si * (r0 + r1) / 2 + co * q), (co * r1 - si * q, si * r1 + co * q)])
        e = lambda s, t: pol(R * s, a + step / 2 + t); L.append([(0, 0), e(.13, -40), e(.27, 14), e(.42, -9), e(.58, 7), e(.72, -4), e(.83, 5), e(.83, 14), e(.74, 14), e(.70, 8)])
    press(o, z, P, L, w)
# ---- staves
def axis(p0, p1):
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); return L, math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])) - 90
HEAD = [(9, 0), (15.5, 7), (17.5, 17), (14.5, 28), (8.5, 35, 1), (9.5, 47), (15, 60), (22, 70, 1), (25.5, 82), (32, 96), (33.5, 108), (29, 120), (24, 128, 1), (21, 142), (13.5, 157), (8.8, 169), (8.6, 178, 1), (13.5, 184), (16, 193), (13.5, 202), (8.5, 208)]
def stave(o, z, p0, p1, w=17, tip=68, k=1.0, seed=0, heads=(1, 1), rodz=None):
    """Baton from tip to tip: blue rod with a gold baluster near each end. w: width of the rod, tip: rod outside the baluster."""
    L, rot = axis(p0, p1); P = Place(p0[0], p0[1], 1, rot, seed, 1.0, 130); h = w / 2; t0, t1 = tip if isinstance(tip, tuple) else (tip, tip); o.add(z if rodz is None else rodz, fill(BLUE, f' stroke="{BDARK}" stroke-width="1.1"'), P.d([(-1.6, 0), (1.6, 0), (h * .62, 14), (h * .92, max(t0, 24)), (h, t0 + 60, 1), (h, L - t1 - 60, 1), (h * .92, L - max(t1, 24)), (h * .62, L - 14), (1.6, L), (-1.6, L), (-h * .62, L - 14), (-h * .92, L - max(t1, 24)), (-h, L - t1 - 60, 1), (-h, t0 + 60, 1), (-h * .92, max(t0, 24)), (-h * .62, 14)]))
    o.add((z if rodz is None else rodz) + .01, line(BLITE, 1.8), P.d([(-h * .4, 26), (-h * .46, L * .25), (-h * .4, L * .5), (-h * .46, L * .75), (-h * .4, L - 26)], False))
    for i, (base, s) in enumerate(((t0, 1), (L - t1, -1))):
        if not heads[i]: continue
        f = lambda q: [(x * k, base + s * y * k) + tuple(c) for x, y, *c in q]; m = [(-x, y) + tuple(c) for x, y, *c in reversed(HEAD)]
        gold(o, z + .1, P, f(HEAD + m), .95, [f([(-14, 10), (-15, 20), (-10, 28), (-8, 18)]), f([(-22, 78), (-30, 98), (-29, 114), (-20, 128), (-14, 146), (-17, 118), (-16, 92)])], [f([(22, 76), (31, 98), (31, 110), (22, 128), (15, 150), (19, 122), (21, 98)])])
        arc = lambda y, w_, b=3: [(-w_, y - b), (0, y), (w_, y - b)]; q = [arc(9, 14.5), arc(12.2, 15.6), arc(24, 15), arc(27, 13.5), arc(49, 9.5), arc(52, 10.5), arc(74, 22), arc(77.5, 23), arc(94, 30), arc(97.5, 31), arc(116, 30), arc(119.5, 28.5), arc(132, 22.5), arc(135, 22), arc(170, 8.4), arc(190, 15.6), arc(193.4, 15.8)]
        r = P.r; q += [[(x, 81 + abs(x) * -.1), (x + 5 + r.uniform(-1, 1), 90 - abs(x) * .1)] for x in range(-20, 17, 6)] + [[(x, 100), (x - 5 + r.uniform(-1, 1), 112)] for x in range(-22, 28, 6)] + [[(x, 138), (x * .55, 158)] for x in (-14, -7, 0, 7, 14)] + [[(-6, 55), (-3, 68), (0, 56), (4, 68), (7, 56)]]
        press(o, z + .6, P, [f(t) for t in q], 1.1)
    return P
def lozenge(o, z, x, y, a=9, b=15, seed=0, col="#ecc98a"):
    P = Place(x, y, 1, 0, f"{seed}{x}{y}", .8, 40); o.add(z, fill(col, f' stroke="#6e3a22" stroke-width="1.7" stroke-linejoin="round"'), P.d([(0, -b, 1), (a, 0, 1), (0, b, 1), (-a, 0, 1)])); o.add(z + .1, fill("#dd9a6a"), P.d([(0, b * .72, 1), (a * .62, 0, 1), (a * .1, b * .1)]))
def sprig(o, z, x, y, a=16, b=19, seed=0):
    """Small green cross of four pointed leaves in a cell of the lattice; a, b: half width and height."""
    P = Place(x, y, 1, 0, f"sp{seed}{x:.0f}{y:.0f}", .7, 30); r = P.r
    for i, (u, v, L, w) in enumerate(((0, -1, b, a), (1, 0, a, b), (0, 1, b, a), (-1, 0, a, b))):
        w = min(a, b) * r.uniform(.3, .38); L *= r.uniform(.94, 1.06); f = lambda s_, t: (u * s_ - v * t, v * s_ + u * t); o.add(z, fill(GREEN if i % 2 else GRDARK), P.d([f(0, -w * .5), f(L * .42, -w), f(L * .72, -w * .62), f(L, 0, ) + (1,), f(L * .72, w * .62), f(L * .42, w), f(0, w * .5)])); o.add(z + .1, fill(GRLITE), P.d([f(L * .25, -w * .2), f(L * .5, -w * .62), f(L * .84, -w * .1), f(L * .5, -w * .1)]))
    o.add(z + .2, fill(GRDARK), P.d(circle(min(a, b) * .24, n=7)))
# ---- flowers
def flower(o, z, x, y, r, blue=True, petals=6, seed=0, green=True, col=None):
    """r: radius of the petals."""
    P = Place(x, y, r / 25, 0, f"fl{seed}{x:.0f}{y:.0f}", .7, 45); q = P.r; t0 = q.uniform(0, 60); st = 360 / petals; base, dark, lite = (BLUE, "#1d2c5c", "#5673b5") if blue else (col or "#c65a41", "#8e3324", "#e39a78"); h = st / 2
    if green:
        for i in range(petals):
            a = t0 + i * st + h + q.uniform(-7, 7); L = q.uniform(33, 39); u = lambda s, t: pol(s, a + math.degrees(math.atan2(t, s))); o.add(z, fill(GREEN if q.random() < .6 else GRDARK), P.d([u(12, -2), u(21, -3.6), u(30, -4.3), u(L, -1.2), u(L, 1.6), u(30, 4.3), u(21, 3.6), u(12, 2)])); o.add(z + .01, fill(GRLITE), P.d([u(20, -.4), u(28, -2.2), u(L - 3, -.4), u(27, 1)]))
    for i in range(petals):
        a = t0 + i * st + q.uniform(-3, 3); g = q.uniform(.94, 1.06); w = min(h, 34) * .98; u = lambda s, t: pol(s * g, a + t * w); o.add(z + .1, fill(base, f' stroke="{dark}" stroke-width=".9"'), P.d([u(6, -1), u(13, -.82), u(20, -.88), u(24.6, -.5), u(25.6, .06), u(24.2, .58), u(19.6, .9), u(13, .8), u(6, 1)])); o.add(z + .2, fill(lite), P.d([u(16, -.5), u(21, -.52), u(22.8, -.08), u(19.6, -.12)])); o.add(z + .21, line(dark, 1.1), P.d([u(8.5, .06), u(12.6, .12), u(16.4, .1)], False))
    o.add(z + .3, fill("#7a3d2a" if blue else GOLD, f' stroke="{"#3c1c18" if blue else GDARK}" stroke-width="1.3"'), P.d(circle(8.2, n=8, a0=q.random()))); o.add(z + .31, fill("#b5694a" if blue else GLITE), P.d([(-4.6, -2), (-1, -5), (3.4, -3.6), (0, -1.4)]))
def rosette(o, z, x, y, r=13, seed=0, col="#c4553c"):
    """The small five-petal flower between the words on a ribbon."""
    P = Place(x, y, r / 13, 0, f"ro{seed}{x:.0f}", .5, 30); a0 = P.r.uniform(0, 72)
    for i in range(5): a = a0 + i * 72; o.add(z, fill(col), P.d([pol(3.4, a - 20), pol(7.5, a - 25), pol(11.8, a - 21), pol(13.4, a), pol(11.8, a + 21), pol(7.5, a + 25), pol(3.4, a + 20)])); o.add(z + .1, line("#8e3324", 1), P.d([pol(5, a + 3), pol(9.4, a)], False))
def frame(o, seed):
    """Red band and the thin green line along the edge of a number card."""
    P = Place(0, 0, 1, 0, f"frame{seed}", .8, 330); box = lambda a: [(a, a, 1), (700 - a, a, 1), (700 - a, 1200 - a, 1), (a, 1200 - a, 1)]
    P.w = [w for w in P.w]; o.add(90, fill(RED, ' fill-rule="evenodd"'), P.d(box(16)) + P.twin("f", .5).d(box(26.5)[::-1])); o.add(90.1, line("#cc6a4c", 2.2), P.d([(21, 40), (20.4, 600), (21.4, 1160)], False) + P.d([(679, 1150), (679.4, 500), (678.6, 60)], False) + P.d([(60, 21), (400, 20.6), (640, 21.4)], False)); g = P.twin("g", .7); o.add(-1, line(GREEN, 3.2), g.d(box(38.5))); o.add(-.9, line(GRLITE, 1.2), P.twin("l", .8).d(box(41.6)))
