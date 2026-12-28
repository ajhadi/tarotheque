"""Number cards of Swords. A sword is given by its pommel and its point; the crossguards of one side join into one long bar."""
from pips import *
from signs import Place, fill, line, gold, press, axis, GOLD, GDARK, GHI, GSH, HRED, BLUE, BDARK, BLITE
from staves import cross, CREAM, BRICK
import ribbons as rb
def grip(P, o, z, g, k, ace=False):
    """Hilt from the pommel (y = 0) down to the crossguard (y = g)."""
    s = (g - 26 * k) / 104; X = lambda q: [(x * k, (y * k if y < 26 else 26 * k + (y - 26) * s)) + tuple(c) for x, y, *c in q]
    r_ = [(0, -1), (7, 1), (17.5, -8, 1), (13.5, 9), (12, 22), (13.5, 40), (16.5, 62), (17, 82), (14.5, 106), (12, 130)] if not ace else [(0, -8, 1), (7, 4), (25, 20, 1), (16, 27), (13, 37), (15.5, 54), (17.5, 76), (17, 98), (14, 118), (13, 130)]
    body = X(r_ + [(-x, y) + tuple(c) for x, y, *c in reversed(r_[1 if r_[0][0] == 0 else 0:])]); o.add(z, fill(HRED, f' stroke="{HRED}" stroke-width="5" stroke-linejoin="round"'), P.d(body)); m = [((x * .84, y * .97 + 3) if y < 26 else (x, y)) + tuple(c) for x, y, *c in r_]; gold(o, z + .1, P, X(m + [(-x, y) + tuple(c) for x, y, *c in reversed(m[1:])]), 0, [X([(-9, 16), (-12, 44), (-14, 74), (-10, 100), (-6, 80), (-7, 44)])], [X([(10, 16), (12, 44), (15, 74), (12, 104), (8, 80), (8, 44)])])
    q = [[(-11.5, 21), (0, 24), (11.5, 21)], [(-11.5, 25), (0, 28), (11.5, 25)]] + [[(-14 + (y > 50) * -1.5, y), (0, y + 11)] for y in range(34, 116, 9)] + [[(14 + (y > 50) * 1.5, y), (1, y + 11)] for y in range(34, 116, 9)] + [[(-8, 6), (0, 14), (8, 6)]]; press(o, z + .6, P, [X(t) for t in q], 1.05)
def bar(P, o, z, c, k=1.0, end=26):
    """Crossguard along the points c, with flared ends."""
    q = sg.sample([tuple(p) for p in c], 10); q = np.float32(q); d = np.hypot(*np.diff(q, axis=0).T); s = np.r_[0, np.cumsum(d)]; L = s[-1]; t = np.linspace(0, L, max(9, int(L / 19))); q = np.stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])], 1); u = np.gradient(q, axis=0); u /= np.hypot(*u.T)[:, None]; n = np.stack([-u[:, 1], u[:, 0]], 1); e = np.minimum(t, L - t)
    def outline(w0, w1, reach, out):
        w = (w0 + (w1 - w0) * np.clip(1 - e / reach, 0, 1) ** 1.7) * k; ex = np.zeros_like(q); ex[0] = -u[0] * out; ex[-1] = u[-1] * out; a, b = q + n * w[:, None] + ex, q - n * w[:, None] + ex; f = lambda v: [(float(x), float(y)) + ((1,) if i in (0, len(v) - 1) else ()) for i, (x, y) in enumerate(v)]; i0, i1 = q[0] + u[0] * 9 * k, q[-1] - u[-1] * 9 * k; return f(a) + [tuple(map(float, i1))] + f(b[::-1]) + [tuple(map(float, i0))]
    red = outline(8.5, end + 6, 72, 8 * k); o.add(z, fill(HRED, f' stroke="{HRED}" stroke-width="3" stroke-linejoin="round"'), P.d(red)); gold(o, z + .1, P, outline(6.6, end - 2, 66, 1), 0)
    m = len(q); lines = [[tuple(map(float, q[i] + n[i] * h)) for i in range(2, m - 2)] for h in (-2.6 * k, 2.2 * k)]
    for i0, sgn in ((0, 1), (m - 1, -1)):
        for j in range(4): p = q[i0] + u[i0] * sgn * (14 + j * 10) * k; w = (end * (1 - (14 + j * 10) / 72) ** 1.5 + 4) * k; lines.append([tuple(map(float, p + n[i0] * w)), tuple(map(float, p + u[i0] * sgn * 3 - n[i0] * w))])
        for j in range(-2, 3): lines.append([tuple(map(float, q[i0] + u[i0] * sgn * 13 * k + n[i0] * j * 7 * k)), tuple(map(float, q[i0] + u[i0] * sgn * 40 * k + n[i0] * j * 2.6 * k))])
    press(o, z + .6, P, lines, 1.05); return red
