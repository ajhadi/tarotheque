"""Step 3 (slow, once per card): colour areas, smoothed ink and hue. flat/ -> stage/<card>.npz and .hue.npy"""
import sys, os, time, cv2, numpy as np, multiprocessing as mp
import base, colour
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
WX, WY, WW, WH, K = 128, 72, 1424, 2736, 4                       # window around the frame in the 1680 x 2880 card; label cell size

def unmix(lab, s=1.6):
    """Lightness with the darkening by the stencil colours taken out, so that only printed ink stays dark."""
    L = lab[..., 0]; a, b = G(lab[..., 1], s), G(lab[..., 2], s)
    return L + 1.0 * np.maximum(a - 1.5, 0) + 5.0 * np.maximum(.3 - a, 0) + 1.2 * np.maximum(b - 16, 0) * np.clip(1 - (a - 3) / 4, 0, 1)

def level(u, k, size, soft):
    """Local paper level: closing on a reduced image."""
    s = cv2.resize(G(u, 2.4), None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA)
    c = G(cv2.morphologyEx(s, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size))), soft)
    return cv2.resize(c, (u.shape[1], u.shape[0]), interpolation=cv2.INTER_LINEAR)

def tangent(d, sd, si):
    g = G(d, sd); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    a, b, c = G(gx * gx, si), G(gx * gy, si), G(gy * gy, si); r = np.sqrt((a - c) ** 2 + 4 * b * b); t = .5 * np.arctan2(2 * b, a - c) + np.pi / 2
    return np.cos(t).astype(np.float32), np.sin(t).astype(np.float32), (r / (a + c + 1e-4)).astype(np.float32)

def along(d, tx, ty, coh, sigma, active, step=2.0):
    """Average along the line direction (line integral convolution), only for the active pixels."""
    ys, xs = np.nonzero(active); n = len(ys); N = -(-n // 4096) * 4096; ys, xs = np.resize(ys, N), np.resize(xs, N); sh = lambda v: v[ys, xs].reshape(-1, 4096)
    X, Y = xs.astype(np.float32).reshape(-1, 4096), ys.astype(np.float32).reshape(-1, 4096); vx0, vy0 = sh(tx), sh(ty)
    s = sigma * np.clip((sh(coh) - .15) / .5, .12, 1); acc = sh(d).copy(); tot = np.ones_like(acc); T = np.dstack([d, tx, ty])
    for sg in (1, -1):
        px, py, vx, vy = X.copy(), Y.copy(), vx0 * sg, vy0 * sg
        for i in range(1, int(2 * sigma / step) + 1):
            px += vx * step; py += vy * step; q = cv2.remap(T, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); w = np.exp(-.5 * (i * step / s) ** 2)
            acc += w * q[..., 0]; tot += w; f = np.where(q[..., 1] * vx + q[..., 2] * vy < 0, -1, 1).astype(np.float32); vx, vy = q[..., 1] * f, q[..., 2] * f; m = np.sqrt(vx * vx + vy * vy) + 1e-6; vx, vy = vx / m, vy / m
    out = d.copy(); out[ys, xs] = (acc / tot).ravel(); return out

def run(slug):
    cv2.setNumThreads(1); t = [time.time()]; im = cv2.imread(f"flat/{slug}.png")[WY:WY + WH, WX:WX + WW]; lab = base.to_lab(im)
    u = unmix(lab); p = np.maximum(level(u, 8, 13, 3), 70); du = np.clip((p - u) / (p - 42), -.4, 1.3).astype(np.float32)
    L = lab[..., 0]; bg = level(L, 2, 15, 3); ink = np.interp(bg, [30, 42, 58, 75, 88], [22, 27, 36, 40, 42]); dl = np.clip((bg - L) / np.maximum(bg - ink, 4), -.4, 1.3).astype(np.float32); t.append(time.time())
    f, c, conf = colour.label(lab, G(dl, .8), k=K, lam=20.0); t.append(time.time())
    sw, sh_ = WW * 2 // 3, WH * 2 // 3; dn = lambda x: cv2.resize(x, (sw, sh_), interpolation=cv2.INTER_AREA); up = lambda x: cv2.resize(x, (WW, WH), interpolation=cv2.INTER_CUBIC)
    d3 = dn(du); act = cv2.dilate((G(d3, 1.7) > .14).astype(np.uint8), np.ones((5, 5))) > 0                  # lines are smoothed at 2/3 size: same look, much faster
    e = along(G(d3, 1.05), *tangent(d3, 1.4, 4.0), 4.7, act); e = up(along(e, *tangent(e, 1.1, 3.4), 3.7, act)); t.append(time.time())
    dark = ((f == colour.NAMES.index("G")) | (f == colour.NAMES.index("K"))).astype(np.uint8); h = np.zeros_like(du)
    if dark.any():
        dark = cv2.dilate(cv2.resize(dark, (sw, sh_), interpolation=cv2.INTER_NEAREST), np.ones((7, 7))) > 0
        z = d3 - G(d3, 10.5); y = along(G(z, 1.05), *tangent(z, 1.8, 7.5), 10.0, dark); y[~dark] = 0; h = up(y)
    t.append(time.time())
    q = lambda v: np.clip(v * 150 + 60, 0, 255).astype(np.uint8)
    np.savez(f"stage/{slug}.npz", f=f.astype(np.uint8), c=c.astype(np.float16), e=q(e), h=q(h), dl=q(G(dl, 1.2)), du=q(G(du, 1.2)))
    return f"{slug}: " + " + ".join(f"{b - a:.1f}" for a, b in zip(t, t[1:])) + " s"

def hue(k):
    """Smoothed lightness and hue at half size, used to tell printed black from dark pigment."""
    cv2.setNumThreads(1); im = cv2.imread(f"flat/{k}.png")[WY:WY + WH, WX:WX + WW]; lab = base.to_lab(G(im, 1.0)); s = cv2.resize(lab, (WW // 2, WH // 2), interpolation=cv2.INTER_AREA)
    np.save(f"stage/{k}.hue.npy", np.dstack([G(s, 1.2)]).astype(np.float16)); return k

if __name__ == "__main__":
    os.makedirs("stage", exist_ok=True); names = sys.argv[1:] or list(base.fits())
    with mp.Pool(int(os.environ.get("PROCS", 4))) as pool:
        for r in pool.imap_unordered(run, names, chunksize=1): print(r, flush=True)
        print(len(pool.map(hue, names)), "cards measured")
