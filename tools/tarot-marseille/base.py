"""Step 2: straighten every card on its printed frame and give the paper one colour. cards/ -> flat/"""
import functools, json, multiprocessing as mp, os, sys
import cv2, numpy as np
S = 2.4                                   # working pixels per card unit (card = 700 x 1200 units)
MX, MY = 58, 34                           # margins around the frame, in card units
CW, CH = round(700 * S), round(1200 * S)
X0, X1, Y0, Y1 = MX * S, (700 - MX) * S, MY * S, (1200 - MY) * S
PAPER = np.array([84.0, 1.5, 16.0])       # every card is brought to this paper colour (Lab)

@functools.lru_cache
def fits(): return json.load(open("frames.json"))

def smooth_line(pos, wgt, lam):
    """Whittaker smoother: a gentle curve through weighted points."""
    n = len(pos); D = np.diff(np.eye(n), 2, axis=0)
    return np.linalg.solve(np.diag(wgt + 1e-3) + lam * D.T @ D, (wgt + 1e-3) * pos)

def bend(g, fit, n=140):
    """Follow the printed frame line on the left side of g; returns x at n points from top to bottom."""
    H = g.shape[0]; ys = np.linspace(0, H - 1, n); line = np.polyval(fit, ys)
    z = cv2.GaussianBlur(g[:, :int(line.max()) + 60], (0, 0), sigmaX=2.5, sigmaY=8)
    ridge = np.minimum(np.roll(z, 14, 1), np.roll(z, -14, 1)) - z
    pos, w = line.copy(), np.zeros(n)
    for i, (y, x) in enumerate(zip(ys, line)):
        a = max(int(x) - 13, 2); r = ridge[int(y), a:int(x) + 14]
        if len(r) and r.max() > 12: pos[i], w[i] = a + r.argmax(), min(r.max(), 40) / 40
    return smooth_line(np.where(w > 0, pos, line), np.where(w > 0, w, .15), 60)

def straighten(slug, only_map=False):
    im = cv2.imread(f"cards/{slug}.png"); H, W = im.shape[:2]; l, r, t, b = fits()[slug]["fit"]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); n = 140
    L, R = bend(g, l), W - 1 - bend(g[:, ::-1], r); T, B = bend(g.T, t), H - 1 - bend(g[::-1].T, b)
    v = np.linspace(0, H - 1, n); u = np.linspace(0, W - 1, n)
    def corner(X, Y):                                                   # where a side curve meets a top/bottom curve
        x = X[n // 2]; y = Y[n // 2]
        for _ in range(8): y = np.interp(x, u, Y); x = np.interp(y, v, X)
        return np.array([x, y])
    tl, tr, bl, br = corner(L, T), corner(R, T), corner(L, B), corner(R, B)
    gu = (np.arange(CW) + .5 - X0) / (X1 - X0); gv = (np.arange(CH) + .5 - Y0) / (Y1 - Y0)
    def curve(p, q, fixed, k, s):                                       # side as a function of 0..1 between two corners
        a = p[k] + (q[k] - p[k]) * s; c = np.interp(a, v if k else u, fixed); out = np.empty((len(s), 2)); out[:, k] = a; out[:, 1 - k] = c
        lin = p[None] + (q - p)[None] * s[:, None]; m = (s < 0) | (s > 1); out[m] = lin[m]; return out
    Tu, Bu, Lv, Rv = curve(tl, tr, T, 0, gu), curve(bl, br, B, 0, gu), curve(tl, bl, L, 1, gv), curve(tr, br, R, 1, gv)
    U, V = gu[None, :, None], gv[:, None, None]
    P = (1 - V) * Tu[None] + V * Bu[None] + (1 - U) * Lv[:, None] + U * Rv[:, None] - ((1 - U) * (1 - V) * tl + U * (1 - V) * tr + (1 - U) * V * bl + U * V * br)
    P = P.astype(np.float32)
    if only_map: return P, im.shape
    return cv2.remap(im, P[..., 0], P[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def to_lab(bgr): return cv2.cvtColor(np.clip(bgr, 0, 255).astype(np.float32) / 255, cv2.COLOR_BGR2LAB)

def even_paper(bgr):
    """Scale the channels so that the bare paper gets the same colour on every card."""
    s = cv2.resize(bgr, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)[20:-20, 20:-20].reshape(-1, 3).astype(np.float32)
    lab = to_lab(s[None])[0]; m = (lab[:, 0] > 55) & (abs(lab[:, 1] - 4) < 8) & (lab[:, 2] > 5)
    q = lab[m]; h, e = np.histogramdd(q, bins=(40, 16, 24), range=((55, 95), (-4, 12), (4, 28)))
    h = cv2.GaussianBlur(h.reshape(40, -1).astype(np.float32), (1, 3), 0).reshape(h.shape); k = np.unravel_index(h.argmax(), h.shape)
    c = np.array([e[i][k[i]] + (e[i][1] - e[i][0]) / 2 for i in range(3)])
    near = np.linalg.norm((q - c) * (.6, 1, 1), axis=1) < 5; paper = np.median(s[m][near], 0)
    want = cv2.cvtColor(np.float32([[PAPER]]), cv2.COLOR_LAB2BGR)[0, 0] * 255
    return np.clip(bgr.astype(np.float32) * (want / paper), 0, 255), c

def work(k):
    cv2.setNumThreads(1); cv2.imwrite(f"flat/{k}.png", even_paper(straighten(k))[0].round().astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return k

if __name__ == "__main__":
    os.makedirs("flat", exist_ok=True)
    with mp.Pool(6) as p: print(len(p.map(work, sys.argv[1:] or list(fits()))), "cards straightened")