def sword(c, z, p0, p1, g, at=.785, w=(14.5, 12, 8.5), k=1.0, seed="", ace=False, gz=5.6):
    """g: from the pommel to the crossguard, at: where the gold part of the blade begins (share of the whole length), w: half widths at the guard, there and at the point."""
    o = c.o; L, rot = axis(p0, p1); P = Place(p0[0], p0[1], 1, rot, f"{c.slug}{seed}", 1.0, 130); m = L * at; a, b, e = w; o.add(z, fill(BLUE, f' stroke="{BDARK}" stroke-width="1.3"'), P.d([(-a, g, 1), (a, g, 1), (b, m + 6, 1), (-b, m + 6, 1)])); o.add(z + .01, line(BLITE, 2), P.d([(-a * .5, g + 24), (-(a + b) * .27, (g + m) / 2), (-b * .52, m - 14)], False)); o.add(z + .011, line("#24386f", 2.4), P.d([(a * .55, g + 20), ((a + b) * .3, (g + m) / 2), (b * .56, m - 10)], False))
    gold(o, z + .02, P, [(-b - 1.2, m, 1), (b + 1.2, m, 1), (e + .5, L - 11), (e * .62, L - 3), (0, L), (-e * .62, L - 3), (-e - .5, L - 11)], .62, [[(-b * .8, m + 8), (-b * .25, m + 8), (-e * .2, L - 20), (-e * .75, L - 20)]]); n = int((L - m) / 13); press(o, z + .7, P, [[(-b - .4, m + 4), (b + .4, m + 4)], [(-b - .4, m + 7.4), (b + .4, m + 7.4)]] + [[(-(b + (e - b) * i / n) * .92, m + 12 + i * 12.4), ((b + (e - b) * i / n) * .92, m + 20 + i * 12.4)] for i in range(n - 1)], 1.0)
    grip(P, o, gz, g, k, ace); u = np.subtract(p1, p0) / L; q = lambda s: tuple(np.add(p0, u * s)); c.clear(band([q(4), q(g)], 50 * k), band([q(g), q(m)], 2 * a + 13), band([q(m), q(L)], 2 * b + 13)); return P
