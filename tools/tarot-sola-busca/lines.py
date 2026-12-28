"""Finds the printed lines of a card and smooths them along their own direction."""
import cv2
import numpy as np

from flat import blur


def pick(a, x, y, how=cv2.INTER_LINEAR):
    return cv2.remap(a, x, y, how, borderMode=cv2.BORDER_REPLICATE)


def direction(a, fine, wide):
    """The unit vector across the lines at every pixel, and how clear it is, from 0 to 1."""
    a = blur(a, fine)
    gx, gy = cv2.Scharr(a, cv2.CV_32F, 1, 0), cv2.Scharr(a, cv2.CV_32F, 0, 1)
    xx, xy, yy = blur(gx * gx, wide), blur(gx * gy, wide), blur(gy * gy, wide)
    t = .5 * np.arctan2(2 * xy, xx - yy)
    return np.cos(t), np.sin(t), np.sqrt((xx - yy) ** 2 + 4 * xy * xy) / (xx + yy + 1e-6)


def across(a, nx, ny, line, beside):
    """How much darker a line is than what lies beside it. Both widths are standard deviations in pixels."""
    n = round(2.4 * beside)
    t = np.arange(-n, n + 1)
    bell = lambda s: np.exp(-t * t / (2 * s * s)) / np.exp(-t * t / (2 * s * s)).sum()
    y, x = np.mgrid[:a.shape[0], :a.shape[1]].astype(np.float32)
    out = np.zeros_like(a)
    for step, k in zip(t, bell(beside) - bell(line)):
        out += float(k) * pick(a, x + float(step) * nx, y + float(step) * ny)
    return out


def along(a, nx, ny, clear, reach, step=2.0):
    """The mean along the line through every pixel, short where there is no clear direction."""
    h, w = a.shape
    y, x = np.mgrid[:h, :w].astype(np.float32)
    out, total = a.copy(), np.ones_like(a)
    length = reach * (.25 + .75 * clear)
    for way in (1, -1):
        px, py, dx, dy = x.copy(), y.copy(), -ny * way, nx * way
        for k in range(1, int(2 * reach / step) + 1):
            px += dx * step
            py += dy * step
            g = np.exp(-(k * step) ** 2 / (2 * length ** 2))
            out += g * pick(a, px, py)
            total += g
            tx, ty = pick(-ny, px, py, cv2.INTER_NEAREST), pick(nx, px, py, cv2.INTER_NEAREST)
            turn = np.where(tx * dx + ty * dy < 0, -1, 1).astype(np.float32)
            dx, dy = tx * turn, ty * turn
    return out / total


def darkness(bgr):
    """The logarithm of the light, so that a line counts the same on pale and on dark paint."""
    linear = np.where(bgr <= .04045, bgr / 12.92, ((bgr + .055) / 1.055) ** 2.4).astype(np.float32)
    return np.log(linear @ np.float32([.0722, .7152, .2126]) + .015)


def strength(dark):
    """How strongly every pixel belongs to a printed line."""
    nx, ny, clear = direction(dark, 1.8, 5.0)
    thin = along(across(dark, nx, ny, 1.35, 2.8), nx, ny, clear, 7)
    nx, ny, clear = direction(dark, 3.0, 8.0)
    thick = along(across(dark, nx, ny, 3.2, 6.4), nx, ny, clear, 9)
    return np.maximum(thin, .85 * thick)


def parts_of(mask, force):
    """The separate parts of a mask with their box and size, and the strongest point of each."""
    n, parts, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    best = np.zeros(n)
    np.maximum.at(best, parts.ravel(), force.ravel())
    return parts, stats, best


def ink(force, low=.05, high=.12, part=.46):
    """The lines as a mask. A line is cut where it fades, and short weak ticks are left out."""
    a = blur(force, .7)
    peak = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    parts, stats, best = parts_of(a > np.maximum(low, part * peak), force)
    long = np.hypot(stats[:, 2], stats[:, 3])
    good = (stats[:, 4] >= 45) & (((long > 90) & (best > high)) | ((long > 34) & (best > .19)) | (best > .28))
    good[0] = False
    return good[parts]


def barrier(force):
    """Every line that may be an outline, the weak ones too. The sky stops at them."""
    parts, stats, _ = parts_of(blur(force, .8) > .034, force)
    good = (stats[:, 4] >= 70) & (np.hypot(stats[:, 2], stats[:, 3]) > 24)
    good[0] = False
    return good[parts]


def signs(dark, zone, low=.2, high=.5):
    """Small dark signs on a plain ground, such as letters and numerals. Curves stay whole because nothing is smoothed along a line."""
    force = blur(dark, 7) - blur(dark, .9)
    parts, stats, best = parts_of((force > low) & zone, force)
    big = (stats[:, 4] >= 120) & (stats[:, 4] <= 2600) & (best > high)
    big[0] = False
    near = cv2.dilate(big[parts].astype(np.uint8), np.ones((71, 71), np.uint8)) > 0       # dots count only beside a letter
    dots = (stats[:, 4] >= 40) & (stats[:, 4] < 120) & (best > high) & (np.bincount(parts[near], minlength=len(big)) > 0)
    dots[0] = False
    return (big | dots)[parts]


def without_rim(mask, edge, depth=17):
    """Leaves out what only runs along the frame line: the ragged edge of the old one."""
    n, parts, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    h, w = mask.shape
    x0, y0, x1, y1 = stats[:, 0], stats[:, 1], stats[:, 0] + stats[:, 2], stats[:, 1] + stats[:, 3]
    e = edge + depth
    bad = (x1 < e) | (y1 < e) | (x0 > w - e) | (y0 > h - e)
    bad[0] = True
    return ~bad[parts]
