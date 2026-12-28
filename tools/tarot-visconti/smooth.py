"""Smooths a picture along its own lines, so that brush strokes stay and grain goes."""
import cv2, numpy as np
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
def coherent(img, it=3, S=4, sig=2.2):
    """Smooth along the local line direction (line integral of a tensor field), keep edges across it."""
    im = img.astype(np.float32)
    for _ in range(it):
        lab = cv2.cvtColor(im / 255, cv2.COLOR_BGR2LAB); J = [0, 0, 0]
        for c in range(3):
            gx, gy = cv2.Sobel(lab[..., c], cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(lab[..., c], cv2.CV_32F, 0, 1, ksize=3)
            J[0] = J[0] + gx * gx; J[1] = J[1] + gx * gy; J[2] = J[2] + gy * gy
        a, b, c = (G(j, sig * 1.6) for j in J); th = .5 * np.arctan2(2 * b, a - c) + np.pi / 2; vx, vy = np.cos(th), np.sin(th)
        coh = np.sqrt((a - c) ** 2 + 4 * b * b) / (a + c + 1e-3)
        h, w = th.shape; yy, xx = np.mgrid[:h, :w].astype(np.float32); acc = im.copy(); wsum = np.ones((h, w), np.float32)
        for sgn in (1, -1):
            px, py = xx.copy(), yy.copy(); dx, dy = vx * sgn, vy * sgn
            for k in range(1, S + 1):
                px += dx; py += dy; g = np.exp(-(k / S) ** 2 * 1.4) * coh; acc += cv2.remap(im, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * g[..., None]; wsum += g
                nx, ny = cv2.remap(vx, px, py, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE), cv2.remap(vy, px, py, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); s = np.sign(nx * dx + ny * dy); s[s == 0] = 1; dx, dy = nx * s, ny * s
        im = acc / wsum[..., None]
    return im
