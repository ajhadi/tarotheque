"""Two of the four lost cards and the back. The Devil is in lucifer.py, the Three of Swords in swords.py. No old picture of these cards exists: they are own designs, made from the forms and figures of the surviving cards."""
from common import *
from things import *
from armour import *
from courts import rider
import scene, fall
card("knight-of-pentacles")(lambda: rider("knight-of-pentacles", True))
FIRE = ("#a62a25", "#dd632d", "#f3c65c")
def flame(c, u, v, h, w, lean=0, cols=FIRE, edge=1.5):
    """Tongue of fire on the foot (u, v); height, width and lean in card units."""
    for i, (k, col) in enumerate(zip((1, .7, .4), cols)):
        P = [(-w * .3 * k, 0), (-w * .5 * k, -h * k * .26), (-w * .26 * k + lean * .15 * k, -h * k * .52), (lean * .5 * k - w * .2 * k, -h * k * .76), (lean * k, -h * k), (lean * .66 * k + w * .06 * k, -h * k * .74), (w * .26 * k + lean * .3 * k, -h * k * .5), (w * .5 * k, -h * k * .24), (w * .3 * k, 0)]; m = fill([at(c, smooth(P), u, v)])
        if not i and edge: c.flat(c.rim(m, edge), INK)
        c.flat(m, col)
def landscape(c, seed=0):
    y = lambda v: float(c.y(v)); r = random.Random(c.slug + str(seed)); P = [(x, y(700) + 26 * math.sin(x / 71 + r.random()) - 34 * math.exp(-((x - 120) / 60) ** 2) - 46 * math.exp(-((x - 590) / 66) ** 2)) for x in range(20, 690, 28)]; scene.hills(c, [P], y(790), scene.DARKHILL); scene.rocks(c, [(x, y(758) + 5 * math.sin(x / 50)) for x in range(20, 690, 40)], y(826)); scene.meadow(c, y(806)); scene.cliff(c, y(908))