SETS = {"ace": dict(v=((351, 58), (344, 1156), 230, 133, 1.42, (22, 13, 10.5), .795), keys=[(122, 630), (337, 632), (593, 581), (368, 498), (327, 778)]),
 "two": dict(a=[((90, 135), (651, 1131))], b=[((633, 110), (70, 1117))], gl=[(108, 313), (172, 279), (261, 245)], gr=[(476, 217), (552, 243), (630, 277)], keys=[(125, 659), (358, 610), (623, 576), (410, 454), (327, 760)]),
 "four": dict(a=[((155, 128), (653, 1033)), ((74, 182), (612, 1106))], b=[((549, 121), (61, 1034)), ((637, 182), (97, 1120))], gl=[(114, 353), (159, 316), (232, 262), (303, 219)], gr=[(404, 222), (464, 258), (538, 330), (586, 370)], keys=[(98, 664), (363, 606), (586, 547), (358, 457), (306, 744)]),
 "five": dict(a=[((167, 121), (638, 1043)), ((86, 182), (622, 1137))], b=[((551, 128), (57, 1081)), ((622, 199), (90, 1131))], gl=[(108, 384), (167, 323), (241, 262), (304, 202)], gr=[(416, 229), (477, 276), (537, 337), (587, 393)], v=((349, 1144), (356, 46), 983, 83, 1.1, (21, 11, 8), .80), keys=[(103, 676), (363, 614), (570, 580), (396, 433), (348, 762)], loz=CREAM),
 "six": dict(a=[((186, 121), (654, 1003)), ((125, 188), (630, 1090)), ((62, 282), (573, 1144))], b=[((518, 121), (54, 1003)), ((583, 199), (92, 1084)), ((627, 269), (118, 1144))], gl=[(89, 471), (152, 404), (213, 330), (266, 256), (320, 175)], gr=[(394, 186), (462, 262), (509, 323), (556, 397), (610, 464)], loz=CREAM),
 "seven": dict(a=[((184, 118), (639, 996)), ((117, 182), (608, 1070)), ((66, 267), (575, 1137))], b=[((521, 101), (52, 990)), ((595, 178), (83, 1077)), ((652, 254), (117, 1137))], gl=[(83, 444), (151, 374), (198, 316), (252, 262), (312, 221)], gr=[(394, 195), (454, 256), (514, 316), (575, 397), (622, 444)], v=((350, 1141), (353, 46), 983, 91, 1.1, (19, 11, 8), .80), loz=BRICK),
 "eight": dict(a=[((205, 87), (655, 935)), ((145, 164), (612, 996)), ((87, 262), (585, 1070)), ((54, 360), (559, 1137))], b=[((498, 78), (48, 916)), ((555, 162), (67, 1010)), ((619, 242), (105, 1081)), ((652, 362), (139, 1121))], gl=[(101, 532), (135, 451), (182, 370), (229, 289), (276, 222), (316, 155)], gr=[(386, 155), (424, 215), (464, 289), (518, 377), (565, 458), (606, 525)], loz=CREAM),
 "nine": dict(a=[((194, 97), (652, 918)), ((143, 188), (631, 996)), ((86, 276), (587, 1070)), ((58, 378), (551, 1115))], b=[((499, 101), (50, 909)), ((551, 188), (63, 993)), ((604, 289), (83, 1104)), ((650, 388), (117, 1148))], gl=[(100, 555), (147, 464), (187, 384), (234, 303), (275, 229), (308, 162)], gr=[(396, 175), (436, 249), (477, 316), (517, 390), (564, 464), (608, 545)], v=((351, 1151), (351, 46), 1000, 89, 1.1, (19, 11, 8), .79), loz=BRICK),
 "ten": dict(a=[((186, 83), (654, 911)), ((156, 168), (634, 993)), ((112, 242), (607, 1050)), ((69, 326), (580, 1106)), ((54, 438), (553, 1141))], b=[((485, 61), (48, 930)), ((536, 135), (61, 1019)), ((590, 231), (92, 1067)), ((626, 303), (118, 1108)), ((652, 408), (148, 1152))], gl=[(85, 579), (125, 498), (166, 424), (206, 343), (246, 262), (280, 195), (320, 141)], gr=[(381, 135), (415, 202), (452, 276), (495, 357), (536, 431), (573, 501), (610, 572)], loz=BRICK)}
def meet(l, g):
    for q in zip(g, g[1:]):
        r = cross(l, q)
        if r and -2 <= r[3] <= math.dist(*q) + 2: return r[2]
    return 150
