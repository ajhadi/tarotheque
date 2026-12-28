"""Step 4: ink lines, clean colour areas, the corrections of touch.py, and the SVG. stage/ -> out/<card>.svg and a preview .png"""
import sys, os, re, time, subprocess, cv2, numpy as np, multiprocessing as mp
from skimage.segmentation import watershed
import base, colour, touch
from layers import WX, WY, WW, WH, K, G
SHARED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tarot-svg"); sys.path.insert(1, SHARED); import card2svg          # Potrace and the path writer of the Rider-Waite-Smith tool
N = {n: i for i, n in enumerate(colour.NAMES)}; SC = 2.4; INK = "#1f1a1c"
colour.C["Y"] = [(83.6, .8, 18.1), (82, .7, 19.6), (78, .8, 20.5), (74, 1, 24), (70, 1.2, 27)]         # weak yellow counts too once a whole area is averaged
disk = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)); u8 = lambda x: x.astype(np.uint8)
LO = {"P": .26, "Y": .26, "F": .28, "R": .32, "G": .55, "B": .33, "K": .45, "I": .30}
FX0, FX1, FY0, FY1 = 58 * SC - WX, 642 * SC - WX, 34 * SC - WY, 1166 * SC - WY; FW = 8.4                 # frame line centre in window pixels, width in card units

def drop(m, spot, hole):
    m = u8(m)
    for v, a in ((1, spot), (0, hole)):
        n, lb, st, _ = cv2.connectedComponentsWithStats(u8(m == v), connectivity=8 if v else 4); s = st[:, 4] < a; s[0] = False; m[s[lb]] = 1 - v
    return m > 0

def hysteresis(x, lo, hi, area):
    n, lb, st, _ = cv2.connectedComponentsWithStats(u8(x > lo), connectivity=8); ok = np.zeros(n, bool); ok[np.unique(lb[x > hi])] = True; ok &= st[:, 4] >= area; ok[0] = False
    return ok[lb]

def tidy(F):
    """Near-black areas count as such only where they are wide; thin ones are simply ink lines."""
    F = F.copy(); k = u8(F == N["K"]); big = cv2.dilate(cv2.morphologyEx(k, cv2.MORPH_OPEN, disk(16)), disk(9)) & k; F[(k > 0) & (big == 0)] = N["I"]
    n, lb, st, _ = cv2.connectedComponentsWithStats(1 - big, connectivity=4); small = st[:, 4] < 1600; small[0] = False; F[small[lb]] = N["K"]; return F

def hatching(h, area):
    """Lines under dark green: real hatching keeps one direction over a wider area, the grain of the print does not."""
    if not area.any(): return np.zeros(h.shape, bool)
    g = G(h, 1.0); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3); a, b, c = G(gx * gx, 14), G(gx * gy, 14), G(gy * gy, 14)
    coh = np.sqrt((a - c) ** 2 + 4 * b * b) / (a + c + 1e-5); q = hysteresis(h * np.clip((coh - .35) / .3, 0, 1), .07, .14, 160)
    n, lb, st, _ = cv2.connectedComponentsWithStats(u8(q & area), connectivity=8); rim = cv2.dilate(u8(~area), disk(3)) > 0; edge = np.zeros(n, bool); edge[np.unique(lb[rim])] = True
    short = (np.hypot(st[:, 2], st[:, 3]) < 52) & ~edge; short[0] = False; q[short[lb]] = False; return q