@card("the-tower")
def _():
    c = Card("the-hanged-man", None, 8); c.slug = "the-tower"; c.rng = random.Random(5); landscape(c); r = random.Random(8); y = lambda v: float(c.y(v))
    # fire from the sun in the corner
    for col, s in (("#a62a25", "14 58 66 96 90 150 128 178 140 232 176 262 206 330* 170 304 144 288 118 262 104 212 66 186 50 132 6 96"), ("#dd632d", "20 66 62 104 82 154 120 186 134 238 168 270 194 314* 162 294 138 270 114 218 76 184 58 132 16 90"), ("#f3c65c", "28 76 60 114 78 158 114 192 128 242 158 274 178 298* 146 270 124 222 86 180 66 136 26 90")):
        m = c.area(s)
        if col == "#a62a25": c.flat(c.rim(m, 1.6), INK)
        c.flat(m, col)
    rays = [];
    for i in range(26): a = math.radians(-8 + i * 4.6); L = (164, 128)[i % 2] + r.uniform(-8, 8); rays.append(np.float32([(52 + 80 * math.cos(a - .045), 48 + 80 * math.sin(a - .045)), (52 + L * math.cos(a), 48 + L * math.sin(a)), (52 + 80 * math.cos(a + .045), 48 + 80 * math.sin(a + .045))]) * S)
    m = fill(rays); c.flat(c.rim(m, 1.3), INK); c.flat(m, "#c23f2f"); c.flat(fill([np.float32([q[0], q[1], (q[0] + q[2]) / 2]) for q in rays]) & m, "#dc6a4c"); disc(c, float(c.u(52)), (48 - Y0) / KY, 92, 8)
    # tower: a light and a dark side
    A, B, C_, D, E, F_ = (146, 392), (232, 414), (232, 850), (138, 816), (312, 390), (320, 812); q = lambda P, Q, R_, T, s, t: ((P[0] * (1 - s) + Q[0] * s) * (1 - t) + (T[0] * (1 - s) + R_[0] * s) * t, (P[1] * (1 - s) + Q[1] * s) * (1 - t) + (T[1] * (1 - s) + R_[1] * s) * t); L_ = lambda s, t: q(A, B, C_, D, s, t); R2 = lambda s, t: q(B, E, F_, C_, s, t); st = lambda p: " ".join(f"{a:.1f} {b:.1f}" for a, b in p)
    jag = lambda f, n, seed: [f(i / n, (random.Random(seed + i).uniform(-.1, -.03) if i % 2 else random.Random(seed + i).uniform(0, .07))) for i in range(n + 1)]
    for u, h, w, l in ((168, 150, 62, -20), (206, 190, 74, -6), (250, 176, 72, 16), (288, 140, 58, 26), (228, 130, 60, 4)): flame(c, u, 420, h, w, l)
    sides = [c.poly("#cd8d7e", st(jag(L_, 6, 3) + [C_, D]), False, w=1.8), c.poly("#a9665b", st(jag(R2, 6, 40) + [F_, C_]), False, w=1.8)]
    for f, m, dk, lt in ((L_, sides[0], "#9a5a50", "#e2ab9c"), (R2, sides[1], "#77423c", "#c07c70")):
        a, b = [], []
        for i in range(1, 22):
            t = i / 22
            for s0 in np.arange(0, 1, .2):
                if r.random() < .62: a.append(np.float32(c.pts(st([f(s0, t), f(min(s0 + .2, 1), t)]), False, False)))
                if r.random() < .5: s1 = s0 + (.1 if i % 2 else 0); a.append(c.pts(st([f(s1, t), f(s1, t + 1 / 22)]), False, False))
            if r.random() < .6: s1 = r.random() * .8; b.append(c.pts(st([f(s1, t + .012), f(s1 + .18, t + .012)]), False, False))
        c.flat(lines(a, 1.2) & m, dk); c.flat(lines(b, 2.2) & m, lt)
        for t in (.3, .62): k = c.area(st([f(-.04, t), f(1, t), f(1, t + .03), f(-.04, t + .03)] if f is L_ else [f(0, t), f(1.05, t), f(1.05, t + .03), f(0, t + .03)]), False); c.flat(c.rim(k, 1.4), INK); c.flat(k, "#dba394" if f is L_ else "#b8776b")
    c.flat(c.stroke("226 420 214 452 224 474 206 506 212 530", 3, .8) & sides[0], "#3a1a1c"); arch = lambda w, h: [(-w, 0), (-w, -h * .6), (-w * .8, -h * .85), (0, -h * 1.05), (w * .8, -h * .85), (w, -h * .6), (w, 0)]
    for u, v, w, h, sk in ((186, 512, 15, 52, .2), (270, 508, 14, 50, -.24), (188, 652, 15, 52, .24), (274, 646, 14, 50, -.28)):
        p = [(x, z + x * sk) for x, z in arch(w, h)]; m = fill([at(c, [(a * 1.35, b * 1.12 + 4) for a, b in p], u, v)]); c.flat(c.rim(m, 1.4), INK); c.flat(m, "#e2ab9c" if u < 232 else "#b8776b"); m = fill([at(c, p, u, v)]); c.flat(m, "#2a1720")
        if v < 600: flame(c, u, v, 74, 26, 10 if u > 232 else -10, edge=0)
    p = [(x, z + x * .34) for x, z in arch(25, 92)]; m = fill([at(c, [(a * 1.25, b * 1.08 + 2) for a, b in p], 184, 832)]); c.flat(c.rim(m, 1.5), INK); c.flat(m, "#e2ab9c"); m = fill([at(c, p, 184, 832)]); c.flat(m, "#6b3f22"); c.flat(lines([at(c, [(x, -100), (x, 20)], 184, 832) for x in (-12, 0, 12)], 1.6) & m, "#3c2110"); c.flat(lines([at(c, [(-26, z - 9), (26, z + 9)], 184, 832) for z in (-20, -62)], 3) & m, "#c99c47")
    # the top breaks off, with its battlements and its roof
    U, V, K, W_ = 318, 292, .98, 27; g = lambda p: fill([at(c, p, U, V, K, W_)]); under_ = g([(-84, 6), (-66, 26), (-48, 10), (-26, 34), (-4, 14), (20, 38), (44, 12), (64, 28), (84, 6)]); c.flat(c.rim(under_, 1.6), INK); c.flat(under_, "#5d2f2e")
    roof = g([(-58, -84), (58, -84), (4, -206), (-4, -206)]); c.flat(c.rim(roof, 1.7), INK); c.flat(roof, "#2f4088"); c.flat(g([(6, -84), (58, -84), (4, -206), (0, -206)]) & roof, "#1f2c60"); c.flat(lines([at(c, [(x, -84), (0, -206)], U, V, K, W_) for x in (-40, -20, 0, 20, 40)], 1.3) & roof, "#5a72b4"); disc(c, float(c.u(float(c.x(U)) + K * (212 * math.sin(math.radians(W_))))), V - K * 212 * math.cos(math.radians(W_)) / KY, 8, 0)
    wall = g([(-78, -10), (78, -10), (78, -66), (-78, -66)]); mer = fill([at(c, [(x, -64), (x + 22, -64), (x + 22, -92), (x + 11, -84), (x, -92)], U, V, K, W_) for x in (-84, -47, -11, 25, 62)]); c.flat(c.rim(wall | mer, 1.7), INK); c.flat(wall | mer, "#cd8d7e"); c.flat(g([(20, -10), (90, -10), (90, -96), (20, -96)]) & (wall | mer), "#b27267"); c.flat(lines([at(c, [(x0, z), (x0 + 24, z)], U, V, K, W_) for z, xs in ((-24, (-70, -30, 12, 46)), (-38, (-56, -10, 30)), (-52, (-72, -36, 4, 48))) for x0 in xs], 1.3) & wall, "#8a4d45"); ring_ = g([(-90, -12), (90, -12), (84, 8), (-84, 8)]); c.flat(c.rim(ring_, 1.6), INK); c.flat(ring_, "#dba394"); c.flat(lines([at(c, [(x, -12), (x * .96, 8)], U, V, K, W_) for x in range(-75, 90, 15)], 1.4) & ring_, "#8a4d45")
    for u, v, k, a in ((122, 380, 11, 20), (108, 452, 8, 50), (352, 420, 12, 35), (392, 392, 9, 10), (416, 470, 10, 60), (338, 500, 8, 15), (76, 520, 9, 30), (404, 560, 7, 45), (120, 596, 7, 5)): m = fill([at(c, [(-k, -k * .7), (k * .6, -k), (k, k * .5), (-k * .4, k * .9)], u, v, 1.1, a)]); c.flat(c.rim(m, 1.5), INK); c.flat(m, "#c07c70")
    for u, v, h in ((96, 316, 24), (112, 520, 22), (60, 420, 26), (362, 520, 24), (426, 414, 22), (28, 452, 20), (30, 560, 22), (432, 580, 22)): flame(c, u, v, h, h * .5, 0, edge=1.2)
    fall.white(c, (62, 612), .34, 24); fall.blue(c, (394, 604), .36, 158); return c, dict(bottom=y(720))
