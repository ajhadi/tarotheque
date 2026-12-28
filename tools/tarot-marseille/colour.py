"""Colour areas. Every pixel gets one stencil colour; borders prefer to run along the ink lines."""
import cv2, maxflow, numpy as np
NAMES = "PYFRGBKI"                                  # paper, yellow, flesh, red, green, light blue, near black, solid ink
C = {"P": [(86.5, 1.3, 14.8), (84, 1.3, 14.5)], "Y": [(82, .7, 19.6), (78, .8, 20.5), (74, 1, 24), (70, 1.2, 27)],
     "F": [(82, 8.5, 22.5), (80.5, 5, 18.5), (77, 9, 21), (75, 11, 24)], "R": [(58, 36, 28.5), (54, 30, 23), (58, 27, 24.5), (50, 38, 28)],
     "G": [(50, -4.8, -1), (45, -5.5, -2), (40, -5.5, -2.2), (36, -4.8, -2.8)], "B": [(83, -2.2, 8.2), (78, -2.8, 7), (73, -3.4, 5), (66, -3.6, 3), (59, -4, .8)],
     "K": [(35, -.2, .1), (40, -.4, .8), (47, -.9, 1)], "I": [(67, 0, 12.5), (62, .2, 8), (56, .4, 5.5), (62, 2, 15)]}
SD = {"P": (3, 1.7, 2.1), "Y": (3.2, 1.7, 2.3), "F": (3.6, 2.4, 3), "R": (5, 6, 5), "G": (3.2, 1.6, 1.9), "B": (3.6, 1.5, 2.3), "K": (3.6, 1.3, 1.6), "I": (3.6, 1.2, 1.9)}

def potts(D, wr, wd, rounds=2, start=None):
    """Alpha expansion; wr / wd: price of a border to the right / downward neighbour."""
    f = D.argmin(-1) if start is None else start.copy(); h, w, L = D.shape; ids = np.arange(h * w).reshape(h, w)
    sr, sd = np.array([[0, 0, 0], [0, 0, 1], [0, 0, 0]]), np.array([[0, 0, 0], [0, 0, 0], [0, 1, 0]])
    yy, xx = np.indices((h, w)); used = [a for a in range(L) if (f == a).any()]
    for _ in range(rounds):
        changed = 0
        for a in used:
            keep, take = np.take_along_axis(D, f[..., None], 2)[..., 0].copy(), D[..., a].copy(); keep[f == a] = 1e6
            nb = []
            for (dy, dx, wt, st) in ((0, 1, wr, sr), (1, 0, wd, sd)):
                p, q = f[:h - dy, :w - dx], f[dy:, dx:]; ww = wt[:h - dy, :w - dx]
                A, B, Cc = ww * (p != q), ww * (p != a), ww * (q != a)       # both keep; p keeps, q takes; p takes, q keeps
                take[:h - dy, :w - dx] += Cc - A; take[dy:, dx:] += -Cc
                e = np.zeros((h, w)); e[:h - dy, :w - dx] = B + Cc - A; nb.append((e, st))
            m = np.minimum(keep, take); g = maxflow.Graph[float](h * w, 2 * h * w); g.add_grid_nodes((h, w))
            for e, st in nb: g.add_grid_edges(ids, weights=e, structure=st, symmetric=False)
            g.add_grid_tedges(ids, take - m, keep - m); g.maxflow(); s = g.get_grid_segments(ids)
            changed += int((s & (f != a)).sum()); f[s] = a
        if changed < 40: break
    return f

def flat_paper(lab, d):
    """Remove slow changes of the paper tint (yellowed edges, soft stains)."""
    s = cv2.resize(lab, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA); q = cv2.resize(np.clip(d, 0, 1), None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA)
    w = ((s[..., 0] > 80) & (abs(s[..., 1] - 1.6) < 2.6) & (abs(s[..., 2] - 15) < 4) & (q < .12)).astype(np.float32); w[:, :12] = w[:, -12:] = 0; w[:6] = w[-6:] = 0
    k = 9; num = cv2.GaussianBlur((s - np.float32([86.5, 1.3, 14.8])) * w[..., None], (0, 0), k); den = cv2.GaussianBlur(w, (0, 0), k)
    off = num / (den + .06)[..., None]; return lab - cv2.resize(off, (lab.shape[1], lab.shape[0]), interpolation=cv2.INTER_CUBIC)

def clean_colour(lab, d, k):
    """Colour per k x k cell without the ink, averaged inside areas but not across ink lines."""
    h, w = d.shape; H, W = h // k, w // k; wt = np.clip(1 - np.clip(d, 0, 1) / .32, 0, 1) ** 1.5
    wt = np.minimum(wt, cv2.erode(wt, np.ones((3, 3))) + .02).astype(np.float32); f = lambda x: cv2.resize(x[:H * k, :W * k], (W, H), interpolation=cv2.INTER_AREA)
    den = f(wt); num = f(lab * wt[..., None]); c0 = cv2.GaussianBlur(num, (0, 0), 1) / (cv2.GaussianBlur(den, (0, 0), 1)[..., None] + 1e-3)
    bar = f(np.clip(cv2.GaussianBlur(d, (0, 0), 1.2), 0, 1).astype(np.float32))                               # barrier: ink lines
    guide = np.dstack([np.clip(bar * 1.6, 0, 1) * 255, np.clip(c0[..., 1] * 3 + 60, 0, 255), np.clip(c0[..., 2] * 3 + 60, 0, 255), np.clip(c0[..., 0] * 1.5, 0, 255)]).astype(np.float32)
    n = cv2.ximgproc.dtFilter(guide, np.dstack([num, den]).astype(np.float32), 14, 55, mode=cv2.ximgproc.DTF_NC, numIters=3)
    c = n[..., :3] / np.maximum(n[..., 3:], 1e-3); return c, np.clip(den * 1.5, .05, 1), bar

def costs(c, conf, top):
    D = np.stack([np.minimum.reduce([(((c - np.float32(m)) / np.float32(SD[n])) ** 2).sum(-1) / 2 for m in C[n]]) for n in NAMES], -1)
    D -= D.min(-1, keepdims=True); return (np.minimum(D, top) * conf[..., None]).astype(np.float64)

def label(lab, d, k=3, lam=26.0, top=7.0, force=None):
    lab = flat_paper(lab, d); c, conf, bar = clean_colour(lab, d, k); D = costs(c, conf, top); H, W = conf.shape
    if force is not None: force(D)
    s = cv2.dilate(bar, np.ones((3, 3))); price = lambda a, b: lam * np.exp(-5.2 * np.clip(np.maximum(a, b) * 1.5 - .25, 0, 1)) + .12
    wr, wd = np.zeros((H, W)), np.zeros((H, W)); wr[:, :-1] = price(s[:, :-1], s[:, 1:]); wd[:-1] = price(s[:-1], s[1:])
    return potts(D, wr, wd), c, conf

FLAT = {"P": "#f1e3c0", "Y": "#dba443", "F": "#eebb92", "R": "#c9403a", "G": "#4f7f78", "B": "#a9c4c0", "K": "#2f4560", "I": "#8a817c"}
PAL = np.array([[int(FLAT[n][i:i + 2], 16) for i in (5, 3, 1)] for n in NAMES], np.uint8)
