"""Parts for the Devil: a sculpted face, wavy hair, bat wings, claws, rock and fire. Everything is painted with light from the upper left."""
from common import *
from things import *
from paint import *
NAVY = ("#0a0e1a", "#141f38", "#273f60", "#486586", "#7c96ab", "#b9c8c8"); EYE = ("#8a4a12", "#d9962a", "#f3cf55", "#fbeea6"); BONE = ("#2b1c12", "#6f5535", "#b39a69", "#e3d3a3", "#f6edcf")
def ramp(v, tones): """0..1 -> colour between the tones."""; T = np.stack([lab(t) for t in tones]); q = np.clip(v, 0, 1) * (len(tones) - 1); i = np.clip(np.floor(q).astype(int), 0, len(tones) - 2); f = (q - i)[..., None]; return T[i] * (1 - f) + T[i + 1] * f
def smax(a, b, s): h = np.clip(.5 + .5 * (a - b) / s, 0, 1); return b + (a - b) * h + s * h * (1 - h)
class Local:
    """Drawing place of its own: x, y in own units around (u, v) of the card, k card positions per unit, turned by rot."""
    def __init__(self, a, u, v, k, rot=0): self.a, self.c, self.u, self.v, self.k = a, a.c, u, v, k; t = math.radians(rot); self.cs, self.sn = math.cos(t), math.sin(t); self.px = k * KY * S
    def at(self, p): p = np.float32(p); return np.float32(np.stack([(self.c.x(self.u + self.k * (p[:, 0] * self.cs - p[:, 1] * self.sn))) * S, self.c.y(self.v + self.k * (p[:, 0] * self.sn + p[:, 1] * self.cs)) * S], 1))
    def path(self, s, closed=False): q = nums(s); return self.at(smooth([tuple(t) for t in zip(q[::2], q[1::2])], closed) if True else None)
    def mask(self, s, sharp=False): q = nums(s); p = list(zip(q[::2], q[1::2])); return fill([self.at(p if sharp else smooth(p))])
    def field(self, x0, y0, x1, y1):
        """Window of the canvas and the own coordinates of its pixels."""
        q = self.at([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); a, b = np.floor(q.min(0)).astype(int), np.ceil(q.max(0)).astype(int); z = slice(max(a[1], 0), min(b[1], CH)), slice(max(a[0], 0), min(b[0], CW)); yy, xx = np.mgrid[z].astype(np.float32); u = (self.c.u(xx[0] / S).astype(np.float32)[None] - self.u) / self.k; v = ((yy / S - Y0) / KY - self.v) / self.k; return z, u * self.cs + v * self.sn, -u * self.sn + v * self.cs
def smooth(p, closed=True, n=10):
    """Rounded line through the points."""
    m = len(p); o = []
    for i in range(m if closed else m - 1):
        a, b = np.float32(p[i]), np.float32(p[(i + 1) % m]); a0 = np.float32(p[i - 1]) if closed or i else a; b1 = np.float32(p[(i + 2) % m]) if closed or i + 2 < m else b; L = np.hypot(*(b - a)) + 1e-6; d1, d2 = (b - a0) / 6, (b1 - a) / 6; d1 *= min(1, L / 3 / (np.hypot(*d1) + 1e-6)); d2 *= min(1, L / 3 / (np.hypot(*d2) + 1e-6)); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append((1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * (a + d1) + 3 * t * t * (1 - t) * (b - d2) + t ** 3 * b)
    q = np.vstack(o); return [tuple(t) for t in (q if closed else np.vstack([q, np.float32(p[-1:])]))]
def shine(h, light=(-.52, -.6, .61), amb=.16, hollow=.5, r=9):
    """Light on a height map (heights in pixels): 0..1."""
    gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8; n = 1 / np.sqrt(gx * gx + gy * gy + 1); d = np.clip((-gx * light[0] - gy * light[1] + light[2]) * n, 0, 1); return np.clip(amb + (1 - amb) * d ** 1.15 - hollow * np.clip((G(h, r * S) - h) / (r * S), -.35, 1), 0, 1)
def lock(a, p, w, tones, lit=.5, n=7, thick=2.0, clip=None, root=.5, k=.95):
    """One lock of wavy hair along p (pixels): dark ground, lighter strands that run together at its tip."""
    p = np.float32(p); m = len(p); t = np.linspace(0, 1, m); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; nn = np.stack([-d[:, 1], d[:, 0]], 1); pr = w * S / 2 * (root + (1 - root) * np.sin(np.pi * np.clip(t * .62 + .12, 0, 1))) * (1 - t ** 3.2) ** .8; r = a.r; side = 1 if nn[m // 3] @ np.float32([-.6, -.8]) > 0 else -1; T = [lab(q) for q in tones]; mix = lambda f: T[min(int(np.clip(f, 0, .999) * (len(T) - 1)), len(T) - 2)] * (1 - np.clip(f, 0, .999) * (len(T) - 1) % 1) + T[min(int(np.clip(f, 0, .999) * (len(T) - 1)) + 1, len(T) - 1)] * (np.clip(f, 0, .999) * (len(T) - 1) % 1)
    a.stroke(p, w, w * .1, mix(lit * .5 + .02), .62 * k, clip, tip=.35)
    for j in r.sample(range(n), n):
        o = (j + .5) / n * 2 - 1; f = lit * (.80 + .34 * o * side) + r.uniform(-.13, .11); e = r.randint(int(m * .72), m); b = r.randint(0, max(1, m // 7)); a.stroke((p + nn * (o * .92 * pr)[:, None])[b:e], thick * r.uniform(.75, 1.25), thick * .55, mix(f), k, clip)
def tress(p0, ang, L, wave, r, n=18, curl=0.0):
    """Middle line of a wavy lock: start (pixels), direction in degrees, length in card units."""
    x, y = p0; ph, f = r.uniform(0, 6.3), r.uniform(.36, .62); o = [(x, y)]
    for i in range(n): b = math.radians(ang + wave * math.sin(ph + i * f) + curl * (i / n) ** 2); x += math.cos(b) * L * S / n; y += math.sin(b) * L * S / n; o.append((x, y))
    return np.float32(o)
def coat(a, m, tones, flow, L=80, w=20, step=(17, 22), wave=20, n=8, thick=1.9, clip=None, order=None, base=None, lo=.2, hi=.95, curl=40):
    """Covers a form that is already painted with wavy locks; their light follows the light of the form."""
    r = a.r; s = a.box(m); lum = G((a.a[..., 0] if base is None else base).astype(np.float32), 5 * S)[s]; q = lum[m[s]]; l0, l1 = np.percentile(q, 4), np.percentile(q, 97); pts = []
    for j, y in enumerate(np.arange(s[0].start, s[0].stop, step[1] * S)):
        for x in np.arange(s[1].start + (j % 2) * step[0] * S / 2, s[1].stop, step[0] * S):
            x_, y_ = x + r.uniform(-.4, .4) * step[0] * S, y + r.uniform(-.4, .4) * step[1] * S; i, k = int(min(max(y_, 0), CH - 1)), int(min(max(x_, 0), CW - 1))
            if m[i, k]: pts.append((y_ if order is None else order(x_, y_), x_, y_, lum[i - s[0].start, k - s[1].start]))
    cols = np.nonzero(m[s].any(0))[0]
    for x in np.arange(cols[0] + 3 * S, cols[-1], step[0] * S * .62):                        # short locks along the upper edge
        q_ = np.nonzero(m[s][:, int(x)])[0]
        if len(q_): x_, y_ = x + s[1].start, q_[0] + s[0].start + r.uniform(0, 5) * S; pts.append((y_ if order is None else order(x_, y_), x_, y_, lum[min(q_[0] + int(5 * S), lum.shape[0] - 1), int(x)]))
    for _, x, y, l in sorted(pts, reverse=True): lock(a, tress((x, y), flow(x / S, y / S) + r.uniform(-9, 9), L * r.uniform(.75, 1.2), wave, r, curl=r.uniform(-curl, curl)), w * r.uniform(.8, 1.2), tones, lo + (hi - lo) * float(np.clip((l - l0) / (l1 - l0 + 1e-6), 0, 1)), n, thick, clip)
def face(a, u, v, k, rot=0):
    """Frontal face of the Bologna Lucifer's kind: heavy brows, yellow eyes, broad nose, tusks."""
    L = Local(a, u, v, k, rot); z, x, y = L.field(-72, -92, 72, 130); ax = np.abs(x)
    def E(x0, y0, rx, ry, rz, z0, t=0, mir=True): p = (ax if mir else x) - x0; q = y - y0; c_, s_ = math.cos(math.radians(t)), math.sin(math.radians(t)); e = ((p * c_ + q * s_) / rx) ** 2 + ((-p * s_ + q * c_) / ry) ** 2; return np.where(e < 1, z0 + rz * np.sqrt(np.clip(1 - e, 0, 1)), -60).astype(np.float32)
    dip = lambda x0, y0, sx, sy, d: d * np.exp(-((ax - x0) ** 2 / (2 * sx * sx) + (y - y0) ** 2 / (2 * sy * sy)))
    h = E(0, 10, 61, 88, 54, 0)
    for q, s_ in ((E(27, -14, 27, 10.5, 19, 37, -17), 5), (E(0, 20, 11.5, 38, 26, 46), 6), (E(0, 43, 14, 12, 30, 49), 5), (E(15.5, 46, 10.5, 9.5, 20, 48), 4), (E(39, 27, 17, 12, 20, 31, 24), 7), (E(0, 70, 37, 22, 28, 38), 8), (E(26, 17.5, 15, 5.5, 11, 38, 8), 4), (E(0, 94, 21, 8, 18, 36), 4), (E(0, 112, 25, 20, 24, 14), 8)): h = smax(h, q, s_)
    h -= dip(25, 4, 11, 7, 15) + dip(8.5, 53.5, 4.2, 2.6, 15) + dip(6.5, -20, 1.8, 11, 7) + dip(0, -10, 3, 3, 5) + dip(52, 6, 7, 16, 8)
    for f, d in ((-37, 4.5), (-48, 3.8), (-59, 3)): yy = f + 9 * np.exp(-(ax / 9) ** 2) - 6 * np.exp(-((ax - 27) / 16) ** 2); h -= d * np.exp(-((y - yy) / 1.9) ** 2) * np.clip((50 - ax) / 18, 0, 1)
    sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); nl = 20 + 20 * sm((y - 42) / 42) ** .8; h -= 6.5 * np.exp(-((ax - nl) / 2.6) ** 2) * np.clip((y - 40) / 8, 0, 1) * np.clip((96 - y) / 20, 0, 1)
    h = G(h, 1.9 * S * k) * L.px * .8; t = shine(h, r=12 * k, amb=.24, hollow=.42); t = t + .05 * np.exp(-((x + 4) ** 2 / 90 + (y - 30) ** 2 / 900)); sk = L.mask("0 -78 30 -74 52 -54 61 -20 62 14 56 48 47 82 32 108 0 120 -32 108 -47 82 -56 48 -62 14 -61 -20 -52 -54 -30 -74"); w = G(sk.astype(np.float32), .8)[z][..., None]; a.a[z] += (ramp((t - .16) * .98, NAVY) - a.a[z]) * w; a.m[z] = np.maximum(a.m[z], w[..., 0]); ln = lambda s_, w0, w1, col, k_=1.0, tip=.15, cl=None: a.stroke(L.path(s_), w0 * k, w1 * k, col, k_, cl, tip=tip); D = "#070b14"
    for g in (-1, 1):
        m = lambda s_: " ".join(f"{g * t if i % 2 == 0 else t:.2f}" for i, t in enumerate(nums(s_)))
        ey = L.mask(m("12.5 9.5 17 3.2 24 -1 32 -2.6 39 1.5 36 8.5 29 12.5 20 13")); a.lay(cv2.dilate(u8(ey), disk(int(2.2 * k * S))) > 0, D, .95, 1.2); a.lay(ey, EYE[1], 1, .8); a.lay(L.mask(m("14.5 9.6 18.5 4.6 24 1.2 31 0 36.5 2.6 33 8 27 10.8 20 11.2")) & ey, EYE[2], .95, 1.6); ir = L.mask(" ".join(f"{g * 25.2 - .6 + 5.9 * math.cos(q):.2f} {5.2 + 5.9 * math.sin(q):.2f}" for q in np.linspace(0, 6.283, 13)[:-1])); a.lay(ir & ey, EYE[0], .9, .8); a.lay(cv2.erode(u8(ir), disk(int(1.5 * k * S))).astype(bool) & ey, EYE[1], .9, .8); a.lay(L.mask(" ".join(f"{g * 25.2 - .6 + 3.1 * math.cos(q):.2f} {5.2 + 3.1 * math.sin(q):.2f}" for q in np.linspace(0, 6.283, 11)[:-1])), "#05070c", 1, .5); a.lay(L.mask(" ".join(f"{g * 25.2 - 2.6 + 1.3 * math.cos(q):.2f} {3.0 + 1.3 * math.sin(q):.2f}" for q in np.linspace(0, 6.283, 9)[:-1])), EYE[3], 1, .4)
        ln(m("9.5 11.5 15 3.2 23 -2 32 -4 41 .5"), 4.2, 2.6, D, 1); ln(m("12 11 19 14.6 28 14.4 36 10 40 3"), 2.0, 1.5, D, .85); ln(m("14 20 24 23 36 18.5 43 10"), 1.6, 1.1, D, .6); ln(m("5 -8 7.5 -20 5.5 -34"), 2.4, 1.0, D, .85); ln(m("19 41 27 52 34 66 38 84"), 2.6, 1.4, D, .75); ln(m("22 50 21 55 16 57 11 55"), 2.0, 1.6, D, .9)
        a.lay(L.mask(m("4.5 53 8 50.6 13 52.4 13.5 55 9 57 5 55.6")), D, 1, .8)
    ln("-2 58 0 62 1.5 66", 1.6, 1.2, D, .6)
    mo = L.mask("-29 88 -20 78 -9 74 0 75.6 9 74 20 78 29 88 20 91 10 92 0 91 -10 92 -20 91"); a.lay(mo, "#16060a", 1, .8); a.lay(L.mask("-16 91 -8 85.5 0 87 8 85.5 16 91 0 94") & mo, "#6b1f22", .9, 1)
    for xs, w_, d in ((-21, 4.4, 5), (-16.4, 4.4, 6), (-6.6, 4.6, 5.4), (-2, 4.6, 5.6), (2.6, 4.6, 5.6), (7.2, 4.6, 5.4), (16.6, 4.4, 6), (21, 4.4, 5)): t_ = 75.4 + (abs(xs) / 29) ** 2 * 9; q = L.mask(f"{xs - w_ / 2} {t_ - 1.4} {xs + w_ / 2} {t_ - 1.4} {xs + w_ / 2 - .3} {t_ + d * .7} {xs} {t_ + d} {xs - w_ / 2 + .3} {t_ + d * .7}"); a.lay(q, BONE[3], 1, .6)
    for xs, top, d, w_ in ((-11.6, 74.6, 10.5, 5.4), (11.8, 74.6, 10.5, 5.4)): q = L.mask(f"{xs - w_ / 2} {top} {xs + w_ / 2} {top} {xs + w_ / 3} {top + d * .6} {xs + .4} {top + d} {xs - w_ / 3} {top + d * .5}"); a.lay(cv2.dilate(u8(q), disk(int(.9 * k * S))) > 0, D, .9, .6); a.lay(q, BONE[4], 1, .6)
    ln("-31 89.5 -20 77 -9 72.4 0 74.4 9 72.4 20 77 31 89.5", 2.6, 2.6, D, .95, .3); ln("-25 92 -12 94 0 93 12 94 25 92", 1.8, 1.8, D, .8, .3)
    for g in (-1, 1): q = L.mask(" ".join(f"{g * t if i % 2 == 0 else t:.2f}" for i, t in enumerate(nums("19.5 92 26 91 27.4 82 25.6 72 21.4 81")))); a.lay(cv2.dilate(u8(q), disk(int(1.0 * k * S))) > 0, D, .95, .6); a.lay(q, BONE[3], 1, .6); a.lay(L.mask(" ".join(f"{g * t if i % 2 == 0 else t:.2f}" for i, t in enumerate(nums("20.8 90 23.2 90 25 75.5 22.2 83")))), BONE[4] if g < 0 else BONE[2], .9, .8)
    return L
def ribbon(a, p, r, tones, rings=0, amp=.3, bulge=.22, lift=0.0, no=17, k=1.0, light=(-.52, -.6, .61), fade=None):
    """Round, tapering form along p (pixels); r: radius in card units at its points. rings: ridges as on a horn; fade(s): darker or lighter along the way."""
    p = np.float32(p); m = len(p); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; nn = np.stack([-d[:, 1], d[:, 0]], 1); r = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)) * S; s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = s / s[-1]; o = np.sin(np.linspace(-np.pi / 2, np.pi / 2, no)); oc = (o[1:] + o[:-1]) / 2; q = p[:, None] + nn[:, None] * (o[None, :, None] * r[:, None, None]); l2 = np.float32(light[:2]); V = (nn @ l2)[:, None] * oc[None] + np.sqrt(1 - oc ** 2)[None] * light[2]; V = .1 + .9 * np.clip(V, 0, 1)
    if rings: ph = 2 * np.pi * (s[:, None] * rings - bulge * (1 - oc[None] ** 2) * np.sign(1)); V = V + amp * (np.cos(ph) * (d @ l2)[:, None] * .8 - np.clip(np.cos(ph + 1.2) - .55, 0, 1) * 1.1)
    if fade is not None: V = V + fade(s)[:, None]
    C = ramp(np.clip(V + lift, 0, 1), tones); old = a.a.copy() if k < 1 else None; pt = np.int32(np.round(q * 16))
    for i in range(m - 1):
        for j in range(no - 1): cv2.fillConvexPoly(a.a, np.array([pt[i, j], pt[i, j + 1], pt[i + 1, j + 1], pt[i + 1, j]]), tuple(float(t) for t in C[i, j]), cv2.LINE_8, 4)
    b = np.zeros((CH, CW), np.uint8); cv2.fillPoly(b, [np.vstack([pt[:, 0], pt[::-1, -1]])], 1, cv2.LINE_8, 4); b = b > 0
    if k < 1: a.a[b] = old[b] * (1 - k) + a.a[b] * k
    a.m[b] = 1; return b
HORN = ("#120d0b", "#3a2c22", "#75614a", "#b09b77", "#e2d5b0"); WING = ("#12090e", "#2e1118", "#561c22", "#812f2b", "#b05f45"); CLAW = ("#0d0b0c", "#2c2622", "#6a5c4c", "#b8a98a", "#efe6cb")
def claw(a, p, w, tones=CLAW): p = np.float32(smooth([tuple(t) for t in p], False, 8)); t = np.linspace(0, 1, 7); return ribbon(a, p, w / 2 * (1 - t ** 1.7) + .25, tones, lift=.06, no=11)
def wing(a, joint, tips, root, shoulder, seed=0, sag=.2):
    """Bat wing: skin between the ribs that spread from the joint. tips: ends of the ribs, root: where the skin meets the body (card positions)."""
    c = a.c; P = lambda t: np.float32([float(c.x(t[0])) * S, float(c.y(t[1])) * S]); r = random.Random(f"wing{seed}"); J = P(joint); pts = [P(t) for t in tips] + [P(root), P(shoulder)]; l2 = np.float32([-.52, -.6]); bz = lambda A, C, B, n=26: np.stack([(1 - t) ** 2 * A + 2 * t * (1 - t) * C + t * t * B for t in np.linspace(0, 1, n)]); allm = np.zeros((CH, CW), bool)
    for i in range(len(pts) - 1):
        A, B = pts[i], pts[i + 1]; mid = (A + B) / 2; e = bz(A, mid + (J - mid) * sag * 2, B); m = fill([np.vstack([J[None], e])]); s = a.box(m, 3); yy, xx = np.mgrid[s].astype(np.float32); dx, dy = xx - J[0], yy - J[1]; ta, tb = math.atan2(*(A - J)[::-1]), math.atan2(*(B - J)[::-1]); tb = ta + (tb - ta + math.pi) % (2 * math.pi) - math.pi; th = np.arctan2(dy, dx); th = ta + (th - ta + math.pi) % (2 * math.pi) - math.pi; q = np.clip((th - ta) / (tb - ta), 0, 1); R = np.hypot(dx, dy) / max(np.hypot(*(A - J)), np.hypot(*(B - J))); per = np.float32([-math.sin((ta + tb) / 2), math.cos((ta + tb) / 2)]) * np.sign(tb - ta); f1, f2 = r.uniform(0, 6), r.uniform(5, 8); v = .40 + .52 * np.cos(np.pi * q) * float(per @ l2) + .05 * np.sin(q * f2 * 3.1 + f1 + 2.2 * R) * R - .16 * np.clip(.42 - R, 0, 1) / .42 - .10 * np.clip(R - .8, 0, 1) / .2; col = ramp(v, WING); w = G(m[s].astype(np.float32), .6)[..., None]; a.a[s] += (col - a.a[s]) * w; a.m[s] = np.maximum(a.m[s], w[..., 0]); allm |= m
        for _ in range(9):                                                            # fine creases that run to the edge
            f = r.uniform(.08, .92); E = e[int(f * 25)]; g0 = r.uniform(.25, .6); g1 = r.uniform(.8, .97); M_ = J + (E - J) * (g0 + g1) / 2 + np.float32([-(E - J)[1], (E - J)[0]]) * r.uniform(-.04, .04); ln = bz(J + (E - J) * g0, M_, J + (E - J) * g1, 12); a.stroke(ln, 1.7, 1.0, WING[0], .5, m, tip=0); a.stroke(ln + [2.2 * S * .8, 0], 1.4, .8, WING[4], .28, m, tip=0)
        a.stroke(e, 2.0, 2.0, WING[4], .6, m, tip=.8)
    for i, B in enumerate(pts[:-2]):
        n = np.float32([-(B - J)[1], (B - J)[0]]); n *= np.sign(n @ np.float32([0, -1])) ; p = bz(J, (J + B) / 2 + n * .10, B, 24); ribbon(a, p, [5.2, 4.2, 3.4, 2.6, 1.2], WING, lift=.10); u = (B - J) / np.hypot(*(B - J)); claw(a, [B - u * 4 * S, B + u * 5 * S, B + u * 11 * S + np.float32([0, 4 * S])], 5)
    p = np.float32(smooth([tuple(t) for t in (P(shoulder), P(shoulder) * .62 + J * .38 + np.float32([np.sign(J[0] - P(shoulder)[0]) * -20 * S, -4 * S]), P(shoulder) * .28 + J * .72 + np.float32([np.sign(J[0] - P(shoulder)[0]) * -13 * S, -10 * S]), J)], False, 12)); ribbon(a, p, [17, 13, 10.5, 9, 9.5], WING, lift=.08); g = np.sign(J[0] - P(shoulder)[0]); claw(a, [J + [0, 2 * S], J + [g * 3 * S, -16 * S], J + [g * -3 * S, -34 * S], J + [g * -14 * S, -46 * S]], 13); return allm
def hornpair(a, L, pts, w=(19, 17, 13.5, 9, 1.2), rings=15, vary=1.0):
    for g, dy in ((-1, 0), (1, 1.5)):
        p = np.float32(smooth([(g * x, y + dy) for x, y in pts], False, 22)); ribbon(a, L.at(p), np.float32(w) * L.k * vary, HORN, rings=rings, amp=.26, fade=lambda s: -.34 * np.clip((s - .62) / .38, 0, 1), lift=.04)
def head(a, u, v, k, rot=0, seed=0, horns=True):
    c = a.c; r = a.r; L = Local(a, u, v, k, rot); deg = lambda x, y: math.degrees(math.atan2(y, x))
    if horns: hornpair(a, L, [(30, -58), (52, -78), (84, -92), (112, -118), (116, -154), (98, -184)])
    for g in (-1, 1):                                                               # ears
        q = lambda s_: " ".join(f"{g * t if i % 2 == 0 else t}" for i, t in enumerate(nums(s_))); m = L.mask(q("52 -8 66 -26 88 -38 112 -44 104 -24 92 -4 74 12 58 16")); a.form(m, NAVY[:5], 8); a.lay(L.mask(q("62 -4 74 -20 92 -31 104 -36 96 -20 84 -5 70 6")), "#7a2a2c", .95, 1.5); a.lines((), 1, 1, NAVY[0]); [a.stroke(L.path(q(s_)), 2.0 * k, 1.0 * k, "#3a1016", .7) for s_ in ("66 2 80 -14 98 -30", "72 4 84 -8 94 -20")]
    dirs = [(t, r.uniform(-7, 7)) for t in np.linspace(-172, -8, 15)]                      # mane: from the crown over the sides to the shoulders
    for ring, (rad, Ln) in enumerate(((60, 74), (52, 62), (44, 50))):
        for t, j in dirs: b = math.radians(t + j); x, y = math.cos(b) * rad, math.sin(b) * rad * 1.3 + 2; out = deg(x, y * .55 - 12); lock(a, tress(L.at([(x * .86, y * .86)])[0], out + rot, Ln * k * 1.1 * r.uniform(.85, 1.2), 24, r, curl=(50 if x > 0 else -50)), 15 * k * 1.2, NAVY, .74 if x < 5 else .46, 7, 1.8 * k + .5)
    for g in (-1, 1):
        for y0, x0, an, Ln in ((-34, 58, 62, 84), (-14, 60, 72, 92), (8, 60, 78, 98), (30, 58, 82, 98), (52, 54, 86, 92), (74, 48, 90, 88), (94, 38, 92, 80)):
            for q in range(2): lock(a, tress(L.at([(g * (x0 - 8 * q + r.uniform(-4, 4)), y0 + r.uniform(-7, 7))])[0], (an if g > 0 else 180 - an) + rot, Ln * k * 1.15 * r.uniform(.85, 1.15), 26, r, curl=g * r.uniform(-60, 20)), 16 * k * 1.2, NAVY, .66 if g < 0 else .4, 7, 1.8 * k + .5)
    face(a, u, v, k, rot)
    lk = lambda x, y, an, Ln, w, lit, cu=0, n=6: lock(a, tress(L.at([(x, y)])[0], an + rot, Ln * k * 1.2, 18, r, curl=cu), w * k * 1.2, NAVY, lit, n, 1.5 * k + .5, root=.75)
    for g in (-1, 1):
        G_ = lambda an: an if g > 0 else 180 - an; li = .8 if g < 0 else .55
        for x, y, an, Ln in ((60, 30, 86, 62), (62, 8, 80, 64), (62, -12, 76, 60), (60, -30, 72, 54), (54, -46, 66, 50), (46, -58, 54, 52), (35, -69, 40, 56), (22, -78, 27, 58), (10, -83, 18, 60), (2, -80, 30, 44)): lk(g * x, y, G_(an + r.uniform(-8, 8)), Ln * r.uniform(.85, 1.2), 12, li * .8, g * r.uniform(-10, 40), 7)
        for x, y, an, Ln in ((10, -9, -16, 17), (16, -12, -20, 20), (23, -15, -24, 22), (30, -18, -28, 23), (37, -20, -34, 22), (43, -20, -42, 19)): lk(g * x, y, G_(an), Ln, 7.5, li + .16, -g * 34, 5)          # brows
        for x, y, an, Ln in ((52, 58, 100, 60), (47, 76, 104, 62), (40, 90, 106, 66), (32, 97, 104, 70), (22, 99, 98, 74), (11, 101, 93, 76)): lk(g * x, y, G_(an), Ln, 13, li, g * 24)               # beard
        for x, y, an, Ln in ((6, 63, 24, 30), (12, 64, 30, 36), (19, 64, 40, 42), (26, 65, 52, 46)): lk(g * x, y, G_(an), Ln, 8, li + .08, g * 46, 5)          # moustache
    lk(0, 100, 92, 84, 15, .72, 10); return L
def mound(a, outline, balls=(), tones=NAVY, depth=26, soft=2.2, lift=0.0, gain=1.0):
    """Body part: swollen outline with round muscles on it. balls: (u, v, half width, half height, height, turn), all in card positions."""
    c = a.c; m = c.area(outline) if isinstance(outline, str) else outline; s = a.box(m, 6); q = u8(m[s]); d = cv2.distanceTransform(cv2.copyMakeBorder(q, 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1] / (S * KY); t = np.clip(d / depth, 0, 1); h = (np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * depth).astype(np.float32); yy, xx = np.mgrid[s].astype(np.float32); u = c.u(xx[0] / S).astype(np.float32)[None]; v = (yy / S - Y0) / KY
    for b in balls: bu, bv, ru, rv, rh = b[:5]; an = math.radians(b[5] if len(b) > 5 else 0); p, w = u - bu, v - bv; e = ((p * math.cos(an) + w * math.sin(an)) / ru) ** 2 + ((-p * math.sin(an) + w * math.cos(an)) / rv) ** 2; h = h + rh * np.clip(1 - e, 0, 1) ** .75
    h = G(h, soft * S) * S * KY; col = ramp(np.clip((shine(h, r=14, amb=.2, hollow=.45) - .12) * gain + lift, 0, 1), tones); w = G(q.astype(np.float32), .7)[..., None]; a.a[s] += (col - a.a[s]) * w; a.m[s] = np.maximum(a.m[s], w[..., 0]); return m
def plates(a, rows, tones=("#241a10", "#5e4a22", "#96803a", "#c4ac58", "#e4d38e")):
    """Horny belly plates, each over the next one. rows: (middle u, top v, half width, height)."""
    for u, v, w, h in rows[::-1]:
        L = Local(a, u, v, 1); o = f"{-w} 0 {w} 0 {w * 1.02} {h * .62} {w * .62} {h * .84} {w * .22} {h * .98} 0 {h * 1.34} {-w * .22} {h * .98} {-w * .62} {h * .84} {-w * 1.02} {h * .62}"; m = L.mask(o); a.lay(cv2.dilate(u8(m), disk(5)) > 0, "#0a0c12", .95, 1.2); z, x, y = L.field(-w * 1.1, -2, w * 1.1, h * 1.4); t = np.clip(y / (h * 1.2), 0, 1); q = .18 + .62 * t ** .8 - .30 * (x / w) * .8 - .22 * (np.abs(x) / w) ** 3 - .35 * np.clip((t - .86) / .14, 0, 1); k = G(m.astype(np.float32), .7)[z][..., None]; a.a[z] += (ramp(q, tones) - a.a[z]) * k
        for x_ in np.linspace(-.8, .8, 9): a.stroke(L.at([(x_ * w, h * .3), (x_ * w * .97, h * .55), (x_ * w * .9, h * (.8 + .18 * (1 - abs(x_))))]), 1.5, .8, tones[0], .35, m, tip=0)
def paw(a, u, v, k, flip=False, tones=NAVY, lit=.5):
    """Beast's foot from the front: four toes with long claws."""
    g = -1 if flip else 1; L = Local(a, u, v, k); T = [(-27, 2, -42, 24, 11), (27, 0, 41, 20, 11), (-9.5, 5, -15, 33, 12.5), (10, 5, 14, 32, 12.5)]
    mound(a, L.mask(" ".join(f"{g * t if i % 2 == 0 else t}" for i, t in enumerate(nums("-22 -40 22 -40 35 -12 35 10 12 18 -12 18 -35 10 -35 -12")))), (), tones, 26, lift=lit - .56)
    for x0, y0, x1, y1, w in T:
        d = np.float32([x1 - x0, y1 - y0]); n = d / np.hypot(*d); e = np.float32([x1, y1]); claw(a, L.at([(g * p[0], p[1]) for p in (e - n * 5, e + n * 4 + [0, 1], e + n * 12 + [0, 5], e + n * 16 + [0, 13])]), 9.5 * k * KY); p = np.float32(smooth([(g * x0, y0 - 16), (g * (x0 + x1) / 2, (y0 + y1) / 2 - 7), (g * x1, y1)], False, 8)); ribbon(a, L.at(np.vstack([p, p[-1:] + [g * n[0] * 4, n[1] * 4]])), np.float32([w * .8, w, w * .92, w * 1.04, w * .35]) * k, tones, lift=lit - .5)
        for f in (.45, .62): q = np.float32([x0, y0 - 6]) + d * f; a.stroke(L.at([(g * (q[0] - w * .6), q[1] - 1), (g * q[0], q[1] + 2.4), (g * (q[0] + w * .6), q[1] - 1)]), 1.7, 1.7, tones[0], .7, tip=.2)
def grip(a, u, v, k, rot=0, flip=False, tones=NAVY, lit=.5, shaft=None):
    """Fist round an upright shaft: four fingers in front, long claws."""
    g = -1 if flip else 1; L = Local(a, u, v, k, rot); mound(a, L.mask(" ".join(f"{g * t if i % 2 == 0 else t}" for i, t in enumerate(nums("-26 -20 -8 -29 10 -27 18 -14 18 16 8 28 -10 28 -27 18 -32 0")))), (), tones, 16, lift=lit - .5); hb = L.mask(" ".join(f"{g * t if i % 2 == 0 else t}" for i, t in enumerate(nums("-26 -20 -14 -27 -8 -14 -8 14 -12 26 -27 18 -32 0")))); coat(a, hb, tones, lambda x, y_: 90 - g * 38, L=22, w=8, step=(8, 9), n=5, thick=1.6, lo=lit - .22, hi=lit + .24)
    for i, (y0, ln, w) in enumerate(((-20, 19, 8.0), (-6.5, 22, 8.4), (7.2, 21, 8.2), (20, 17, 7.2))):
        claw(a, L.at([(g * (ln - 5), y0 + 2), (g * (ln + 4), y0 + 2.5), (g * (ln + 9), y0 + 6), (g * (ln + 10), y0 + 13)]), 7.5 * k * KY); p = np.float32(smooth([(g * -20, y0 - 1), (g * -4, y0 - 2.6), (g * ln, y0 + 1.5)], False, 8)); ribbon(a, L.at(p), np.float32([w * .8, w, w * .94, w * .96, w * .5]) * k, tones, lift=lit - .5); a.stroke(L.at([(g * -6, y0 - w * .8), (g * -3.4, y0), (g * -6, y0 + w * .7)]), 1.6, 1.4, tones[0], .65, tip=.2)
STONE = ("#1a1512", "#382e28", "#5a4b41", "#7c6a5b", "#a08c77")
FIRE = ("#4c0f12", "#96201b", "#cf4420", "#ec8a2e", "#f9d169", "#fdf0b8")
def fire(a, pts, w, seed=0, hot=.0, k=1.0):
    """Tongue of fire along card positions from its foot to its tip: hot at the foot and in the middle, dark red at the edge and the tip."""
    c = a.c; q = nums(pts) if isinstance(pts, str) else list(pts); p = np.float32([(float(c.x(u)) * S, float(c.y(v)) * S) for u, v in smooth([tuple(t) for t in zip(q[::2], q[1::2])], False, 12)]); n = len(p); t = np.linspace(0, 1, n); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; nn = np.stack([-d[:, 1], d[:, 0]], 1); pr = w * S / 2 * (.72 + .5 * np.sin(np.pi * np.clip(t * 1.25, 0, 1)) ** 1.2) * (1 - t ** 2.1) ** .9 + .4; r = random.Random(f"fire{seed}{q[0]}{q[1]}"); no = 13; o = np.linspace(-1, 1, no); oc = (o[1:] + o[:-1]) / 2; Q = np.int32(np.round((p[:, None] + nn[:, None] * (o[None, :, None] * pr[:, None, None])) * 16)); v = 1.02 + hot - .80 * np.abs(oc[None] + .12 * np.sin(t * 7)[:, None]) ** 1.5 - .62 * t[:, None] ** 1.15; C = ramp(np.clip(v, 0, 1), FIRE)
    for i in range(n - 1):
        for j in range(no - 1): cv2.fillConvexPoly(a.a, np.array([Q[i, j], Q[i, j + 1], Q[i + 1, j + 1], Q[i + 1, j]]), tuple(float(z) for z in C[i, j]), cv2.LINE_8, 4)
    b = np.zeros((CH, CW), np.uint8); cv2.fillPoly(b, [np.vstack([Q[:, 0], Q[::-1, -1]])], 1, cv2.LINE_8, 4); b = b > 0; a.m[b] = 1
    for _ in range(max(2, int(w / 9))): o_ = r.uniform(-.6, .6); i0, i1 = r.randint(0, n // 4), r.randint(n // 2, int(n * .86)); a.stroke((p + nn * (pr * o_)[:, None])[i0:i1], 2.6, .8, FIRE[r.choice((2, 2, 4))], .38, b, tip=0)
    return b
IRON = ("#0d0f14", "#2c323c", "#5a6470", "#98a4ab", "#d9e0dc")
def chain(a, pts, w=11, tones=IRON):
    """Iron chain along card positions: links seen from the front and from the side by turns."""
    c = a.c; q = nums(pts); p = np.float32([(float(c.x(u)) * S, float(c.y(v)) * S) for u, v in smooth([tuple(t) for t in zip(q[::2], q[1::2])], False, 30)]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; st = w * .98 * S; n = int(s[-1] / st)
    for j in list(range(1, n, 2)) + list(range(0, n, 2)):
        z = (j + .5) * st; m = np.float32([np.interp(z, s, p[:, 0]), np.interp(z, s, p[:, 1])]); e = np.float32([np.interp(z + 6, s, p[:, 0]), np.interp(z + 6, s, p[:, 1])]) - m; e /= np.hypot(*e) + 1e-6; f = np.float32([-e[1], e[0]])
        if j % 2: a.stroke(np.float32([m - e * w * .82 * S, m, m + e * w * .82 * S]), w * .52, w * .52, "#07080b", 1, tip=.7); ribbon(a, np.linspace(m - e * w * .72 * S, m + e * w * .72 * S, 9), [w * .12, w * .17, w * .17, w * .12], tones, lift=.1, no=9)
        else: t = np.linspace(0, 2 * np.pi, 23); o = m + e * (np.cos(t) * w * .80 * S)[:, None] + f * (np.sin(t) * w * .46 * S)[:, None]; a.stroke(o, w * .42, w * .42, "#07080b", 1, tip=1); ribbon(a, o, w * .13, tones, lift=.1, no=9)
def crag(a, m, seed=0, size=64, tones=STONE, lift=0.0, step=.9, light=(-.5, -.72, .48)):
    """Rock of flat faces: every block is bounded by slanting planes, lower blocks stand in front of the upper ones."""
    r = np.random.default_rng(seed); s = a.box(m, 2); f = 2; yy, xx = np.mgrid[s].astype(np.float32); X_, Y_ = xx[::f, ::f] / S, yy[::f, ::f] / S; h = np.full(X_.shape, -1e4, np.float32); x0, x1, y0, y1 = X_.min(), X_.max(), Y_.min(), Y_.max(); nz = [cv2.resize(r.normal(0, 1, (max(3, int((y1 - y0) / q)), max(3, int((x1 - x0) / q)))).astype(np.float32), (X_.shape[1], X_.shape[0]), interpolation=cv2.INTER_CUBIC) for q in (26, 9)]
    for v in np.arange(y0 - size * .3, y1 + size, size * .62):
        for u in np.arange(x0 - size * .5 + r.uniform(0, size), x1 + size, size * 1.12):
            cx, cy, R, el = u + r.uniform(-.3, .3) * size, v + r.uniform(-.25, .25) * size, size * r.uniform(.75, 1.25), r.uniform(.72, 1.0); n = r.integers(6, 9); t = np.sort(np.linspace(0, 2 * np.pi, n, endpoint=False) + r.uniform(-.3, .3, n)); W_ = int(R * 1.7 * S / f); j0, i0 = int((cx - x0) * S / f), int((cy - y0) * S / f); zz = slice(max(i0 - W_, 0), max(i0 + W_, 0)), slice(max(j0 - W_, 0), max(j0 + W_, 0)); dx, dy = X_[zz] - cx, (Y_[zz] - cy) / el
            if not dx.size: continue
            q = np.max(np.stack([(dx * math.cos(b) + dy * math.sin(b)) * k_ for b, k_ in zip(t, r.uniform(.8, 1.35, n))]), 0); top = dx * r.uniform(-.25, .25) - dy * r.uniform(.05, .45); h[zz] = np.maximum(h[zz], (cy - y0) * step + np.minimum(R * .34 + top * .5, R * .92 - q * 1.25))
    h = (np.maximum(h, -40) + nz[0] * .9 + nz[1] * .3).astype(np.float32); g = G(h, .55 * S / f); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) / 8 * S / f, cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) / 8 * S / f; n = 1 / np.sqrt(gx * gx + gy * gy + 1); v = .1 + .9 * np.clip((-gx * light[0] - gy * light[1] + light[2]) * n, 0, 1); lo = G(h, 4 * S / f) - h; v = v - .5 * np.clip(lo / 7, 0, 1) + .22 * np.clip(-lo / 6, 0, 1); lp = G(h, 1.6 * S / f) - G(h, .5 * S / f); v = G(v.astype(np.float32), .5 * S / f) - .30 * np.clip(lp / 1.3 - .25, 0, 1) + .16 * np.clip(-lp / 1.2 - .3, 0, 1); v = cv2.resize(v.astype(np.float32), (xx.shape[1], xx.shape[0]), interpolation=cv2.INTER_LINEAR); w = G(m[s].astype(np.float32), .7)[..., None]; a.a[s] += (ramp(v * .92 + lift, tones) - a.a[s]) * w; a.m[s] = np.maximum(a.m[s], w[..., 0]); return m
def lawn(a, y0, seed=5, clear=(), tall=1.0):
    """Meadow in front of everything: its blades stand up over what is behind it."""
    c = a.c; r = random.Random(f"{c.slug}lawn{seed}"); pts = [(x, y0 + r.uniform(-5, 5)) for x in range(X0, X1 + 1, 31)]; scene.meadow(c, y0, seed=seed, line=pts, tufts=1.5); q = {k: [] for k in ("dark", "deep", "base", "light")}
    for x in np.arange(X0 + 2, X1 - 2, 2.6): y = np.interp(x, [p[0] for p in pts], [p[1] for p in pts]); k = r.choice(("dark", "deep", "base", "base", "light")); q[k].append(scene.blade(x, y + 5, -90 + r.uniform(-24, 24), r.uniform(9, 23) * tall, r.uniform(2.6, 4.2), r.uniform(-3, 3)))
    for k in ("deep", "dark", "base", "light"): scene.put(c, q[k], scene.G1[k])
