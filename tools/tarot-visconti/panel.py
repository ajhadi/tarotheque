"""Find the four corners of the picture area (inside the light frame line) of the figure cards."""
import cv2, numpy as np, json
from names import FIG
def side(lab, k, a0, a1):
    L = np.rot90(lab[..., 0], k); h, w = L.shape; v = np.median(L[:96, int(w * a0):int(w * a1)], 1); v = np.convolve(v, [.25, .5, .25], "same"); i = next((i for i in range(8, 64) if v[i] < 28), None)
    if i is None: return None
    best = (4, None)
    for j in range(i + 3, min(i + 27, 84)):
        if v[j] >= v[j - 1] and v[j] >= v[j + 1]:
            p = min(v[j] - v[i:j].min(), v[j] - v[j:j + 9].min() + 3)
            if p > best[0]: best = (p, j)
        if v[j] - v[i:j].min() > 24 and v[j + 1] - v[j] < 3: return j if best[1] is None or best[0] < 12 else best[1]
    return best[1]
def line(p, q): return np.cross([*p, 1], [*q, 1])
out = {}
for n in FIG:
    lab = cv2.cvtColor(cv2.imread(f"scan/{n}.jpg").astype(np.float32) / 255, cv2.COLOR_BGR2LAB); H, W = lab.shape[:2]; r = {}
    # np.rot90(k): k=0 top, 1 right, 2 bottom, 3 left. Positions along the side run: top left-right, right top-bottom, bottom right-left, left bottom-top
    s = {}
    for k in range(4):
        vals = [(c, side(lab, k, c - .09, c + .09)) for c in (.12, .24, .36, .64, .76, .88)]; vals = [(c, p) for c, p in vals if p is not None]; s[k] = vals
    out[n] = s; med = {k: np.median([p for _, p in s[k]]) if s[k] else None for k in s}
    print(f"{n:22s}", " | ".join(f"{'TRBL'[k]} " + " ".join(f"{p}" for _, p in s[k]) for k in range(4)))
json.dump({k: {str(a): b for a, b in v.items()} for k, v in out.items()}, open("corners.json", "w"))
