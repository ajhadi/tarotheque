"""Draws the shadows of a card as fine parallel strokes, the way they are engraved on the original prints."""
import cv2
import numpy as np

from flat import blur
from lines import across, along

SLANT = 55                               # degrees above the horizon, where the scan does not show the direction


def stroke_direction(dark, force):
    """The unit vector across the strokes. It follows the traces of the original strokes where the scan shows them."""
    fine = (blur(dark, 1.0) - blur(dark, 3.0)) / (1 + (force / .045) ** 2)       # outlines do not count
    gx, gy = cv2.Scharr(fine, cv2.CV_32F, 1, 0), cv2.Scharr(fine, cv2.CV_32F, 0, 1)
    xx, xy, yy = (blur(v, 14) for v in (gx * gx, gx * gy, gy * gy))
    s, t = xx + yy + 1e-9, np.deg2rad(90 - SLANT)
    xx, xy, yy = xx / s + .12 * np.cos(t) ** 2, xy / s + .12 * np.cos(t) * np.sin(t), yy / s + .12 * np.sin(t) ** 2
    t = .5 * np.arctan2(2 * xy, xx - yy)
    return np.cos(t).astype(np.float32), np.sin(t).astype(np.float32)


def stroke_wave(nx, ny, seed, period=6.0):
    """Evenly spaced waves along a direction, from -1 to 1. Repeated smoothing pulls them out of random noise."""
    p = blur(np.random.default_rng(seed).standard_normal(nx.shape).astype(np.float32), 1.0)
    clear = np.ones_like(p)
    for _ in range(5):
        p = along(across(p, nx, ny, period / 6, period / 3.47), nx, ny, clear, 11)
        p = np.tanh(2.2 * p / p.std())
    return p / np.sqrt(2 * blur(p * p, period) + 1e-6)


def strokes(dark, force, cover, seed, size):
    """The strokes as a mask of the given size. `cover` is the share of the paper that they hide, from 0 to .5."""
    wave = cv2.resize(stroke_wave(*stroke_direction(dark, force), seed), size, interpolation=cv2.INTER_CUBIC)
    cover = cv2.resize(blur(cover.astype(np.float32), 3.0) * (cover > 0), size, interpolation=cv2.INTER_LINEAR)
    return (wave > np.cos(np.pi * np.clip(cover, 0, .5))) & (cover > .07)


def as_curves(mask, wave_cut=26):
    """Every simple stroke as (start, bend, end, width) in pixels, and a mask of what is no simple stroke."""
    found, rest = [], mask.astype(np.uint8)
    y, x = np.mgrid[:mask.shape[0], :mask.shape[1]]
    t = np.deg2rad(SLANT)
    cuts = ((x * np.cos(t) - y * np.sin(t)) % wave_cut) < 1.5
    for again in (False, True):
        if again:
            rest[cuts] = 0                                             # strokes that run together are cut into short ones
        n, parts, stats, centre = cv2.connectedComponentsWithStats(rest, connectivity=8)
        py, px = np.nonzero(parts)
        k = parts[py, px]
        size = np.maximum(stats[:, 4], 1).astype(float)
        mean = lambda v: np.bincount(k, v, n) / size
        dx, dy = px - centre[k, 0], py - centre[k, 1]
        t = .5 * np.arctan2(2 * mean(dx * dy), mean(dx * dx) - mean(dy * dy))
        ux, uy = np.cos(t), np.sin(t)
        s, r = dx * ux[k] + dy * uy[k], dy * ux[k] - dx * uy[k]
        low, high = np.zeros(n), np.zeros(n)
        np.minimum.at(low, k, s)
        np.maximum.at(high, k, s)
        length = high - low + 1
        m2, m3, m4 = mean(s ** 2), mean(s ** 3), mean(s ** 4)
        one, zero = np.ones(n), np.zeros(n)
        system = np.stack([np.stack([one, zero, m2], 1), np.stack([zero, m2, m3], 1), np.stack([m2, m3, m4], 1)], 1) + np.eye(3) * 1e-3
        a, b, c = np.linalg.solve(system, np.stack([zero, zero, mean(r * s * s)], 1)[..., None])[..., 0].T
        off = np.sqrt(mean((r - a[k] - b[k] * s - c[k] * s * s) ** 2) * 12)       # the width, when the edges are parallel
        width = size / length
        simple = (length > 9) & (off < 1.45 * width + .6) & (length > 1.6 * width)
        simple[0] = False
        low, high = low - .5 * again, high + .5 * again
        curve = lambda v: a + b * v + c * v * v
        place = lambda v, w: np.stack([centre[:, 0] + v * ux - w * uy, centre[:, 1] + v * uy + w * ux], 1)
        bend = curve(low) + (b + 2 * c * low) * (high - low) / 2
        found.append(np.concatenate([place(low, curve(low)), place((low + high) / 2, bend), place(high, curve(high)), width[:, None]], 1)[simple])
        rest = (rest > 0) & ~simple[parts]
        rest = rest.astype(np.uint8)
    n, parts, stats, _ = cv2.connectedComponentsWithStats(rest, connectivity=8)
    keep = stats[:, 4] > 40
    keep[0] = False
    return np.concatenate(found), keep[parts]


def curve_path(curves, scale, shift):
    """Curves as one path of short relative steps, sorted so that neighbours follow each other."""
    q = np.round((curves[:, :6] + np.tile(shift, 3)) * scale).astype(int)
    q = q[np.lexsort((q[:, 0], q[:, 1] // 60))]
    out, x, y = [], 0, 0
    text = lambda v: "".join(str(a) if i == 0 or a < 0 else f" {a}" for i, a in enumerate(v))
    for x0, y0, bx, by, x1, y1 in q.tolist():
        out.append("m" + text((x0 - x, y0 - y)) + "q" + text((bx - x0, by - y0, x1 - x0, y1 - y0)))
        x, y = x1, y1
    return "M0 0" + "".join(out) if out else ""