@card("card-back")
def _():
    """Turned by half a circle it looks the same: suns, rings, crowns and branches of the deck on blue."""
    c = Card("card-back"); al = np.zeros((CH, CW), bool); al[int(Y0 * S):int(Y1 * S), int(X0 * S):int(X1 * S)] = True; c.flat(al, "#24386f"); G1, G2 = "#dcb55f", "#f0d793"; cx, cy = CW / 2, CH / 2; box = lambda a: (lambda q: (q.__setitem__((slice(int((Y0 + a) * S), int((Y1 - a) * S)), slice(int((X0 + a) * S), int((X1 - a) * S))), True), q)[1])(np.zeros((CH, CW), bool)); inn = box(46); st = 92 * S; L = []
    for k in range(-14, 15):
        for d in (-3.4, 3.4): o = k * st + d * S; L += [np.float32([(cx + o - 2000, cy - 2000 * 1.09), (cx + o + 2000, cy + 2000 * 1.09)]), np.float32([(cx + o - 2000, cy + 2000 * 1.09), (cx + o + 2000, cy - 2000 * 1.09)])]
    c.flat(lines(L, 1.3) & inn, "#8f8a63"); uv = lambda x, y: (float(c.u(x / S)), (y / S - Y0) / KY); mid = fill([np.float32([(cx + 178 * S * math.cos(t), cy + 178 * S * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 90)])])
    for i in range(-9, 10):
        for j in range(-15, 16):
            if (i + j) % 2 == 0: continue
            x, z = cx + i * st / 2, cy + j * st / 2 * 1.09
            if not (inn[min(max(int(z), 0), CH - 1), min(max(int(x), 0), CW - 1)]): continue
            u, v = uv(x, z); half = -1 if (z > cy or (abs(z - cy) < 2 and x > cx)) else 1
            if (i % 2) == 0: smallsun(c, u, v, 27, inn & ~mid, 1.6, G1)
            else:
                q = [];
                for a in (-90, 30, 150): a = math.radians(a) * half; q += [np.float32([(x + 10.5 * S * math.cos(a) + rr * S * math.cos(t), z + 10.5 * S * math.sin(a) + rr * S * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 26)]) for rr in (10, 7.4)]
                c.flat(lines(q, 1.5) & inn & ~mid, G1)
    u0, v0 = uv(cx, cy); ribbonring(c, u0, v0, 176, 30, al, 8, 0, ("#a83c4c", "#4a141d", "#cf717b")); disc(c, u0, v0, 143, 8); c.pressed([at(c, [(136 * math.cos(t), 136 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 90)], u0, v0)], al, 1.5); co = fill([at(c, [(44 * math.cos(t), 44 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 60)], u0, v0)]); steel(c, co, 8, 1.7, ("#17244f", "#24386f", "#2f4688", "#3a559c"))
    for rr in (19.5,):
        for a in (0, 120, 240): a = math.radians(a - 90)
    c.flat(lines([at(c, [(r_ * math.cos(t), r_ * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 50)], u0, v0) for r_ in (36, 32)] + [at(c, [(26 * math.cos(a) * f, 26 * math.sin(a) * f) for f in (.25, 1)], u0, v0) for a in np.linspace(0, 2 * np.pi, 17)[:-1]], 1.8) & co, G2)
    for sg in (1, -1):
        X, Z = cx, cy - sg * 330 * S; u, v = uv(X, Z); m = fill([at(c, [(88 * math.cos(t), 88 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 80)], u, v)]); c.gold(m, [], 7, 1.7); c.pressed([at(c, [(81 * math.cos(t), 81 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 80)], u, v)], m, 1.4)
        old = c.pressed; q = [];  c.pressed = lambda P, clip, w=1.5, lite=True: q.extend(P); crownsprig(c, u, v, 1.6, m); c.pressed = old; q = [(p if sg > 0 else np.float32([2 * X, 2 * Z]) - p) for p in q]; q = [p + np.float32([0, sg * 20 * S]) for p in q]; c.pressed(q, m, 1.6)
    band = al & ~box(40); c.gold(band, [], 6, 1.6); m2 = box(40) & ~box(46); c.flat(m2, "#17244f")
    for a in (6, 34): q = [np.float32([(X0 + a, Y0 + a), (X1 - a, Y0 + a), (X1 - a, Y1 - a), (X0 + a, Y1 - a), (X0 + a, Y0 + a)]) * S]; c.pressed(q, band, 1.4)
    q = []
    for x in np.linspace(X0 + 20, X1 - 20, 17): q += [np.float32([(x + 9 * math.cos(t), z + 9 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 16)]) * S for z in (Y0 + 20, Y1 - 20)]
    for z in np.linspace(Y0 + 20, Y1 - 20, 31)[1:-1]: q += [np.float32([(x + 9 * math.cos(t), z + 9 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 16)]) * S for x in (X0 + 20, X1 - 20)]
    c.pressed(q, band, 1.4); return c, dict(back="")
