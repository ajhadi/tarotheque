"""The clouds: blue-grey brush strokes in the open sky, read from the scan and drawn as flat shapes in three depths.

The sky itself is a smooth blend of two colours (see build.py). What is darker and bluer than the sky around it is a cloud,
what is darker but not bluer is a stain and is left out.
"""
import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt

import letters
import repair
from flat import FRAME, blur

SLATE, STROKE = "#46587a", "#39445e"        # the colour laid over the sky, and the colour of printed lines inside a cloud
DEPTHS = ((5.5, .19), (11, .25), (18, .33))  # how much darker than the sky on the scan (Lab), and how strongly it is covered
GROUND = 880                                # below this height, in card units, there are no clouds


def wide(a, across, up, scale):
    return cv2.GaussianBlur(a.astype(np.float32), (0, 0), across * scale, sigmaY=up * scale)


def loose(f, hexes, inked, scale):
    """Small pale or bluish areas that lie free in the sky without a printed outline: bits of clouds and stains."""
    lab, out = repair.to_lab(hexes), np.zeros(f.shape, bool)
    mild = (np.hypot(lab[:, 1], lab[:, 2]) < 30) & (lab[:, 0] > 45)
    for v in np.unique(f):
        if not v or not mild[v]:
            continue
        n, parts, stats, _ = cv2.connectedComponentsWithStats((f == v).astype(np.uint8), connectivity=4)
        for i in range(1, n):
            x, y, w, h, size = stats[i]
            if size > 2600 * scale ** 2:
                continue
            box = slice(max(0, y - 3), y + h + 3), slice(max(0, x - 3), x + w + 3)
            me = parts[box] == i
            ring = (cv2.dilate(me.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & ~me
            if (ring & (f[box] == 0) & ~inked[box]).sum() > (.5 if lab[v, 2] < 5 else .7) * ring.sum():
                out[box] |= me
    return out


def open_sky(f, free, scale):
    """The sky without the small areas that lines close off."""
    parts = repair.closed(f, free, scale)
    size, rim = np.bincount(parts.ravel()), np.zeros(f.shape, bool)
    e = round(18 * scale)
    rim[:e] = rim[:, :e] = rim[:, -e:] = True
    good = size > 3500 * scale ** 2
    good[np.unique(parts[rim])] |= size[np.unique(parts[rim])] > 500 * scale ** 2
    good[0] = False
    return good[parts]


def find(card, f, lab, free, inked, blue, scale):
    """A map of the clouds: 0 = none, 1 to 3 = from pale to dark. `blue` is how blue the sky is in every row, from 0 to 1."""
    h, edge = len(f), round(22 * scale)
    use = open_sky(f, free, scale) & (distance_transform_edt(f == 0) > 7 * scale) & (distance_transform_edt(~inked) > 2.2 * scale) & ~letters.boxes(f.shape, card, scale, *FRAME[:2], 9)
    use[:edge] = use[:, :edge] = use[:, -edge:] = False                         # the scan is dark beside its frame
    use[round((GROUND - FRAME[1]) * scale):] = False
    if use.sum() < 2000 * scale ** 2:
        return np.zeros(f.shape, np.uint8)

    def smooth(across, up):
        weight = wide(use, across, up, scale) + 1e-4
        return np.stack([wide(lab[..., k] * use, across, up, scale) / weight for k in range(3)], -1)

    def depth(soft):
        """How much darker and bluer each place is than the lighter sky around it."""
        reach, row = int(35 * scale), np.full((h, 3), np.nan)
        for y in range(0, h, 6):
            near = slice(max(0, y - reach), y + reach)
            there = soft[near][use[near]]
            if len(there) > 350 * scale ** 2:
                row[y] = np.median(there[there[:, 0] >= np.percentile(there[:, 0], 40)], 0)
        known = np.flatnonzero(~np.isnan(row[:, 0]))
        row = np.stack([blur(np.interp(np.arange(h), known, row[known, k]).astype(np.float32)[:, None], 12 * scale)[:, 0] for k in range(3)], 1)
        off = soft - row[:, None]
        light = use & (off[..., 0] > -5)
        weight = blur(light.astype(np.float32), 45 * scale)
        off -= np.stack([blur((off[..., k] * light).astype(np.float32), 45 * scale) / (weight + 1e-4) for k in range(3)], -1) * np.clip(weight / .05, 0, 1)[..., None]
        return np.minimum(-off[..., 0], -4 * off[..., 2])

    high = np.clip(np.interp(np.linspace(0, 1, h), np.linspace(0, 1, len(blue)), blue), 0, 1)[:, None]
    deep = high * depth(smooth(13, 2.4)) + (1 - high) * depth(smooth(5, 1.5))    # long soft strokes in the blue above, smaller ones in the pale sky below
    far, (y, x) = distance_transform_edt(~use, return_indices=True)
    deep = wide(np.where(far < 16 * scale, deep[y, x], 0), 2.2, .9, scale)      # the strokes go on behind the figures
    deep[repair.clear(card, f.shape, scale)] = 0
    out = np.zeros(f.shape, np.uint8)
    for i, (least, _) in enumerate(DEPTHS, 1):
        out[deep > least] = i
    n, parts = cv2.connectedComponents((out > 0).astype(np.uint8), connectivity=4)
    top = np.zeros(n)
    np.maximum.at(top, parts.ravel(), (deep * use).ravel())
    good = (top > 8.5) & (np.bincount(parts[use], minlength=n) > 130 * scale ** 2)
    good[0] = False
    return out * good[parts]


def strokes(ink, f, found, scale):
    """The thin level lines that lie inside a cloud, with sky on both sides."""
    thick = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    thick = cv2.dilate(thick, np.ones((5, 5), np.uint8)) > 0
    big = lambda a: cv2.resize(a.astype(np.float32), ink.shape[::-1], interpolation=cv2.INTER_LINEAR)
    lines = ink & ~thick & (blur(big(f == 0), 6 * scale) > .8) & (blur(big(found > 0), 4 * scale) > .35)
    n, parts, stats, _ = cv2.connectedComponentsWithStats(lines.astype(np.uint8), connectivity=8)
    good = (stats[:, 2] > 1.6 * stats[:, 3]) & (stats[:, 2] > 9 * scale)        # a brush stroke lies flat, the edge of a thing does not
    good[0] = False
    return good[parts]
