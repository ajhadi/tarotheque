"""The original 1909 card back (Roses & Lilies) -> two-colour SVG."""
import cv2
import numpy as np
from skimage.restoration import denoise_tv_chambolle

import card2svg as c

GRID, S = 1400, 3  # output grid; working scale 2100 px


def edge(mask):
    """Edge of the printed block per row, then an outlier-resistant straight line."""
    y = np.arange(int(mask.shape[0] * 0.08), int(mask.shape[0] * 0.92))
    x = mask[y].argmax(1).astype(float)
    for _ in range(6):
        p = np.polyfit(y, x, 1)
        r = x - np.polyval(p, y)
        k = np.abs(r) < max(1.5, 1.5 * np.median(np.abs(r)))
        y, x = y[k], x[k]
    return p


def cross(v, u):
    y = (u[0] * v[1] + u[1]) / (1 - u[0] * v[0])
    return v[0] * y + v[1], y


def convert(src, dst):
    im = cv2.imread(src)
    red = im[..., 2].astype(np.float32)
    h, w = red.shape
    m = cv2.GaussianBlur(red, (0, 0), 2) < 140
    lf, rt, tp, bt = edge(m), edge(m[:, ::-1]), edge(m.T), edge(m[::-1].T)
    left, right = (lf[0], lf[1]), (-rt[0], w - 1 - rt[1])
    top, bot = (tp[0], tp[1]), (-bt[0], h - 1 - bt[1])
    quad = np.float32([cross(left, top), cross(right, top), cross(right, bot), cross(left, bot)])

    # Straighten the printed block and centre it on the card.
    x0, x1 = 31 * S, 669 * S
    tall = (x1 - x0) * np.linalg.norm(quad[3] - quad[0]) / np.linalg.norm(quad[1] - quad[0])
    y0 = (3600 - tall) / 2
    y1 = y0 + tall
    M = cv2.getPerspectiveTransform(quad, np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]))
    clean = (denoise_tv_chambolle(im[..., 2] / 255.0, weight=0.10) * 255).clip(0, 255).astype(np.uint8)
    soft = cv2.warpPerspective(clean, M, (2100, 3600), flags=cv2.INTER_LANCZOS4, borderValue=235).astype(np.float32)
    soft = cv2.GaussianBlur(soft, (0, 0), 1.5)
    big = cv2.warpPerspective(im, M, (2100, 3600), flags=cv2.INTER_CUBIC, borderValue=(235, 235, 235))
    blue = soft < 156
    frame = np.zeros_like(blue)
    frame[int(y0) - 5:int(y1) + 5, x0 - 5:x1 + 5] = True
    blue = c.drop_small(blue & frame, 130)
    blue = cv2.GaussianBlur(blue.astype(np.float32), (0, 0), 2.0) > 0.5

    # Neutralise the yellowed paper: correct the hue, keep the lightness.
    ink = np.median(big[cv2.erode(blue.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0], 0)[::-1]
    paper = np.median(im[red > 200], 0)[::-1]
    lab = lambda v: cv2.cvtColor(np.float32([[v]]) / 255, cv2.COLOR_RGB2LAB)[0, 0]
    a, b = lab(ink), lab(np.clip(ink * (255 / paper), 0, 255))
    col = cv2.cvtColor(np.float32([[[a[0], (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]]]), cv2.COLOR_LAB2RGB)[0, 0] * 255

    tracer = c.Tracer()
    d = c.compact(tracer(blue, 60, 1.1, 0.9), 3600, GRID / 2100)[0]
    tracer.close()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 1200"><title>Card Back</title><g transform="scale(.5)">'
           f'<rect width="1400" height="2400" rx="56" fill="#fff"/><path fill="{c.hexc(col)}" d="{d}"/></g></svg>\n')
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    return len(svg)
