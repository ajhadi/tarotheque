"""Straightens the scans of the number cards: the inner edge of the red band becomes the line 27 units from the card edge. python field.py -> field/*.png (1400 x 2400, two pixels per card unit)"""
import cv2, numpy as np, os, sys, multiprocessing as mp; cv2.setNumThreads(1)
from names import PIP
PLAIN = ("three-of-pentacles", "three-of-wands")                                  # these two have no green line
lab = lambda im: cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
def edge(L, side):
    """Inner edge of the red band on one side: (a, b) of position = a + b * t."""
    R = np.rot90(L[..., 1], side); h, w = R.shape; pts = []                             # wanted side on top
    for x in range(int(w * .1), int(w * .9), 6):
        p = cv2.blur(R[:70, x - 3:x + 4], (7, 3)).mean(1); i = int(np.argmax(p[6:60])) + 6; t = (p[i] + np.median(p[45:70])) / 2; j = i
        while j < 69 and p[j] > t: j += 1
        pts.append((x, j - 1 + (p[j - 1] - t) / max(p[j - 1] - p[j], 1e-3)))
    pts = np.array(pts); keep = np.ones(len(pts), bool)
    for _ in range(6): b, a = np.polyfit(pts[keep, 0], pts[keep, 1], 1); d = np.abs(pts[:, 1] - a - b * pts[:, 0]); keep = d < max(1.5, 1.6 * np.median(d))
    return a, b, d[keep].max(), keep.sum()
def field(n):
    im = cv2.imread(f"scan/{n}.jpg"); L = lab(im); h, w = L.shape[:2]; ln = []
    for s in range(4):
        a, b, e, k = edge(L, s); H, W = (h, w) if s % 2 == 0 else (w, h); P = np.array([(0, a), (W, a + b * W)], float)
        for _ in range(s): P = np.stack([(H if _ == -1 else 0) + P[:, 0] * 0 + P[:, 0], P[:, 1]], 1)      # turned back below
        q = []
        for x, y in P:                                                                  # np.rot90(.., s): undo the turn
            if s == 0: q.append((x, y))
            elif s == 1: q.append((w - 1 - y, x))
            elif s == 2: q.append((w - 1 - x, h - 1 - y))
            else: q.append((y, h - 1 - x))
        ln.append((np.array(q), e, k))
    def meet(a, b): (p, q), (r, s) = a, b; d, e = q - p, s - r; t = np.cross(r - p, e) / np.cross(d, e); return p + d * t
    T, R, B, Lf = [l[0] for l in ln]; C = np.float32([meet(T, Lf), meet(T, R), meet(B, R), meet(B, Lf)]); D = np.float32([(27, 27), (673, 27), (673, 1173), (27, 1173)]) * 2 - .5
    A = cv2.getPerspectiveTransform(C, D); o = cv2.warpPerspective(im, A, (1400, 2400), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); yy, xx = np.mgrid[:2400, :1400].astype(np.float32); dx, dy = np.zeros_like(xx), np.zeros_like(xx); off = []
    from plants import paper
    q = lab(o); q = np.dstack([cv2.GaussianBlur(q[..., i], (0, 0), 1.5) for i in range(3)]); g = np.clip(-(q - paper(q))[..., 1] - 3, 0, 8)                       # greenness
    for s in range(4):                                                                  # the thin green line of every side is moved to 40 units from the edge
        t = np.rot90(g, s); h, w = t.shape; X, Y, V = [], [], []
        for x in range(120, w - 120, 60): v = np.convolve(t[56:136, x:x + 60].mean(1), np.ones(5) / 5, "same") * np.exp(-((np.arange(80) - 30) / 26.) ** 2); X.append(x + 30); Y.append(56 + int(np.argmax(v))); V.append(v.max())
        X, Y, V = np.array(X, float) / w - .5, np.array(Y, float), np.array(V); k = V > .25 * np.median(V); c = np.array([np.median(Y[k])])
        for r in (16, 10, 7): m = k & (np.abs(np.polyval(c, X) - Y) < r); c = np.polyfit(X[m], Y[m], 1 if m.sum() > 6 else 0)
        if n in PLAIN or m.mean() < .4: c = np.array([80.])
        pos = np.arange(w) / w - .5; d = np.polyval(c, pos) - 80; off.append((round(float(d[len(d) // 2] / 2), 1), round(float(m.mean()), 2))); d = d[None, :] * np.clip((420 - np.arange(h)) / 340., 0, 1)[:, None] ** 1.5; z = np.rot90(np.repeat(d[:1], h, 0) * 0 + d, -s)
        if s == 0: dy += z
        elif s == 1: dx -= z
        elif s == 2: dy -= z
        else: dx += z
    P = np.linalg.inv(A); X, Y = xx + dx, yy + dy; q = P[2, 0] * X + P[2, 1] * Y + P[2, 2]; o = cv2.remap(im, ((P[0, 0] * X + P[0, 1] * Y + P[0, 2]) / q).astype(np.float32), ((P[1, 0] * X + P[1, 1] * Y + P[1, 2]) / q).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(f"field/{n}.png", o); return n, off
if __name__ == "__main__":
    os.makedirs("field", exist_ok=True)
    with mp.Pool(6) as p:
        for r in p.imap(field, sys.argv[1:] or PIP): print(*r)
