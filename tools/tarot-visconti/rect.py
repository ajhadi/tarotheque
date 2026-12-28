"""Straighten every figure card: picture area -> 446 x 946 (plus a margin of 12), four times as large. big/ is smoothed for cloth and other large parts, fine/ less, for faces and hands."""
import cv2, numpy as np, json, sys, time, multiprocessing as mp
from names import FIG
from smooth import coherent
W, H, M, Z = 446, 946, 12, 4
def corners(n):
    r = json.load(open("corners.json"))[n]; L = {}
    for k in range(4):
        c = np.array([p[0] for p in r[str(k)]]); y = np.array([p[1] for p in r[str(k)]], float); keep = np.abs(y - np.median(y)) < 9; c, y = c[keep], y[keep]
        best = min(((lambda q: (np.minimum(np.abs(np.polyval(q, c) - y), 3).sum(), q))(np.polyfit(c[[i, j]], y[[i, j]], 1)) for i in range(len(c)) for j in range(i + 1, len(c)) if abs(np.polyfit(c[[i, j]], y[[i, j]], 1)[0]) < 14), key=lambda t: t[0], default=(0, [0, np.median(y)]))[1]
        ok = np.abs(np.polyval(best, c) - y) < 2.5; L[k] = np.polyfit(c[ok], y[ok], 1) if ok.sum() > 2 else best
    w, h = 512, 1024; pt = []
    top = lambda x: np.polyval(L[0], x / w) + 2; right = lambda y: w - np.polyval(L[1], y / h) - 3; bot = lambda x: h - np.polyval(L[2], 1 - x / w) - 3; left = lambda y: np.polyval(L[3], 1 - y / h) + 2
    for fx, fy in ((left, top), (right, top), (right, bot), (left, bot)):
        x, y = 256., 512.
        for _ in range(20): x, y = fx(y), fy(x)
        pt.append((x, y))
    return np.float32(pt)
def job(n):
    q = corners(n); im = cv2.imread(f"scan/{n}.jpg"); A = cv2.getPerspectiveTransform(q, np.float32([(M, M), (W + M, M), (W + M, H + M), (M, H + M)]) * Z); up = cv2.warpPerspective(im, A, ((W + 2 * M) * Z, (H + 2 * M) * Z), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    for folder, soft, line in (("big", (14, 3.2), (3, 9, 2.4)), ("fine", (11, 2.6), (1, 6, 1.7))): cv2.imwrite(f"{folder}/{n}.png", np.clip(coherent(cv2.bilateralFilter(up, 0, *soft), *line), 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    return n
if __name__ == "__main__":
    cv2.setNumThreads(1)
    with mp.Pool(5) as p:
        for r in p.imap_unordered(job, sys.argv[1:] or FIG): print(r, flush=True)
