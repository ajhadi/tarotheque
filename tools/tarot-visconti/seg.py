"""First guess of the painted parts: colour model of the gold (taken from the rosette bands) against everything else, then a graph cut."""
import cv2, numpy as np, sys, maxflow, multiprocessing as mp
from names import FIG
W, H, M = 446, 946, 12; G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
def gmm(x, k, seed=1):
    cv2.setRNGSeed(seed); em = cv2.ml.EM_create(); em.setClustersNumber(k); em.setCovarianceMatrixType(cv2.ml.EM_COV_MAT_GENERIC); em.setTermCriteria((3, 60, 1e-3)); em.trainEM(x.astype(np.float32)); m, c, w = em.getMeans(), em.getCovs(), em.getWeights()[0]
    inv = [np.linalg.inv(q + np.eye(3) * 2) for q in c]; ld = [np.linalg.slogdet(q + np.eye(3) * 2)[1] for q in c]
    return lambda v: -np.logaddexp.reduce([np.log(w[i] + 1e-9) - .5 * (np.einsum("...i,ij,...j->...", v - m[i], inv[i], v - m[i]) + ld[i]) for i in range(k)])
def seg(n):
    b = cv2.imread(f"big/{n}.png"); b = cv2.resize(b, ((W + 2 * M) * 2, (H + 2 * M) * 2), interpolation=cv2.INTER_AREA); lab = cv2.cvtColor(b.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); s = np.dstack([G(lab[..., i], 2.2) for i in range(3)]); h, w = s.shape[:2]
    band = np.zeros((h, w), bool); u = lambda v: int((v + M) * 2); band[u(8):u(640), u(5):u(34)] = True; band[u(8):u(640), u(412):u(441)] = True; band[u(6):u(32), u(5):u(441)] = True
    L, A, B = s[..., 0], s[..., 1], s[..., 2]; hue = np.degrees(np.arctan2(B, A)); C = np.hypot(A, B); like = (hue > 42) & (hue < 112) & (L < 50) & (C > 5) | (L < 12) & (C < 9); g = s[band & like]
    rng = np.random.default_rng(1); g = g[rng.choice(len(g), min(9000, len(g)), False)]; eg = gmm(g, 4)(s); far = eg > 13; far[:u(0)] = far[u(H):] = False; far[:, :u(0)] = far[:, u(W):] = False
    p = s[far]; p = p[rng.choice(len(p), min(16000, len(p)), False)]; ep = gmm(p, 10)(s); d = np.clip(eg - ep, -9, 9)                       # positive = painted
    e = np.exp(-(np.linalg.norm(np.diff(s, axis=1, append=s[:, -1:]), axis=-1) ** 2) / 18), np.exp(-(np.linalg.norm(np.diff(s, axis=0, append=s[-1:]), axis=-1) ** 2) / 18)
    gr = maxflow.Graph[float](); ids = gr.add_grid_nodes((h, w)); gr.add_grid_edges(ids, 4 * e[0] + .8, np.array([[0, 0, 0], [0, 0, 1], [0, 0, 0]]), True); gr.add_grid_edges(ids, 4 * e[1] + .8, np.array([[0, 0, 0], [0, 0, 0], [0, 1, 0]]), True); gr.add_grid_tedges(ids, np.maximum(d, 0), np.maximum(-d, 0)); gr.maxflow(); m = ~gr.get_grid_segments(ids)
    m = m.astype(np.uint8)
    for v, a in ((1, 260), (0, 160)):
        k, lb, st, _ = cv2.connectedComponentsWithStats((m == v).astype(np.uint8), connectivity=4); bad = st[:, 4] < a; bad[0] = False; m[bad[lb]] = 1 - v
    cv2.imwrite(f"mask/{n}.png", m * 255); return b, m
def job(n): seg(n); return n
if __name__ == "__main__":
    cv2.setNumThreads(1)
    with mp.Pool(5) as p:
        for r in p.imap_unordered(job, sys.argv[1:] or FIG): print(r, flush=True)