def ink_mask(z, F, hue):
    e, h, dl, du = ((z[k].astype(np.float32) - 60) / 150 for k in ("e", "h", "dl", "du")); up = lambda v: cv2.resize(v, (WW, WH), interpolation=cv2.INTER_LINEAR); L, A = up(hue[..., 0]), up(hue[..., 1])
    lo = np.float32([LO[n] for n in colour.NAMES])[F]; lo = cv2.blur(lo, (7, 7)) + .28 * np.clip((-1.3 - A) / 2, 0, 1)      # bluish darkness is pigment, not ink
    top = G(cv2.dilate(e, disk(12)), 5); m = e > np.clip(.5 * top, lo, np.maximum(lo, .45)); low = drop(cv2.morphologyEx(u8(e > np.maximum(.38 * top, .21)), cv2.MORPH_CLOSE, disk(3)), 70, 30)
    g = F == N["G"]; gi = cv2.erode(u8(g), disk(3)) > 0; m[gi] = hatching(h, gi)[gi]
    k = F == N["K"]; ki = cv2.erode(u8(k), disk(3)) > 0; m[cv2.dilate(u8(k), disk(2)) > 0] = True; m[ki] = False
    solid = (cv2.dilate(u8((F == N["I"]) | k), disk(6)) > 0) | ((A > -1.5) & (A < 8) & (L < 66))                             # wide black areas must be real solid print
    thick = cv2.dilate(cv2.morphologyEx(u8(m), cv2.MORPH_OPEN, disk(8)), disk(3)) > 0; bad = thick & m & ~solid & ~g; m[bad] = dl[bad] > .6
    zone = cv2.dilate(cv2.morphologyEx(u8(F == N["I"]), cv2.MORPH_OPEN, disk(8)), disk(7)) > 0                               # solid print that took the ink badly: close its grain
    if zone.any():
        zone = cv2.morphologyEx(u8(zone), cv2.MORPH_CLOSE, disk(15)) > 0
        full = G(cv2.dilate(cv2.resize(G(du, 6), (WW // 4, WH // 4), interpolation=cv2.INTER_AREA), disk(7)), 4); full = cv2.resize(full, (WW, WH), interpolation=cv2.INTER_LINEAR)
        s = m | (zone & (G(du, 3.4) > np.clip(.52 * full, .19, .43)));                                       # half of the ink density printed around it n, lb, st, _ = cv2.connectedComponentsWithStats(u8(~s), connectivity=4); fill_ = (st[:, 4] < 560); fill_[0] = False; m = s | (fill_[lb] & zone)
    n, lb, st, _ = cv2.connectedComponentsWithStats(u8(m), connectivity=8); tint = (F == N["B"]) | (F == N["R"]) | g; share = np.bincount(lb.ravel(), tint.ravel(), minlength=n) / np.maximum(st[:, 4], 1)
    loose = (share > .8) & (st[:, 4] < 190); loose[0] = False; m[loose[lb]] = False; return drop(m, 60, 50), zone, low

def frame_rest(m, zone):
    """Remove what is left of the printed frame line beside the new one."""
    for a, line in ((m[:, :int(FX0) + 28], (1, 150)), (m[:, int(FX1) - 27:], (1, 150)), (m[:int(FY0) + 28], (150, 1)), (m[int(FY1) - 27:], (150, 1)),
                    (m[:, :int(FX0) + 17], (1, 50)), (m[:, int(FX1) - 16:], (1, 50)), (m[:int(FY0) + 17], (50, 1)), (m[int(FY1) - 16:], (50, 1))):
        run = cv2.morphologyEx(u8(a), cv2.MORPH_OPEN, np.ones(line[::-1], np.uint8)); a[cv2.dilate(run, np.ones((3, 3), np.uint8)) > 0] = False
    inner = np.zeros(m.shape, bool); g = 36; inner[int(FY0) + g:int(FY1) - g, int(FX0) + g:int(FX1) - g] = True
    n, lb, st, _ = cv2.connectedComponentsWithStats(u8(m), connectivity=8); far = np.bincount(lb[inner], minlength=n) > 0; bad = ~far & (st[:, 4] < 900); bad[0] = False; m[bad[lb]] = False

def cells(m, ratio=.6):
    """Areas enclosed by ink; narrow gaps in the lines count as closed."""
    free = u8(cv2.resize(u8(m) * 255, (WW // 2, WH // 2), interpolation=cv2.INTER_AREA) < 128); d = cv2.distanceTransform(free, cv2.DIST_L2, 5); d = G(d, 1.0) * free
    pk = u8((d >= cv2.dilate(d, np.ones((5, 5)))) & (d > .8)); n, mk = cv2.connectedComponents(pk, connectivity=8); w = watershed(-d, mk, mask=free > 0)
    peak = np.zeros(n); np.maximum.at(peak, w.ravel(), d.ravel()); P, Q, S = [], [], []
    for a, b, da, db in ((w[:, :-1], w[:, 1:], d[:, :-1], d[:, 1:]), (w[:-1], w[1:], d[:-1], d[1:])):
        t = (a != b) & (a > 0) & (b > 0); P.append(np.minimum(a[t], b[t])); Q.append(np.maximum(a[t], b[t])); S.append(np.minimum(da[t], db[t]))
    P, Q, S = map(np.concatenate, (P, Q, S)); key, inv = np.unique(P.astype(np.int64) * n + Q, return_inverse=True); sad = np.zeros(len(key)); np.maximum.at(sad, inv, S); par = np.arange(n)
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for j in np.argsort(-sad):
        p, q = find(int(key[j] // n)), find(int(key[j] % n))
        if p != q and (sad[j] > ratio * min(peak[p], peak[q]) or sad[j] > 9):          # a gap of 15 units or more is an opening, not a broken line
            if peak[p] < peak[q]: p, q = q, p
            par[q] = p
    root = np.array([find(i) for i in range(n)]); _, w2 = np.unique(root[w], return_inverse=True); return w2.reshape(w.shape), d

def fill(lab, hole):
    _, near = cv2.distanceTransformWithLabels(u8(hole), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); lut = np.zeros(near.max() + 1, lab.dtype); lut[near[~hole]] = lab[~hole]; return lut[near]

def colours(F, c, m, strip=6, same=1.4):
    """Labels at half size. An enclosed area gets one colour; patches of another colour stay only if they are clearly different and wider than a slipped stencil."""
    w, _ = cells(m); H, W = w.shape; pale = [N[x] for x in "PYFB"]; ids = np.array([N[n] for n in colour.NAMES if n != "I"]); c = c.astype(np.float32)
    D = colour.costs(c, np.ones(c.shape[:2], np.float32), 12.0); big = lambda v: np.repeat(np.repeat(v, 2, 0), 2, 1)[:H, :W]
    f = F[::2, ::2][:H, :W].copy(); t = f == N["I"]; f[t] = big(ids[D[..., ids].argmin(-1)])[t]; c2 = big(c); n = w.max() + 1; r = w.ravel(); hist = np.bincount(r * 8 + f.ravel(), minlength=n * 8).reshape(n, 8)
    size = hist.sum(1); mean = np.stack([np.bincount(r, c2[..., i].ravel(), minlength=n) for i in range(3)], 1) / size[:, None]; name = lambda mu, among: among[int(np.argmin([min((((mu - np.array(q)) / np.array(colour.SD[colour.NAMES[l]])) ** 2).sum() for q in colour.C[colour.NAMES[l]]) for l in among]))]
    out = u8(hist.argmax(1))[w]; one = np.flatnonzero(np.isin(hist.argmax(1), pale) & (hist[:, pale].sum(1) > .9 * size)); lut = u8(hist.argmax(1))
    few = (hist > 12).sum(1) > 1; busy = np.flatnonzero(few); ys, xs = np.nonzero(np.isin(w, busy) & (w > 0)); q = w[ys, xs]; o = np.argsort(q, kind="stable"); ys, xs, q = ys[o], xs[o], q[o]
    for i in one:
        if i and not few[i]: lut[i] = name(mean[i], pale)
    out = lut[w]; cut = np.flatnonzero(np.diff(q)) + 1; ker = np.ones((3, 3), np.uint8)
    for Y, X in zip(np.split(ys, cut), np.split(xs, cut)):
        if not len(Y): continue
        i = w[Y[0], X[0]]; y0, y1, x0, x1 = Y.min(), Y.max() + 1, X.min(), X.max() + 1; C = w[y0:y1, x0:x1] == i; g = f[y0:y1, x0:x1]; cc = c2[y0:y1, x0:x1]; keep = np.full(C.shape, 255, np.uint8); P = []
        for l in np.flatnonzero(hist[i] > 12):
            M = C & (g == l); rest = C & (g != l); d = cv2.distanceTransform(u8(~rest), cv2.DIST_L2, 5) if rest.any() else np.full(C.shape, 99, np.float32); core = u8(M & (d > strip))
            if not core.any(): continue
            for _ in range(strip + 1): core = cv2.dilate(core, ker) & u8(M)
            nc, lb = cv2.connectedComponents(core, connectivity=4); cnt = np.bincount(lb.ravel(), minlength=nc); mu = np.stack([np.bincount(lb.ravel(), cc[..., k].ravel(), minlength=nc) for k in range(3)], 1) / cnt[:, None]
            grown = cv2.dilate(lb.astype(np.float32), ker).astype(int); rim = (grown > 0) & (lb == 0); a = np.bincount(grown[rim & C], minlength=nc); e = np.bincount(grown[rim & ~C], minlength=nc)
            P += [dict(l=l, m=lb == j, n=cnt[j], mu=mu[j], free=a[j] / max(a[j] + e[j], 1)) for j in range(1, nc)]
        soft = [p for p in P if p["l"] in pale]; main = max(soft, key=lambda p: p["n"]) if soft else None
        if main:
            kin = [p for p in soft if (((p["mu"] - main["mu"]) / (3, 1.7, 2.2)) ** 2).sum() ** .5 < same]; tone = name(sum(p["mu"] * p["n"] for p in kin) / sum(p["n"] for p in kin), pale); red = hist[i][N["R"]] > 12
            for p in kin: p["l"] = tone
            for p in P:
                if any(p is k for k in kin): continue
                if p["l"] == N["F"] and red and p["n"] < .4 * main["n"]: p["l"] = 255                       # pink between red and paper is only the red thinning out
                elif tone == N["P"] and p["free"] > (.5 if p["l"] in pale else .8): p["l"] = 255            # a stain lies free in the open, a coloured shape is held by its outline
        for p in P: keep[p["m"]] = p["l"]
        known = keep != 255
        if known.any(): z = fill(keep, ~known); out[y0:y1, x0:x1][C] = z[C]
        else: out[y0:y1, x0:x1][C] = name(mean[i], pale) if hist[i][pale].sum() > .5 * size[i] else hist[i].argmax()
    return out, w

def shape(pts, half=False):
    """Mask of a shape in card units: 3 numbers = circle, 4 = box, 6 and more = polygon."""
    s = SC / 2 if half else SC; ox, oy = (WX / 2, WY / 2) if half else (WX, WY); h, w = (WH // 2, WW // 2) if half else (WH, WW); a = np.zeros((h, w), np.uint8); X = lambda v: v * s - ox; Y = lambda v: v * s - oy
    if len(pts) == 3: cv2.circle(a, (round(X(pts[0])), round(Y(pts[1]))), round(pts[2] * s), 1, -1)
    elif len(pts) == 4: cv2.rectangle(a, (round(X(pts[0])), round(Y(pts[1]))), (round(X(pts[2])), round(Y(pts[3]))), 1, -1)
    else: cv2.fillPoly(a, [np.int32([[X(pts[i]), Y(pts[i + 1])] for i in range(0, len(pts), 2)])], 1)
    return a > 0

def ops(slug):
    """Corrections from touch.py: one per line, "command numbers"; see the notes there."""
    for line in touch.TOUCH.get(slug, "").strip().splitlines():
        line = line.split("#")[0].strip()
        if not line: continue
        a = line.split(); c, v = a[0], [float(q) if re.fullmatch(r"-?[\d.]+", q) else q for q in a[1:]]
        if c in ("cup", "puc"):                                                                                  # cup x y0 y1 w : the enclosed parts of a cup become yellow; puc = upside down
            x, y0, y1, r = v; q = [(-1, 0), (1, 0), (1, .5), (.45, .58), (.45, .68), (1, .84), (1, 1), (-1, 1), (-1, .84), (-.45, .68), (-.45, .58), (-1, .5)]
            c, v = "PF>Y", [t for a, b in q for t in (x + a * r, (y0 + b * (y1 - y0)) if c == "cup" else (y1 - b * (y1 - y0)))]
        yield c, v

TRUMPS = "the-fool the-magician the-high-priestess the-empress the-emperor the-hierophant the-lovers the-chariot justice the-hermit wheel-of-fortune strength the-hanged-man death temperance the-devil the-tower the-star the-moon the-sun judgement the-world".split()
def bands(slug, m):
    """Rows (window pixels) of the lines under the number and above the title."""
    c = cv2.dilate(u8(m[:, int(FX0) + 30:int(FX1) - 30]), np.ones((9, 1), np.uint8)).mean(1); out = []
    for has, a, b in ((slug in TRUMPS, 66, 118), ((slug in TRUMPS and slug != "death") or (slug.split("-")[0] in ("page", "knight", "queen", "king") and slug != "page-of-pentacles"), 1078, 1130)):
        if not has: out.append(None); continue
        q = c[int(a * SC - WY):int(b * SC - WY)]; t = np.flatnonzero(q > max(.5, q.max() - .12)); out.append(int(a * SC - WY) + int(np.median(t)) if len(t) else None)
    return out

def px(x, y, s=SC): return int(round(x * s - WX * s / SC)), int(round(y * s - WY * s / SC))

def part(a, x0, y0, x1, y1, s=SC):
    """The part of an array inside a box in card units (a view)."""
    (p, q), (r, t) = px(x0, y0, s), px(x1, y1, s); return a[max(q, 0):t, max(p, 0):r]

def put(a, x, y, b, s=SC, over=False):
    """Lay b on a with its top left corner at (x, y) in card units."""
    p, q = px(x, y, s); u, v = max(-p, 0), max(-q, 0); t = a[max(q, 0):q + b.shape[0], max(p, 0):p + b.shape[1]]; b = b[v:v + t.shape[0], u:u + t.shape[1]]; t[...] = b if over else t | b

def flip(a, v, s=SC):
    """Fill a box with the mirror image of the other side of the axis x = v[4]."""
    x0, y0, x1, y1, ax = v; b = part(a, 2 * ax - x1, y0, 2 * ax - x0, y1, s)[:, ::-1].copy(); t = part(a, x0, y0, x1, y1, s); h, w = min(b.shape[0], t.shape[0]), min(b.shape[1], t.shape[1]); t[:h, :w] = b[:h, :w]

def letters(slug, m, zone, low):
    """Remove the old frame line; take the fuller letters in the number and title bands."""
    frame_rest(m, zone); top, bot = bands(slug, m)
    if top or bot:
        frame_rest(low, zone)
        if top: m[:top - 22] = low[:top - 22]
        if bot: m[bot + 22:] = low[bot + 22:]
    return m, zone

def arm(v, hue, du):
    """A bundle of staves: straight stripes and lines, measured by averaging along the staves.
    Corners: outer end left and right, inner end right and left. Returns the map (u, v) -> pixels, stripe profile and line places."""
    a, b, c, d = np.float32(v).reshape(4, 2); nu, nv = 160, 90; U = np.linspace(-.14, 1.14, nu); V = np.linspace(.1, .9, nv)
    def at(u, t, s0=0, s1=0):
        u = np.asarray(u)[..., None]; t = np.asarray(t)[..., None]; e0, e1 = (b - a) / np.linalg.norm(b - a), (c - d) / np.linalg.norm(c - d); return (a + e0 * s0 + (b - a) * u) * (1 - t) + (d + e1 * s1 + (c - d) * u) * t
    A, D = hue[..., 1], cv2.resize(du, (hue.shape[1], hue.shape[0]), interpolation=cv2.INTER_AREA); uu, vv = np.meshgrid(U, V)
    def look(s0, s1): q = at(uu, vv, s0, s1); x, y = (q[..., 0] * SC / 2 - WX / 2).astype(np.float32), (q[..., 1] * SC / 2 - WY / 2).astype(np.float32); return cv2.remap(A, x, y, cv2.INTER_LINEAR), cv2.remap(D, x, y, cv2.INTER_LINEAR)
    best = max(((lambda r: r[0].mean(0).std() / 8 + 1.2 * r[1].mean(0).std())(look(s0, s1)), s0, s1) for s0 in range(-9, 10, 3) for s1 in range(-9, 10, 3)); _, s0, s1 = best
    best = max(((lambda r: r[0].mean(0).std() / 8 + 1.2 * r[1].mean(0).std())(look(p, q)), p, q) for p in (s0 - 1.5, s0, s0 + 1.5) for q in (s1 - 1.5, s1, s1 + 1.5)); _, s0, s1 = best
    r, k = look(s0, s1); r = np.median(r, 0); k = np.mean(np.sort(k, 0)[nv // 5:-nv // 8], 0); wide = (np.linalg.norm(b - a) + np.linalg.norm(c - d)) / 2; unit = nu / 1.28 / wide                      # samples per card unit
    r = G(r[None].astype(np.float32), .8 * unit)[0]; red = r > max((np.percentile(r, 8) + np.percentile(r, 92)) / 2, 9)
    lab, n = np.zeros(nu, int), 0
    for want, small in ((True, 5), (False, 4)):                                                                    # drop stripes and gaps that are too narrow to be real
        i = 0
        while i < nu:
            j = i
            while j < nu and red[j] == red[i]: j += 1
            if red[i] == want and (j - i) / unit < small and i > 0 and j < nu: red[i:j] = not want
            i = j
    k = G(k[None].astype(np.float32), .7 * unit)[0]; base = np.minimum(np.roll(k, round(5 * unit)), np.roll(k, -round(5 * unit))); base[:round(5 * unit)] = k[round(5 * unit):2 * round(5 * unit)].min(); base[-round(5 * unit):] = k[-2 * round(5 * unit):-round(5 * unit)].min()
    t = k - base; lines = [U[i] for i in range(2, nu - 2) if t[i] == t[max(i - round(4 * unit), 0):i + round(4 * unit) + 1].max() and t[i] > .10]
    return lambda u, w: at(u, w, s0, s1), U, red, lines

def ring(m, x, y, r):
    """Fit the outer line of a coin near the given place."""
    t = np.linspace(0, 2 * np.pi, 240, endpoint=False); c, q = np.cos(t), np.sin(t); g = G(m.astype(np.float32), 1.6); best = (-1, x, y, r)
    for step, reach in ((3, 9), (1, 3)):
        _, bx, by, br = best; best = (-1, bx, by, br)
        for dr in range(-reach, reach + 1, step):
            for dx in range(-reach, reach + 1, step):
                X = np.round(((bx + dx) + (br + dr) * c) * SC - WX).astype(int).clip(0, WW - 1)
                for dy in range(-reach, reach + 1, step):
                    v = g[np.round(((by + dy) + (br + dr) * q) * SC - WY).astype(int).clip(0, WH - 1), X].mean()
                    if v > best[0]: best = (v, bx + dx, by + dy, br + dr)
    return best[1:]

_raw = {}
def raw(slug):
    """Ink of a card before its corrections, for letters copied from another card."""
    if slug not in _raw: z = np.load(f"stage/{slug}.npz"); F = tidy(cv2.resize(z["f"], (WW, WH), interpolation=cv2.INTER_NEAREST)); _raw[slug] = letters(slug, *ink_mask(z, F, np.load(f"stage/{slug}.hue.npy").astype(np.float32)))[0]
    return _raw[slug]

def ground(w, m, zone, L):
    """Small light specks inside solid black print are only missing ink."""
    n = w.max() + 1; r = w.ravel(); size = np.bincount(r, minlength=n); z = zone[::2, ::2][:w.shape[0], :w.shape[1]]; share = np.bincount(r, cv2.dilate(u8(z), disk(3)).ravel(), minlength=n) / np.maximum(size, 1); mean = np.bincount(r, L.ravel(), minlength=n) / np.maximum(size, 1)
    r_in = np.zeros(n); d = cv2.distanceTransform(cv2.copyMakeBorder(u8(w > 0), 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1]; np.maximum.at(r_in, r, d.ravel())
    bad = (share > .7) & (((size < 700) & (mean < 64)) | ((size < 260) & (mean < 69)) | ((r_in < 3.4) & (mean < 70))); bad[0] = False; b = bad[w]; full = cv2.resize(u8(cv2.dilate(u8(b), np.ones((3, 3), np.uint8))), (m.shape[1], m.shape[0]), interpolation=cv2.INTER_NEAREST) > 0; m |= full; return b

def specks(m, f, keep):
    """Lonely dots on the bare background are dust."""
    n, lb, st, ct = cv2.connectedComponentsWithStats(u8(m), connectivity=8); out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a > 420 or max(w, h) > 40: continue
        g = 34; y0, y1, x0, x1 = max(y - g, 0), min(y + h + g, m.shape[0]), max(x - g, 0), min(x + w + g, m.shape[1]); q = lb[y0:y1, x0:x1]
        if ((q > 0) & (q != i)).sum() > 25 or (f[y0 // 2:y1 // 2, x0 // 2:x1 // 2] != 0).mean() > .02: continue
        u, v = (ct[i][0] + WX) / SC, (ct[i][1] + WY) / SC
        if keep[0] < v < keep[1]: m[y:y + h, x:x + w][lb[y:y + h, x:x + w] == i] = False; out.append((round(u), round(v)))
    return out

def build(slug):
    z = dict(np.load(f"stage/{slug}.npz")); hue = np.load(f"stage/{slug}.hue.npy").astype(np.float32); F = cv2.resize(z["f"], (WW, WH), interpolation=cv2.INTER_NEAREST); O = list(ops(slug)); say = []
    for c, v in O:
        if c == "mirror":                                                                                       # a torn corner: everything is taken from the other half
            flip(F, v); flip(hue, v, SC / 2); flip(z["c"], v, SC / K)
            for q in ("e", "h", "dl", "du"): flip(z[q], v, SC * z[q].shape[1] / WW)
    for c, v in O:
        if c.startswith("pre:"): F[shape(v)] = N[c[4]]                                                          # label before the ink is cut
    F = tidy(F); M = ink_mask(z, F, hue); main = M[0].copy(); m, zone = letters(slug, *M)
    arms = [arm(v, hue, (z["du"].astype(np.float32) - 60) / 150) for c, v in O if c == "arm"]; pix = lambda q: np.int32(np.round((np.asarray(q) * SC - (WX, WY)) * 16))
    for at, U, red, lines in arms:
        a = np.zeros(m.shape, np.uint8); cv2.fillPoly(a, [pix([at(-.1, .02), at(1.1, .02), at(1.1, .98), at(-.1, .98)])], 1, shift=4); m[a > 0] = False
        a = u8(m); [cv2.polylines(a, [pix([at(u, -.01), at(u, 1.01)])], False, 1, round(4.2 * SC), cv2.LINE_8, 4) for u in lines]; m = a > 0
    for c, v in O:
        if c == "move": b = part(m, *v[:4]).copy(); part(m, *v[:4])[...] = False; put(m, v[0] + v[4], v[1] + v[5], b)      # move x0 y0 x1 y1 dx dy
        elif c == "copy":                                                                                        # copy slug x0 y0 x1 y1 to-x to-y [width factor [height factor]]
            b = part(raw(v[0]), *v[1:5]).copy(); n, lb, st, _ = cv2.connectedComponentsWithStats(u8(raw(v[0])), connectivity=8); own = np.bincount(part(lb, *v[1:5]).ravel(), minlength=n) > .6 * st[:, 4]; own[0] = False; b = own[part(lb, *v[1:5])] if own.any() else b
            q = (list(v[7:]) + [1, 1])[:2] if len(v) != 8 else [v[7], 1]; b = cv2.resize(u8(b) * 255, None, fx=q[0], fy=q[1], interpolation=cv2.INTER_AREA) > 127 if q != [1, 1] else b; put(m, v[5], v[6], b)
        if c == "wipe": m[shape(v)] = False
        elif c == "black": m[shape(v)] = True
        elif c == "fine": s = shape(v); m[s] = main[s]                                                           # letters with the normal ink threshold
        elif c == "grain": s = shape(v[1:]); q = drop(G((z["du"].astype(np.float32) - 60) / 150, 3.4) > v[0], 260, 420); m[s] = q[s]     # weak solid print: own density limit
        elif c == "close": s = shape(v[1:]); q = cv2.morphologyEx(u8(m), cv2.MORPH_CLOSE, disk(int(v[0]))) > 0; m[s] = q[s]            # bridge cracks up to 2 x v[0] pixels wide
        elif c == "solid": s = shape(v); t = cv2.morphologyEx(u8(~m), cv2.MORPH_OPEN, disk(8)) > 0; m[s & ~t] = True
        elif c == "line": p = np.int32([[(v[i] * SC - WX) * 16, (v[i + 1] * SC - WY) * 16] for i in range(1, len(v), 2)]); a = u8(m); cv2.polylines(a, [p], False, 1, max(1, round(v[0] * SC)), cv2.LINE_8, 4); m = a > 0
        elif c == "dust": s = shape(v); n, lb = cv2.connectedComponents(u8(m), connectivity=8); inside = np.bincount(lb[s], minlength=n); ok = inside > .7 * np.bincount(lb.ravel(), minlength=n); ok[0] = False; m[ok[lb]] = False
    if any(c == "grain" for c, _ in O): frame_rest(m, zone)
    top, bot = bands(slug, m); staves = slug.endswith("-of-wands") and slug.split("-")[0] in "two three four five six seven eight nine ten".split()
    f, w = colours(F, z["c"], m, 3 if staves else 6)                                                              # staves: narrow red and bare stripes side by side
    if staves: f[f == N["F"]] = 0
    gone = ground(w, m, zone, hue[..., 0]); f[gone] = N["I"]; f = fill(f, gone)
    if top and slug not in ("the-fool", "the-world"): f[:top // 2] = 0
    if bot: f[bot // 2 + 1:] = 0
    for at, U, red, lines in arms:
        ok = np.isin(f, [N["R"], N["P"], N["F"], N["K"], N["G"]]); half = lambda q: np.int32(np.round((np.asarray(q) * SC / 2 - (WX / 2, WY / 2)) * 16)); a = np.zeros(f.shape, np.uint8); cv2.fillPoly(a, [half([at(-.13, 0), at(1.13, 0), at(1.13, 1), at(-.13, 1)])], 1, shift=4); f[(a > 0) & ok] = 0; i = 0
        while i < len(U):
            j = i
            while j < len(U) and red[j] == red[i]: j += 1
            if red[i]: a[:] = 0; u0, u1 = U[i], U[min(j, len(U) - 1)]; cv2.fillPoly(a, [half([at(u0, 0), at(u1, 0), at(u1, 1), at(u0, 1)])], 1, shift=4); f[(a > 0) & ok] = N["R"]
            i = j
    area = np.bincount(w.ravel())
    for c, v in O:
        if ">" in c:                                                                                             # recolour enclosed areas that lie inside the shape
            old, new = c.split(">"); s = shape(v, True); ok = np.bincount(w[s], minlength=len(area)) > .72 * area; ok[0] = False; t = ok[w]
            if old != "*": t &= np.isin(f, [N[x] for x in old])
            f[t] = N[new]
        elif c == "coin":                                                                                        # coin x y r : the whole coin yellow, nothing yellow just outside it
            x, y, r = ring(m, *v); on = shape((x, y, r), True); f[on & np.isin(f, [N["P"], N["F"]])] = N["Y"]; f[shape((x, y, r + 13), True) & ~on & (f == N["Y"])] = 0
        elif c.startswith("paint:"): f[shape(v, True)] = N[c[6]]
        elif c.startswith("drain:"):                                                                             # drain:Y=P x y shape : colour Y that ran into the open area around the point becomes P; other colours stop it, like the lines
            s = shape(v[2:], True); g = cv2.resize(cv2.dilate(u8(m), disk(2)), f.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0; two = np.isin(f, [N[c[6]], N[c[8]]]) & s; lb = cv2.connectedComponents(u8(two & ~g), connectivity=4)[1]; x, y = px(v[0], v[1], SC / 2)
            if lb[y, x]: f[(cv2.dilate(u8(lb == lb[y, x]), disk(2)) > 0) & two & (f == N[c[6]])] = N[c[8]]
            else: print(slug, "drain point lies on a line:", v[:2])
        elif c.startswith("flood:"):                                                                             # flood:P x y shape : the open area around the point, up to the printed lines (gaps up to 2 units count as closed)
            s = shape(v[2:], True); g = cv2.resize(cv2.dilate(u8(m), disk(2)), f.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0; lb = cv2.connectedComponents(u8(s & ~g), connectivity=4)[1]; x, y = px(v[0], v[1], SC / 2)
            if lb[y, x]: f[(cv2.dilate(u8(lb == lb[y, x]), disk(2)) > 0) & s] = N[c[6]]
            else: print(slug, "flood point lies on a line:", v[:2])
        elif c.startswith("swap:"): s = shape(v, True); f[s & (np.isin(f, [N[x] for x in c[5:-2]]) if c[5] != "*" else (f != N["I"]))] = N[c[-1]]      # swap:PF=Y : every pixel of P or F in the shape
    f = fill(f, w == 0) if not any(c.startswith("paint:") for c, _ in O) else fill(f, (w == 0) & ~np.any([shape(v, True) for c, v in O if c.startswith("paint:")], 0))
    say = specks(m, f, ((top + WY) / SC + 6 if top else 48, (bot + WY) / SC - 6 if bot else 1152)); return f, m, say

def smooth_labels(f, s=2.2):
    """Even out the stencil edges that no line covers."""
    best = np.zeros(f.shape, np.float32); out = f.copy()
    for l in np.unique(f): p = G((f == l).astype(np.float32), s); t = p > best; best[t] = p[t]; out[t] = l
    return out

_tr = None
def svg(slug, f, m):
    global _tr
    if _tr is None: os.environ["NODE_NO_WARNINGS"] = "1"; cwd = os.getcwd(); os.chdir(SHARED); _tr = card2svg.Tracer(); os.chdir(cwd)
    H, W = 1440, 840; full = np.zeros((H, W), np.uint8); full[WY // 2:WY // 2 + WH // 2, WX // 2:WX // 2 + WW // 2] = f; x0, x1, y0, y1 = (round(v * 1.2) for v in (58, 642, 34, 1166)); lab = np.zeros_like(full); lab[y0:y1, x0:x1] = full[y0:y1, x0:x1]
    ink = np.zeros((2 * H, 2 * W), np.uint8); ink[WY:WY + WH, WX:WX + WW] = m; a = np.zeros_like(ink); a[2 * y0:2 * y1, 2 * x0:2 * x1] = ink[2 * y0:2 * y1, 2 * x0:2 * x1]; ink = u8(G(a.astype(np.float32), 1.5) > .5); body = []
    order = sorted((l for l in np.unique(lab) if l), key=lambda l: -(lab == l).sum()); rank = np.zeros(8, int); rank[0] = 0; rank[order] = np.arange(1, len(order) + 1); R = rank[lab]; hid = cv2.resize(ink, (W, H), interpolation=cv2.INTER_AREA) > 0
    for i, l in enumerate(order, 1):
        g = cv2.dilate(u8(R == i), np.ones((3, 3), np.uint8), iterations=2) & u8((R >= i) | hid); d, _, _ = card2svg.compact(_tr(g, 10, 1.15, .5), H, 1400 / W); body.append(f'<path fill="{colour.FLAT[colour.NAMES[l]]}" d="{d}"/>') if d else None
    d, _, _ = card2svg.compact(_tr(ink, 24, 1.1, .45), 2 * H, 1400 / (2 * W)); body.append(f'<path fill="{INK}" d="{d}"/>')
    body.append(f'<path fill="none" stroke="{INK}" stroke-width="{2 * FW:g}" d="M116 68h1168v2264H116z"/>'); name = " ".join(x if x == "of" else x.capitalize() for x in slug.split("-"))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 1200"><title>{name}</title><g transform="scale(.5)"><rect width="1400" height="2400" fill="{colour.FLAT["P"]}" rx="56"/>{"".join(body)}</g></svg>\n'

def preview(f, m):
    img = colour.PAL[cv2.resize(f, (WW, WH), interpolation=cv2.INTER_NEAREST)].copy(); img[m] = (28, 26, 31); out = np.full((2880, 1680, 3), colour.PAL[0], np.uint8); out[WY:WY + WH, WX:WX + WW] = img; out[:81] = out[2799:] = colour.PAL[0]; out[:, :139] = out[:, 1541:] = colour.PAL[0]
    cv2.rectangle(out, (139, 82), (1541, 2798), (28, 26, 31), 20); return out

def run(slug):
    cv2.setNumThreads(1); t = time.time(); f, m, say = build(slug); f = smooth_labels(f); cv2.imwrite(f"out/{slug}.png", cv2.resize(preview(f, m), (700, 1200), interpolation=cv2.INTER_AREA)); s = ""
    s = svg(slug, f, m); open(f"out/{slug}.svg", "w", encoding="utf-8", newline="\n").write(s); s = f", {len(s) / 1024:.0f} KB"
    return f"{slug}: {time.time() - t:.1f} s{s}" + (f"  dust {say}" if say else "")
if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    with mp.Pool(int(os.environ.get("PROCS", 6))) as pool:
        for r in pool.imap_unordered(run, sys.argv[1:] or list(base.fits()), chunksize=1): print(r, flush=True)
