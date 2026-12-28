"""Finds the painted plants of a number card in field/*.png: leaves and stems in three greens, blue, red. Labels: 0 paper, 1 dark green, 2 green, 3 light green, 4 blue, 5 red, 6 dark (gold, ink)."""
import cv2, numpy as np, sys, os
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); u8 = lambda m: m.astype(np.uint8); disk = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
PAL = {0: "#efe3c2", 1: "#33602f", 2: "#4c7f3c", 3: "#7aa04e", 4: "#2f4486", 5: "#c0573c", 6: "#8a6a30"}
def paper(lab):
    """Local colour of the bare card (worked out on a quarter-size copy)."""
    h, w = lab.shape[:2]; t = cv2.resize(lab, (w // 4, h // 4), interpolation=cv2.INTER_AREA); L, a, b = [t[..., i] for i in range(3)]; ok = (L > np.percentile(L, 55)) & (a > -9) & (b > 8)
    for _ in range(3):
        v = G(ok.astype(np.float32), 11) + 1e-3; p = np.dstack([G(t[..., i] * ok, 11) / v for i in range(3)]); d = t - p; ok = (np.abs(d[..., 0]) < 7) & (np.abs(d[..., 1]) < 4.5) & (np.abs(d[..., 2]) < 8)
    return cv2.resize(p, (w, h), interpolation=cv2.INTER_CUBIC)
def stored(n, k=1.0):
    """labels() with its result kept on disk."""
    f = f"lab/{n}_{k:g}.npz"
    if os.path.exists(f): z = np.load(f); return z["q"], z["d"].astype(np.float32)
    os.makedirs("lab", exist_ok=True); q, _, d = labels(n, k); np.savez_compressed(f, q=q, d=d[..., 0].round().astype(np.int8)); return q, d[..., 0]
def labels(n, k=1.0, lam=5.0):
    im = cv2.imread(f"field/{n}.png"); lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); lab = np.dstack([G(lab[..., i], 1.6) for i in range(3)]); p = paper(lab); d = (lab - p) / np.maximum(p[..., :1] / 85, .5); dL, da, db = d[..., 0], d[..., 1], d[..., 2]
    green = np.minimum(-da - 5.5 * k, 14) + np.clip(-dL - 6, -6, 6) * .5; blue = np.minimum(-db - 15 * k, 20) + np.clip(-dL - 16, -10, 8) * .6; red = np.minimum(da - 11 * k, 14) - np.clip(-dL - 40, 0, 20) + np.clip(db + 8, -20, 0) * .4; dark = np.clip(-dL - 40, -20, 20) * .8 - np.maximum(-da, 0)
    if n == "three-of-wands": green = np.minimum(-dL - 8.5, 16) - 1.5 * np.maximum(da - 6, 0) - 1.2 * np.maximum(-db - 14, 0); dark = np.clip(-dL - 46, -20, 20) * .8      # its greens have turned brown
    s = np.dstack([np.zeros_like(green), green, blue, red, dark]); cur = s.argmax(-1)
    for _ in range(3): s2 = np.dstack([s[..., i] + lam * 2.2 * G((cur == i).astype(np.float32), 2.6) for i in range(5)]); cur = s2.argmax(-1)
    g = cur == 1; free = np.isin(cur, (0, 1)); weak = u8((np.minimum(-da - 2.6 * k, 14) + np.clip(-dL - 2, -6, 6) * .35 > 0) & free); n, lb, st, _ = cv2.connectedComponentsWithStats(weak); hit = np.zeros(n, bool); hit[np.unique(lb[g])] = True; hit[0] = False      # faint stems count where they hang on strong green
    g |= (weak > 0) & hit[lb]; out = np.zeros(g.shape, np.uint8); out[cur == 2] = 4; out[cur == 3] = 5; out[cur == 4] = 6
    v = G(dL, 1.5); t1, t2 = np.percentile(v[g], (38, 80)) if g.any() else (0, 0); out[g] = np.where(v[g] < t1, 1, np.where(v[g] < t2, 2, 3)); return out, im, d
def job(n): cv2.setNumThreads(1); stored(n); return n
if __name__ == "__main__":
    import multiprocessing as mp; from names import PIP
    with mp.Pool(6) as p:
        for r in p.imap_unordered(job, sys.argv[1:] or PIP): print(r, flush=True)