def make(rank, S):
    @pip(f"{rank}-of-swords")
    def f():
        c = Pip(f"{rank}-of-swords"); c.signs(); o = c.o; a, b = S.get("a", []), S.get("b", []); at = lambda i, n: .80 - .05 * (i / max(1, n - 1) if n > 1 else .3)
        if "v" in S: p0, p1, gy, half, k, w, m = S["v"]; ace = rank == "ace"; g = abs(gy - p0[1]); P = sword(c, 5.0, p0, p1, g, m, w, k, "v", ace, 5.5); x = p0[0] + (p1[0] - p0[0]) * g / math.dist(p0, p1); red = bar(Place(0, 0, 1, 0, rank + "vb", .9, 120), o, 5.8, [(x - half, gy), (x, gy), (x + half, gy)], 1.45 if ace else 1.0, 27); c.clear(cv2.dilate(u8(polygon([p[:2] for p in red])), disk(12)) > 0)
        for q, z, gd, s in ((a, 5.1, S.get("gl"), "a"), (b, 5.3, S.get("gr"), "b")):
            for i, l in enumerate(q): sword(c, z + .03 * i, *l, meet(l, gd), at(i, len(q)), seed=f"{s}{i}", gz=5.5 + .001 * i)
            if q: red = bar(Place(0, 0, 1, 0, rank + s, 1.0, 140), o, 5.9, gd); c.clear(cv2.dilate(u8(polygon([p[:2] for p in red])), disk(12)) > 0)
        c.flowers()
        if "loz" in S and len(a) > 2:
            c.cells(a, b, *((11, 16) if len(a) > 4 else (13, 19)))
        if "loz" in S:
            for i, p in enumerate(a):
                for j, q in enumerate(b):
                    x, y, s, t = cross(p, q)
                    if meet(p, S["gl"]) + 24 < s < math.dist(*p) * at(i, len(a)) - 12 and meet(q, S["gr"]) + 24 < t < math.dist(*q) * at(j, len(b)) - 12: sg.lozenge(o, 5.45, x, y, 10.5, 19, f"{i}{j}", S["loz"])
        if "keys" in S: rb.ribbon(c, rb.A, S["keys"], text=(168, 302, 384, 552))
        return c
for r_, S_ in SETS.items(): make(r_, S_)
@pip("three-of-swords")
def _():
    """Lost card, own design: two crossed swords and an upright one, on the mirrored vines of the Two."""
    from spots import spots
    c = Pip("two-of-swords"); c.lab, c.d = c.lab[:, ::-1].copy(), c.d[:, ::-1].copy(); c.gr, c.ink = c.gr[:, ::-1].copy(), c.ink[:, ::-1].copy(); c.signs(); o = c.o; c.slug = "three-of-swords"
    p0, p1, gy, half, k, w, m = SETS["five"]["v"]; g = abs(gy - p0[1]); sword(c, 5.0, p0, p1, g, m, w, k, "v", False, 5.5); red = bar(Place(0, 0, 1, 0, "threevb", .9, 120), o, 5.8, [(350 - half, gy), (350, gy), (350 + half, gy)], 1.0, 27); c.clear(cv2.dilate(u8(polygon([p[:2] for p in red])), disk(14)) > 0)
    A_, B_, gl, gr = ((78, 128), (636, 1112)), ((622, 128), (64, 1112)), [(92, 306), (160, 270), (250, 238)], [(450, 238), (540, 270), (608, 306)]
    for l, z, gd, s in ((A_, 5.1, gl, "a"), (B_, 5.3, gr, "b")): sword(c, z, *l, meet(l, gd), seed=s, gz=5.5); red = bar(Place(0, 0, 1, 0, "three" + s, 1.0, 140), o, 5.9, gd); c.clear(cv2.dilate(u8(polygon([p[:2] for p in red])), disk(12)) > 0)
    for x, y, r, b in spots("two-of-swords"):
        if not (abs(700 - x - 350) < 60): c.flower(700 - x, y, r, 300 < y < 900)
    rb.ribbon(c, rb.A, [(125, 652), (352, 610), (606, 572), (384, 452), (318, 752)], text=(168, 302, 384, 552)); return c
if __name__ == "__main__": main(sys.argv[1:] or [k for k in PIPS if "swords" in k])
