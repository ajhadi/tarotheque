"""Puts one painted card together: gold ground and frame as vectors, everything else composed as a colour map and traced.
All positions in cards.py are picture coordinates of the straightened scan (446 x 946)."""
import cv2, numpy as np, math, os, re, sys, time, random
SHARED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tarot-svg"); sys.path.insert(1, SHARED); import card2svg
import pen, ground
W, H, M = 446, 946, 12; S = 2.5; CW, CH = int(700 * S), int(1200 * S); KY = 1134 / 946; X0, X1, Y0, Y1 = 33, 667, 33, 1167
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); u8 = lambda x: x.astype(np.uint8); disk = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5)); nums = lambda s: [float(t) for t in s.replace(",", " ").split()]
INK = "#2a1a10"; GOLD = dict(dark="#7a4d17", shade="#ab7d30", mid="#c99c47", light="#dcb663", lite="#f0d793")
class Card:
    def __init__(self, slug, xmap=None, fold=3):
        """xmap: pairs (picture u -> card x). Default: centred, 3 % wider than high."""
        self.slug = slug; self.edge = fold; self.rng = random.Random(slug); k = xmap or [(0, 350 - 223 * KY * 1.03), (446, 350 + 223 * KY * 1.03)]; self.ku, self.kx = np.array([p[0] for p in k], float), np.array([p[1] for p in k], float)
        self.colors = []; self.fixed = np.full((CH, CW), -1, np.int16); self.paint = np.zeros((CH, CW), bool); self.vec = []; self.over = []; self.img = None; self.src = None
        self.zones = np.zeros((CH, CW), bool); self.sharp = None
        if os.path.exists(f"big/{slug}.png"): self.img = self.load(slug); self.sharp = self.load(slug, "fine")
    # ---- places
    def x(self, u):
        u = np.asarray(u, float); a, b = self.ku, self.kx; s0, s1 = (b[1] - b[0]) / (a[1] - a[0]), (b[-1] - b[-2]) / (a[-1] - a[-2]); r = np.interp(u, a, b); return np.where(u < a[0], b[0] + (u - a[0]) * s0, np.where(u > a[-1], b[-1] + (u - a[-1]) * s1, r))
    def y(self, v): return Y0 + np.asarray(v, float) * KY
    def u(self, x):
        x = np.asarray(x, float); a, b = (self.ku, self.kx) if self.kx[0] < self.kx[-1] else (self.ku[::-1], self.kx[::-1]); s0, s1 = (b[1] - b[0]) / (a[1] - a[0]), (b[-1] - b[-2]) / (a[-1] - a[-2]); r = np.interp(x, b, a); return np.where(x < b[0], a[0] + (x - b[0]) / s0, np.where(x > b[-1], a[-1] + (x - b[-1]) / s1, r))
    def uv(self, s):
        """The same outline, given in card units."""
        q = np.array(s.split(), float).reshape(-1, 2); return " ".join(f"{u:.1f} {v:.1f}" for u, v in zip(self.u(q[:, 0]), (q[:, 1] - Y0) / KY))
    def load(self, slug, kind="big"):
        b = cv2.imread(f"{kind}/{slug}.png"); b = cv2.resize(b, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); xs, ys = (np.arange(CW) + .5) / S, (np.arange(CH) + .5) / S
        e = self.edge; fold = lambda t, hi: np.where(t < e, 2 * e - t, np.where(t > hi - e, 2 * (hi - e) - t, t)); mu = ((fold(self.u(xs), W) + M) * 2 - .5).astype(np.float32); mv = (fold((ys - Y0) / KY, H) + M) * 2 - .5; mx, my = np.meshgrid(mu, mv.astype(np.float32)); self.mx, self.my = mx, my
        return cv2.remap(b, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    def auto(self):
        m = cv2.imread(f"mask/{self.slug}.png", 0).astype(np.float32); xs, ys = (np.arange(CW) + .5) / S, (np.arange(CH) + .5) / S; mx, my = np.meshgrid(((self.u(xs) + M) * 2 - .5).astype(np.float32), (((ys - Y0) / KY + M) * 2 - .5).astype(np.float32)); m[: 2 * M + 1] = m[-2 * M - 1:] = 0; m[:, : 2 * M + 1] = m[:, -2 * M - 1:] = 0; return G(cv2.remap(m, mx, my, cv2.INTER_LINEAR), 1.6) > 127
    def pts(self, s, smooth=True, closed=True):
        """'u v u v ...' in picture coordinates -> pixel positions. A trailing * makes a sharp corner."""
        q = s if not isinstance(s, str) else None
        if q is None:
            t = s.replace(",", " ").split(); q = [(float(t[i]), float(t[i + 1].rstrip("*")), t[i + 1].endswith("*")) for i in range(0, len(t), 2)]
        p = [(float(self.x(a[0])), float(self.y(a[1])), len(a) > 2 and a[2]) for a in q]; n = len(p); out = []
        if not smooth: return np.float32([a[:2] for a in p]) * S
        for i in range(n if closed else n - 1):
            a, b = p[i], p[(i + 1) % n]; a0 = p[i - 1] if closed or i else a; b1 = p[(i + 2) % n] if closed or i + 2 < n else b
            d1 = (0, 0) if a[2] else ((b[0] - a0[0]) / 6, (b[1] - a0[1]) / 6); d2 = (0, 0) if b[2] else ((b1[0] - a[0]) / 6, (b1[1] - a[1]) / 6); L = math.hypot(b[0] - a[0], b[1] - a[1]); m1 = min(1, L / 3 / (math.hypot(*d1) + 1e-6)) ; m2 = min(1, L / 3 / (math.hypot(*d2) + 1e-6))
            for j in range(10): t = j / 10; c = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3; out.append(tuple(a[k] * c[0] + (a[k] + d1[k] * m1) * c[1] + (b[k] - d2[k] * m2) * c[2] + b[k] * c[3] for k in (0, 1)))
        if not closed: out.append(p[-1][:2])
        return np.float32(out) * S
    def area(self, s, smooth=True):
        a = np.zeros((CH, CW), np.uint8); cv2.fillPoly(a, [np.int32(np.round(self.pts(s, smooth) * 16))], 1, shift=4); return a > 0
    def stroke(self, s, w, w1=None, smooth=True, closed=False):
        """Mask of a line, width in card units; w1: width at the far end (a pointed brush stroke)."""
        p = self.pts(s, smooth, closed); a = np.zeros((CH, CW), np.uint8); p = np.vstack([p, p[:1]]) if closed else p
        if w1 is None: cv2.polylines(a, [np.int32(np.round(p * 16))], False, 1, max(1, round(w * S)), cv2.LINE_8, 4); return a > 0
        n = len(p); d = np.gradient(p, axis=0); L = np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6; nn = np.stack([-d[:, 1], d[:, 0]], 1) / L; t = np.linspace(0, 1, n)[:, None]; r = (w + (w1 - w) * t) * S / 2; cv2.fillPoly(a, [np.int32(np.round(np.vstack([p + nn * r, (p - nn * r)[::-1]]) * 16))], 1, shift=4); return a > 0
    # ---- colours
    def col(self, c):
        if c not in self.colors: self.colors.append(c)
        return self.colors.index(c)
    def flat(self, m, c): self.fixed[m] = self.col(c); self.paint[m] = True
    def poly(self, c, s, smooth=True, edge=None, w=1.5, ec=INK):
        m = self.area(s, smooth); self.flat(m, c)
        if edge is not None or w and edge != 0: self.flat(self.rim(m, w), ec) if edge is not False else None
        return m
    def rim(self, m, w): r = max(1, round(w * S)); return (cv2.dilate(u8(m), disk(r)) > 0) & ~m
    def line(self, c, w, s, w1=None, smooth=True, closed=False, clip=None):
        m = self.stroke(s, w, w1, smooth, closed); m = m if clip is None else m & clip; self.flat(m, c); return m
    def show(self, m, edge=1.5, ec=INK):
        """Put the painted part m of the scan on the card, with a dark outline."""
        if edge: self.flat(self.rim(m, edge) & ~(self.paint & (self.fixed < 0)), ec)                  # no outline inside other painted parts
        self.fixed[m] = -1; self.paint[m] = True
    # ---- repairs on the scan
    def fine(self, *z):
        """Faces and hands: circles (u, v, r) or outlines that keep small details."""
        for q in z:
            if isinstance(q, str): self.zones |= self.area(q)
            else: a = np.zeros((CH, CW), np.uint8); cv2.ellipse(a, (int(self.x(q[0]) * S), int(self.y(q[1]) * S)), (int(q[2] * KY * S), int((q[3] if len(q) > 3 else q[2]) * KY * S)), 0, 0, 360, 1, -1); self.zones |= a > 0
    def heal(self, *spots, r=5):
        m = np.zeros((CH, CW), np.uint8)
        for q in spots:
            if isinstance(q, str): m |= u8(self.area(q))
            else: cv2.circle(m, (int(self.x(q[0]) * S), int(self.y(q[1]) * S)), int(q[2] * KY * S), 1, -1)
        n, lb, st, _ = cv2.connectedComponentsWithStats(m)
        for i in range(1, n):
            x, y, w, h = st[i][:4]; g = 30; y0, x0 = max(y - g, 0), max(x - g, 0); sl = slice(y0, y + h + g), slice(x0, x + w + g); hole = u8(lb[sl] == i)
            for im in (self.img, self.sharp): im[sl] = cv2.inpaint(im[sl], hole, 7, cv2.INPAINT_TELEA)
    def clone(self, s, du, dv, soft=5):
        """Cover lost paint inside the outline s with the paint from (du, dv) further on."""
        m = self.area(s); a = G(m.astype(np.float32), soft)[..., None]; dx, dy = round(float(self.x(200 + du) - self.x(200)) * S), round(dv * KY * S); A = np.float32([[1, 0, -dx], [0, 1, -dy]])
        for im in (self.img, self.sharp): t = cv2.warpAffine(im, A, (CW, CH), borderMode=cv2.BORDER_REFLECT); im[:] = np.clip(im * (1 - a) + t * a, 0, 255).astype(np.uint8)
    def calm(self, m, r=20):
        """Even out scratches and stains in a plain area such as the sky."""
        ys, xs = np.nonzero(m); sl = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); a = G(m.astype(np.float32), 4)[sl][..., None]
        for t in (self.img, self.sharp): b = cv2.medianBlur(t[sl], 2 * r + 1); t[sl] = np.clip(t[sl] * (1 - a) + b * a, 0, 255).astype(np.uint8)
    def despeck(self, m, up=7, r=25, grow=3):
        """Remove chips that are lighter than the cloth around them."""
        ys, xs = np.nonzero(m); sl = (slice(max(ys.min() - r, 0), ys.max() + r), slice(max(xs.min() - r, 0), xs.max() + r)); im = self.img[sl]; L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)[..., 0]; med = cv2.medianBlur(L, 2 * r + 1); bad = (L.astype(int) - med > up * 2.55) & m[sl]; bad = cv2.dilate(u8(bad), disk(grow)) & u8(m[sl])
        for t in (self.img, self.sharp): t[sl] = cv2.inpaint(t[sl], bad, 5, cv2.INPAINT_TELEA)
    def spots(self, m, t=9, lo=60, hi=3200, r=30, grow=3):
        """Small gold motifs on cloth: returns their boxes (middle x, y, width, height in pixels) and covers them with the cloth around them."""
        ys, xs = np.nonzero(m); g = r + 4; sl = (slice(max(ys.min() - g, 0), ys.max() + g), slice(max(xs.min() - g, 0), xs.max() + g)); q = G(cv2.cvtColor(self.sharp[sl].astype(np.float32) / 255, cv2.COLOR_BGR2LAB), 1.2); b = np.clip(q[..., 2] + .35 * q[..., 0] + 100, 0, 255).astype(np.uint8); med = cv2.medianBlur(b, 2 * r + 1); bad = u8((b.astype(int) - med > t) & m[sl]); bad = cv2.morphologyEx(bad, cv2.MORPH_CLOSE, disk(4)); n, lb, st, ce = cv2.connectedComponentsWithStats(bad); out = []; keep = np.zeros_like(bad)
        for i in range(1, n):
            if lo <= st[i][4] <= hi: out.append((ce[i][0] + sl[1].start, ce[i][1] + sl[0].start, st[i][2], st[i][3])); keep[lb == i] = 1
        keep = cv2.dilate(keep, disk(grow))
        for im in (self.img, self.sharp): im[sl] = cv2.inpaint(im[sl], keep, 5, cv2.INPAINT_TELEA)
        return out
    def tint(self, m, c, k=1.0, soft=2):
        """Pull the scan towards a colour inside m (keeps light and dark)."""
        t = cv2.cvtColor(np.float32([[hx(c)]]) / 255, cv2.COLOR_RGB2LAB)[0, 0]; a = G(m.astype(np.float32), soft)[..., None] * k
        for nm in ("img", "sharp"): lab = cv2.cvtColor(getattr(self, nm).astype(np.float32) / 255, cv2.COLOR_BGR2LAB); lab = lab + (t - lab[m].mean(0)) * a; setattr(self, nm, np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8))
    def face(self, s, c="#e2c3a0", k=.55, g=.82):
        """Warm, light skin where the green ground of the old paint has come through. s: outline or (u, v, half width, half height)."""
        if isinstance(s, str): m = self.area(s)
        else: a = np.zeros((CH, CW), np.uint8); cv2.ellipse(a, (int(self.x(s[0]) * S), int(self.y(s[1]) * S)), (int(s[2] * KY * S), int(s[3] * KY * S)), 0, 0, 360, 1, -1); m = a > 0
        w = G(m.astype(np.float32), 6); t = cv2.cvtColor(np.float32([[hx(c)]]) / 255, cv2.COLOR_RGB2LAB)[0, 0]
        for nm in ("img", "sharp"):
            lab = cv2.cvtColor(getattr(self, nm).astype(np.float32) / 255, cv2.COLOR_BGR2LAB); L = np.clip(lab[..., 0], 0, 100); f = np.clip((L - 28) / 22, 0, 1) * w; lab[..., 0] = L + (100 * (L / 100) ** g - L) * w          # eyes, brows and lips stay as they are
            for i in (1, 2): lab[..., i] += (t[i] - lab[..., i]) * f * k * (np.clip((14 - lab[..., 1]) / 8, 0, 1) if i == 1 else 1)
            setattr(self, nm, np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8))
    def skin(self, m, amax=15, bmin=8, bmax=24, lift=.35, soft=3):
        """Bare skin: take brown and orange paint losses back to the skin colour, lift their darkness a little."""
        k = G(m.astype(np.float32), soft)
        for nm in ("img", "sharp"):
            im = getattr(self, nm); lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]; C = np.hypot(np.maximum(a - 7, 0), np.maximum(b - 17, 0)); bad = np.clip((C - 5) / 9, 0, 1) * k; mL = np.percentile(L[m], 60); lab[..., 0] = L + bad * lift * np.maximum(mL - L, 0); lab[..., 1] = a * (1 - bad) + np.clip(a, 3, amax - 5) * bad; lab[..., 2] = b * (1 - bad) + np.clip(b, bmin, bmax - 6) * bad; setattr(self, nm, np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8))
    # ---- gold cloth
    def gold(self, m, folds=(), depth=7, edge=1.7, tone=(.34, .8), side=1):
        """Gold leaf cloth: darker at its outline, folds with a shaded and a light side. folds: line strings, or (string, width, end width, width of the shade)."""
        if edge: self.flat(self.rim(m, edge), INK)
        d = cv2.distanceTransform(u8(m), cv2.DIST_L2, 5) / S; d = G(np.minimum(d, depth).astype(np.float32), .8 * S) / depth; self.flat(m, GOLD["shade"]); self.flat(m & (d > tone[0]), GOLD["mid"]); self.flat(m & (d > tone[1]), GOLD["light"]); q = []
        for f in folds: f = (f, 1.5, .8) if isinstance(f, str) else f; f = tuple(f) + (f[1],) if len(f) == 2 else tuple(f); q.append(f if len(f) > 3 else f + (f[1] * 5,))
        def band(s_, w, col, off=0, pw=.6):
            p = self.pts(s_, True, False); t = np.linspace(0, 1, len(p)); r = w * S * np.sin(np.pi * np.clip(t * .94 + .03, 0, 1)) ** pw; v = np.vstack([p + [off * S, 0], (p + np.stack([r + off * S, 0 * r], 1))[::-1]]); b = np.zeros((CH, CW), np.uint8); cv2.fillPoly(b, [np.int32(np.round(v * 16))], 1, shift=4); self.flat((b > 0) & m, col)
        for s_, w, w1, W_ in q: band(s_, side * W_, GOLD["mid"])
        for s_, w, w1, W_ in q: band(s_, side * W_ * .45, GOLD["shade"])
        for s_, w, w1, W_ in q: band(s_, -side * W_ * .28, GOLD["lite"], -side * w * .6)
        for s_, w, w1, W_ in q: self.flat(self.stroke(s_, w, w1) & m, GOLD["dark"])
        return m
    def pressed(self, d, clip, w=1.5, lite=True):
        """Pressed pattern lines (list of pixel polylines) inside clip."""
        v = np.vstack(d); g = int(4 * S) + round(w * S); x0, y0 = [max(int(t) - g, 0) for t in v.min(0)]; x1, y1 = [int(t) + g for t in v.max(0)]; sl = (slice(y0, min(y1, CH)), slice(x0, min(x1, CW))); cl = clip[sl]
        if not cl.size or not cl.any(): return
        a = np.zeros(cl.shape, np.uint8); b = a.copy(); o = np.float32([x0, y0]); q = [np.int32(np.round((p - o) * 16)) for p in d]; cv2.polylines(a, q, False, 1, max(1, round(w * S)), cv2.LINE_8, 4); fx, pt = self.fixed[sl], self.paint[sl]
        if lite: k = round(1.1 * S * 16); cv2.polylines(b, [p + k for p in q], False, 1, max(1, round(w * .8 * S)), cv2.LINE_8, 4); t = (b > 0) & cl & (a == 0); fx[t] = self.col(GOLD["lite"]); pt[t] = True
        t = (a > 0) & cl; fx[t] = self.col(GOLD["dark"]); pt[t] = True
    def layer(self, other, m):
        """Take the picture inside m from another card object (same scan at another place, or another scan)."""
        for nm in ("img", "sharp"): getattr(self, nm)[m] = getattr(other, nm)[m]
    def bring(self, other, m, edge=1.5, ec=INK):
        """Show the part m of another card object: the same scan with another placement."""
        old = self.paint & (self.fixed < 0); d = (cv2.dilate(u8(m), disk(9)) > 0) & (~old | m); self.layer(other, d); self.zones[m] = other.zones[m]; self.show(m, edge, ec); return m
    def paste(self, slug, s, src, dst, k=1.0, rot=0, flip=False, smooth=True, fine=False, show=1.5):
        """Take a painted part from any scan. s: outline in that picture, src: anchor there, dst: its place here (picture coordinates of this card)."""
        t = Card.__new__(Card); t.ku = t.kx = np.array([0., 446.]); q = [t.pts(o, smooth) / S for o in ([s] if isinstance(s, str) else s)]; an = math.radians(rot); f = -1 if flip else 1; R = np.array([[math.cos(an), -math.sin(an)], [math.sin(an), math.cos(an)]]) @ np.diag([f * 1.03 * KY * k, KY * k]); D = np.array([float(self.x(dst[0])), float(self.y(dst[1]))]); m = np.zeros((CH, CW), np.uint8)
        for o in q: o = np.stack([o[:, 0], (o[:, 1] - Y0) / KY], 1); cv2.fillPoly(m, [np.int32(np.round(((o - src) @ R.T + D) * S * 16))], 1, shift=4)
        m = m > 0; old = self.paint & (self.fixed < 0); d = (cv2.dilate(u8(m), disk(9)) > 0) & (~old | m); ys, xs = np.nonzero(d); uv = (np.stack([(xs + .5) / S, (ys + .5) / S], 1) - D) @ np.linalg.inv(R).T + src
        for nm, kind in (("img", "big"), ("sharp", "fine")): b = cv2.imread(f"{kind}/{slug}.png"); b = cv2.resize(b, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); getattr(self, nm)[ys, xs] = np.vstack([cv2.remap(b, ((q[:, 0] + M) * 2 - .5).astype(np.float32)[None], ((q[:, 1] + M) * 2 - .5).astype(np.float32)[None], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)[0] for q in np.array_split(uv, len(uv) // 30000 + 1)])
        self.zones[m] = bool(fine)
        if show is not None: self.show(m, show)
        return m
    # ---- result
    def quantise(self, k, kf=22):
        """Cloth and other large parts: k colours, calm shapes. Fine zones: kf own colours and small shapes."""
        todo = self.paint & (self.fixed < 0); out = np.zeros(todo.shape, np.int16); pal = np.zeros((0, 3))
        for part, img, kk, sig, lam, small in ((todo & ~self.zones, self.img, k, 2.8, 7.0, 150), (todo & self.zones, self.sharp, kf, 1.4, 5.0, 26)):
            if part.sum() < 50: continue
            ys, xs = np.nonzero(part); y0, y1, x0, x1 = max(ys.min() - 8, 0), ys.max() + 9, max(xs.min() - 8, 0), xs.max() + 9; m2 = part[y0:y1, x0:x1]; near = todo[y0:y1, x0:x1]; lab = cv2.cvtColor(img[y0:y1, x0:x1].astype(np.float32) / 255, cv2.COLOR_BGR2LAB); lab = grade(calmer(lab, .9 if img is self.sharp else 1.8), img is self.sharp); px = lab[m2]; cv2.setRNGSeed(3); kk = min(kk, max(3, int(part.sum() / 400)))
            _, inv, cnt = np.unique(np.floor(px / 4).astype(np.int32) @ np.array([1, 1000, 1000000]), return_inverse=True, return_counts=True); prob = 1 / np.sqrt(cnt[inv]); s = px[np.random.default_rng(1).choice(len(px), min(30000, len(px)), p=prob / prob.sum())]; _, _, C = cv2.kmeans(s, kk, None, (3, 40, .2), 3, cv2.KMEANS_PP_CENTERS)
            def rounds(lab, wgt, sig, n, cur=None):
                """Every point takes the nearest colour, with a bonus for the colour of its neighbours."""
                nrm = G(wgt, sig) + 1e-3
                for _ in range(n):
                    best, new = np.full(wgt.shape, 1e9, np.float32), np.zeros(wgt.shape, np.uint8)
                    for i, c in enumerate(C):
                        d = lab - c.astype(np.float32); e = np.minimum(cv2.transform(d * d, np.ones((1, 3), np.float32)) / 50, 14)
                        if cur is not None: e -= lam * G((cur == i) * wgt, sig) / nrm
                        t = e < best; np.copyto(best, e, where=t); new[t] = i
                    cur = new
                return cur
            group = cv2.dilate(u8(m2), np.ones((25, 25), np.uint8)); n, lb, st, _ = cv2.connectedComponentsWithStats(group); done = np.zeros(m2.shape, np.uint8)          # parts that lie apart are worked on apart
            for g in range(1, n):
                a, b, w, h = st[g][:4]; sl = slice(max(b - 8, 0), b + h + 8), slice(max(a - 8, 0), a + w + 8); q, wgt = lab[sl], near[sl].astype(np.float32); own = m2[sl] & (lb[sl] == g)
                if not own.any(): continue
                if wgt.size > 4e5:                                                     # large part: four rounds at half size, the last one at full size
                    v = cv2.resize(wgt, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); half = rounds(cv2.resize(q, (v.shape[1], v.shape[0]), interpolation=cv2.INTER_AREA), v, sig / 2, 4); cur = rounds(q, wgt, sig, 1, cv2.resize(half, (wgt.shape[1], wgt.shape[0]), interpolation=cv2.INTER_NEAREST))
                else: cur = rounds(q, wgt, sig, 5)
                nb = near[sl]
                for _ in range(2):
                    hole = np.zeros(own.shape, bool)
                    for i in range(len(C)):
                        n_, l_, s_, _ = cv2.connectedComponentsWithStats(u8((cur == i) & nb), connectivity=4); bad = s_[:, 4] < small; bad[0] = False; hole |= bad[l_]
                    cur = card2svg.fill_from_neighbours(cur, hole | ~nb)
                t = done[sl]; t[own] = cur[own]
            sub = out[y0:y1, x0:x1]; sub[m2] = done[m2] + len(pal); pal = np.vstack([pal, cv2.cvtColor(np.clip(C, [0, -127, -127], [100, 127, 127])[None].astype(np.float32), cv2.COLOR_LAB2RGB)[0] * 255])
        return out, pal
    def preview(self, bottom=None, scale=.5, **_):
        """Quick look without tracing: scan colours inside the painted parts, flat gold behind."""
        o = np.full((CH, CW, 3), hx("#c2943f")[::-1], np.uint8); t = self.paint & (self.fixed < 0)
        if self.img is not None: lab = grade(cv2.cvtColor(self.img.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)); g = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8); o[t] = g[t]
        f = self.fixed >= 0; o[f] = np.array([hx(c)[::-1] for c in self.colors] or [(0, 0, 0)], np.uint8)[self.fixed[f]]
        for a, b, c in ((0, 16, "#e8d8b0"), (16, 29, "#24386f"), (29, 33, "#efe6cc")): r = np.zeros((CH, CW), bool); r[int(a * S):int(CH - a * S), int(a * S):int(CW - a * S)] = True; r[int(b * S):int(CH - b * S), int(b * S):int(CW - b * S)] = False; o[r] = hx(c)[::-1]
        return cv2.resize(o, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    def svg(self, name, k=30, kf=22, bottom=None, tol=.5, turd=8, back=None):
        e = int(24 * S); self.paint[:e] = self.paint[-e:] = False; self.paint[:, :e] = self.paint[:, -e:] = False          # nothing beyond the frame, so that the corners stay clear
        q, rgb = self.quantise(k, kf); K = len(rgb); lab = np.where(self.fixed >= 0, K + self.fixed, q).astype(np.int16); lab[~self.paint] = 999; cols = [card2svg.hexc(c) for c in rgb] + self.colors; order = [i for i in np.argsort(-np.bincount(lab[self.paint].ravel(), minlength=len(cols))) if (lab == i).any()]; rank = np.full(1000, 999); rank[order] = np.arange(len(order)); r = rank[lab]
        cwd = os.getcwd(); os.chdir(SHARED); tr = card2svg.Tracer(); body = []
        for i, c in enumerate(order):
            m = u8(r == i)
            if i < len(order) - 1 or True: m = cv2.dilate(m, np.ones((3, 3), np.uint8)) & u8((r >= i) & (r < 999))
            ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
            if not len(ys): continue
            y0, y1, x0, x1 = max(ys[0] - 4, 0), min(ys[-1] + 5, CH), max(xs[0] - 4, 0), min(xs[-1] + 5, CW); d = re.sub(r"M\s*(-?[\d.]+)", lambda q: f"M{float(q[1]) + x0 * 10:g}", tr(m[y0:y1, x0:x1], turd, 1.05, tol))
            d, _, n = card2svg.compact(d, y1, 2 / S)
            if d: body.append(f'<path fill="{cols[c]}" d="{d}"/>')
        tr.close(); os.chdir(cwd); g = ground.ground(bottom) if back is None else back
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 1200" role="img"><title>{name}</title><g transform="scale(.5)"><rect width="1400" height="2400" rx="56" fill="#e8d8b0"/><g transform="scale(2)">{g}{"".join(self.vec)}</g>{"".join(body)}<g transform="scale(2)">{"".join(self.over)}{ground.frame()}</g></g></svg>\n')
def calmer(lab, k):
    """Take the grain of the paint out, keep the edges."""
    return cv2.bilateralFilter(np.ascontiguousarray(lab), 0, 5.5 * k ** .5, 2.0 * k)
def grade(lab, fine=False):
    """The scans are dark and yellowish: lift the shadows a little and take back some yellow. Fine zones also get crisper lines."""
    o = lab.copy(); L = np.clip(lab[..., 0], 0, 100); L = np.clip(L + .42 * (L - G(L, 2.6 * S)), 0, 100) if fine else L; o[..., 0] = 100 * (L / 100) ** .84; o[..., 1] = lab[..., 1] * 1.06; o[..., 2] = lab[..., 2] * (.86 if fine else .93) - 1; return o
title = lambda slug: " ".join(w if w == "of" else w.capitalize() for w in slug.split("-"))
