"""Card scan -> two-layer SVG: flat colour areas below, ink lines on top."""
import argparse
import gzip
import os
import re
import struct
import subprocess
import time

import cv2
import numpy as np

VB_W, VB_H = 700, 1200
CORNER = 28  # card corner radius: 84 px on a 2100 px wide scan

# Per-card retouching, in 700x1200 coordinates.
#   dust: dust specks in the line layer (x, y)
#   heal: paper stains in the colour layer (x, y, radius)
#   fine: small details in solid print areas (x, y, radius)
#   flat: blotchy areas to even out (a point inside the area, radius, colour difference limit)
#   soft: merge limit for faint colour edges (default 7, lower keeps more gradation)
TOUCH = {
    "ace-of-cups": dict(heal=[(178, 1129, 7), (194, 949, 7)], dust=[(398, 77)]),
    "ace-of-pentacles": dict(heal=[(321, 249, 14), (328, 262, 9)], dust=[(290, 51)]),
    "ace-of-wands": dict(heal=[(292, 530, 8)]),
    "eight-of-cups": dict(heal=[(431, 571, 9)], dust=[(103, 66), (458, 872)]),
    "five-of-swords": dict(dust=[(355, 142)]),
    "five-of-wands": dict(soft=3),
    "four-of-cups": dict(heal=[(116, 423, 10)], dust=[(63, 134)]),
    "king-of-pentacles": dict(heal=[(563, 314, 12)]),
    "king-of-swords": dict(dust=[(385, 941)]),
    "nine-of-cups": dict(heal=[(140, 926, 11)], dust=[(243, 511)]),
    "page-of-wands": dict(heal=[(386, 818, 9)]),
    "queen-of-cups": dict(heal=[(438, 425, 16), (396, 408, 8), (218, 284, 9)]),
    "queen-of-pentacles": dict(heal=[(232, 417, 8)]),
    "queen-of-swords": dict(dust=[(610, 578)]),
    "seven-of-wands": dict(dust=[(272, 77)]),
    "six-of-swords": dict(dust=[(408, 713)]),
    "strength": dict(heal=[(581, 646, 12)]),
    "ten-of-cups": dict(heal=[(342, 1076, 8), (350, 1088, 9), (362, 1103, 9), (372, 1114, 10), (382, 1126, 10), (391, 1139, 10)], soft=3),
    "ten-of-swords": dict(heal=[(282, 775, 9)]),
    "the-chariot": dict(fine=[(430, 505, 14)]),
    "the-emperor": dict(flat=[(60, 200, 190, 36), (640, 200, 200, 36), (200, 60, 170, 36), (500, 60, 170, 36)]),
    "the-fool": dict(dust=[(646, 376)]),
    "the-hierophant": dict(heal=[(328, 502, 13)]),
    "the-lovers": dict(flat=[(350, 960, 200, 24)]),
    "the-moon": dict(heal=[(219, 136, 11)], dust=[(156, 505)]),
    "three-of-cups": dict(dust=[(501, 834)]),
    "three-of-wands": dict(heal=[(605, 970, 13)]),
}


class Tracer:
    """Potrace WASM in a separate Node process."""

    def __init__(self):
        self.p = subprocess.Popen(["node", "npm/tracer.mjs"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def __call__(self, mask, turd, alphamax, tol):
        h, w = mask.shape
        self.p.stdin.write(struct.pack("<5d", w, h, turd, alphamax, tol))
        self.p.stdin.write(np.ascontiguousarray(mask, np.uint8).tobytes())
        self.p.stdin.flush()
        n = struct.unpack("<I", self.p.stdout.read(4))[0]
        return self.p.stdout.read(n).decode()

    def close(self):
        self.p.stdin.close()
        self.p.wait()


def load(src):
    im = cv2.imread(src, cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 4:
        a = im[..., 3:].astype(np.float32) / 255
        im = (im[..., :3] * a + 255 * (1 - a)).round().astype(np.uint8)
    return im


def to_lab(bgr):
    return cv2.cvtColor(bgr.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)


def drop_small(mask, min_area):
    """Remove specks and holes smaller than min_area pixels."""
    m = mask.astype(np.uint8)
    for v in (1, 0):
        n, lab, st, _ = cv2.connectedComponentsWithStats((m == v).astype(np.uint8), connectivity=8 if v else 4)
        small = st[:, cv2.CC_STAT_AREA] < min_area
        small[0] = False
        m[small[lab]] = 1 - v
    return m.astype(bool)


def ink_mask(lab, bias, min_area):
    """Adaptive threshold: halfway between the ink and the colour around it."""
    L = lab[..., 0]
    h, w = L.shape
    small = cv2.resize(L, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    bg = cv2.dilate(cv2.medianBlur(small, 5), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    bg = cv2.resize(cv2.GaussianBlur(bg, (0, 0), 5), (w, h), interpolation=cv2.INTER_LINEAR)
    ink = float(np.percentile(L[::4, ::4], 1))
    thr = ink + (np.clip(bg, 45, 85) - ink) * bias
    # A black line always has a dark core nearby; deep red (flowers, skin hatching) does not.
    a, b = (cv2.GaussianBlur(lab[..., i], (0, 0), 1.2) for i in (1, 2))
    core = L < ink + np.where((a > 28) & (a > 0.6 * b), 16, 27)
    near = cv2.dilate(core.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    return drop_small((L < thr) & near, min_area)


def fill_from_neighbours(img, hole):
    """Fill hole pixels with the value of the nearest pixel that is not a hole."""
    _, lab = cv2.distanceTransformWithLabels(hole.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    keep = ~hole
    lut = np.zeros((lab.max() + 1,) + img.shape[2:], img.dtype)
    lut[lab[keep]] = img[keep]
    return lut[lab]


def margin_mask(ink):
    """White margin outside the frame. The line is located per row/column; gaps in it are bridged with a median."""
    out = np.zeros(ink.shape, bool)
    for turn in range(4):
        m = np.rot90(ink, turn)
        view = np.rot90(out, turn)
        h, w = m.shape
        zone = m[:, : int(0.085 * min(h, w))]
        hit = zone.any(1)
        pos = np.where(hit, zone.argmax(1), 0).astype(np.float32)
        rows = np.flatnonzero(hit)
        base = np.median(pos[hit])
        good = hit & (np.abs(pos - base) < 36)
        pos = np.interp(np.arange(h), np.flatnonzero(good), pos[good])
        step = 6
        pad = np.pad(pos[::step], 40, mode="edge")
        med = np.median(np.lib.stride_tricks.sliding_window_view(pad, 81), axis=1)[: len(pos[::step])]
        med = np.interp(np.arange(h), np.arange(len(med)) * step, med)
        pos = np.where(np.abs(pos - med) <= 9, pos, med)
        view |= np.arange(w)[None] < (pos + 3)[:, None]
    return out, out.mean()


def regions(labels, lab, known, limit):
    """Split the labels into areas bounded by ink lines, merge faint edges, then give each area its mean colour."""
    h, w = labels.shape
    reg = np.zeros((h, w), np.int32)
    total = 0
    for i in np.unique(labels):
        n, comp = cv2.connectedComponents(((labels == i) & known).astype(np.uint8), connectivity=4)
        reg[comp > 0] = comp[comp > 0] + total
        total += n
    reg = fill_from_neighbours(reg, reg == 0)
    cnt = np.bincount(reg[known], minlength=total + 1).astype(float)
    tot = np.stack([np.bincount(reg[known], lab[..., c][known], minlength=total + 1) for c in range(3)], 1)

    soft = cv2.GaussianBlur(lab, (0, 0), 1.5)
    step = 4
    A, B, D, P, Q = [], [], [], [], []
    for dy, dx in ((0, 1), (1, 0)):
        r0, r1 = reg[: h - dy, : w - dx], reg[dy:, dx:]
        y, x = np.nonzero(r0 != r1)
        P.append(r0[y, x]); Q.append(r1[y, x])
        y0, x0 = np.maximum(y - dy * step, 0), np.maximum(x - dx * step, 0)
        y1, x1 = np.minimum(y + dy * (step + 1), h - 1), np.minimum(x + dx * (step + 1), w - 1)
        ok = known[y, x] & known[y0, x0] & known[y1, x1]
        y, x, y0, x0, y1, x1 = (v[ok] for v in (y, x, y0, x0, y1, x1))
        A.append(reg[y, x]); B.append(reg[y + dy, x + dx])
        D.append(np.linalg.norm(soft[y0, x0] - soft[y1, x1], axis=-1))
    A, B, D, P, Q = map(np.concatenate, (A, B, D, P, Q))
    N = total + 1
    pair = lambda u, v: np.minimum(u, v).astype(np.int64) * N + np.maximum(u, v)
    key, inv = np.unique(pair(A, B), return_inverse=True)
    n = np.bincount(inv, minlength=len(key))
    edge = np.bincount(inv, D, minlength=len(key)) / np.maximum(n, 1)
    allk, allc = np.unique(pair(P, Q), return_counts=True)
    seen = n / allc[np.searchsorted(allk, key)]

    parent = np.arange(N)

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for j in np.argsort(edge):
        if edge[j] >= 2.2 * limit:
            break
        if n[j] < 8 or seen[j] < 0.4:
            continue
        p, q = find(int(key[j] // N)), find(int(key[j] % N))
        if p == q:
            continue
        gap = np.linalg.norm(tot[p] / max(cnt[p], 1) - tot[q] / max(cnt[q], 1))
        # Faint: a small step at the edge, or one far gentler than the colour difference between the two areas.
        if gap < 26 and (edge[j] < limit or edge[j] < 0.55 * gap):
            parent[q] = p
            cnt[p] += cnt[q]
            tot[p] += tot[q]
    root = np.array([find(i) for i in range(N)])
    mean = tot / np.maximum(cnt, 1)[:, None]

    final, palette = np.zeros(N, np.uint8), []
    ids = np.unique(root[np.unique(reg)])
    for r in sorted(ids, key=lambda r: -cnt[r]):
        d = [np.linalg.norm(mean[r] - q) for q in palette]
        j = int(np.argmin(d)) if d else -1
        if d and (d[j] < (4.5 if cnt[r] > 350 else 9) or len(palette) > 200):
            final[r] = j
        else:
            final[r] = len(palette)
            palette.append(mean[r])
    return final[root][reg], len(palette)


def flat_colors(bgr, ink, margin, a, soft):
    """Remove the ink lines, even out the print pattern, then reduce to a few colours."""
    w, h = a.color_width, round(a.color_width * VB_H / VB_W)
    clear = (cv2.dilate(ink.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=4) == 0).astype(np.float32)
    clear[cv2.dilate(margin.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=6) > 0] = 0
    # Average only the pixels without ink.
    den = cv2.resize(clear, (w, h), interpolation=cv2.INTER_AREA)
    num = cv2.resize(bgr.astype(np.float32) * clear[..., None], (w, h), interpolation=cv2.INTER_AREA)
    known = den > 0.2
    small = np.zeros((h, w, 3), np.uint8)
    small[known] = np.clip(num[known] / den[known][:, None], 0, 255).round()
    small = fill_from_neighbours(small, ~known)
    # Rolling guidance: removes small texture (halftone dots, hatching) without blurring large edges.
    smooth = cv2.ximgproc.rollingGuidanceFilter(small, d=-1, sigmaColor=a.sigma_color, sigmaSpace=a.sigma_space, numOfIter=4)
    lab = to_lab(cv2.medianBlur(smooth, 5))

    # The palette comes from even areas only, so transition colours at the edges are left out.
    grad = np.abs(cv2.Sobel(lab, cv2.CV_32F, 1, 0)).sum(-1) + np.abs(cv2.Sobel(lab, cv2.CV_32F, 0, 1)).sum(-1)
    flat = known & (grad < np.percentile(grad[known], 60))
    px = lab[flat]
    cv2.setRNGSeed(1)
    # Square-root weight per colour bin, so small colours (skin, flowers) are not drowned out by the sky.
    _, inv, cnt = np.unique(np.floor(px / 5).astype(np.int32) @ np.array([1, 1000, 1000000]), return_inverse=True, return_counts=True)
    good = cnt[inv] >= 25
    px, prob = px[good], 1 / np.sqrt(cnt[inv][good])
    sample = px[np.random.default_rng(1).choice(len(px), min(20000, len(px)), p=prob / prob.sum())]
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.3)
    _, lb, centers = cv2.kmeans(sample, a.colors, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    size = np.bincount(lb.ravel(), minlength=len(centers)).astype(float)
    while len(centers) > 2:
        d = np.linalg.norm(centers[:, None] - centers[None], axis=-1)
        np.fill_diagonal(d, 1e9)
        i, j = np.unravel_index(d.argmin(), d.shape)
        if d[i, j] >= a.merge:
            break
        centers[i] = (centers[i] * size[i] + centers[j] * size[j]) / (size[i] + size[j])
        size[i] += size[j]
        centers, size = np.delete(centers, j, 0), np.delete(size, j)
    # Areas whose colour is still off get a colour of their own.
    gap = lambda c: ((lab - c) ** 2).sum(-1)
    nearest = gap(centers[0])
    for q in centers[1:]:
        np.minimum(nearest, gap(q), out=nearest)
    for _ in range(10):
        err = np.sqrt(nearest)
        bad = cv2.morphologyEx(((err > a.miss) & known).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, comp, st, _ = cv2.connectedComponentsWithStats(bad, connectivity=8)
        if n < 2:
            break
        big = 1 + int(st[1:, cv2.CC_STAT_AREA].argmax())
        if st[big, cv2.CC_STAT_AREA] < 90:
            break
        centers = np.vstack([centers, np.median(lab[comp == big], axis=0)[None]]).astype(np.float32)
        np.minimum(nearest, gap(centers[-1]), out=nearest)
    k = len(centers)

    # Potts model: each pixel picks the nearest colour but leans towards its neighbours.
    cost = np.stack([((lab - c) ** 2).sum(-1) for c in centers], -1) / (2 * 8.0 ** 2)
    cost = np.minimum(cost - cost.min(-1, keepdims=True), 14)
    wgt = known.astype(np.float32)[..., None] + 0.05
    norm = cv2.GaussianBlur(wgt, (0, 0), a.potts_sigma)[..., None]
    q = np.exp(-cost)
    q /= q.sum(-1, keepdims=True)
    for _ in range(8):
        n = cv2.GaussianBlur(q * wgt, (0, 0), a.potts_sigma) / norm
        e = a.potts * n - cost
        q = np.exp(e - e.max(-1, keepdims=True))
        q /= q.sum(-1, keepdims=True)
    labels = q.argmax(-1).astype(np.uint8)

    # Merge islands that are too small or too thin (leftover line fringes).
    hole = np.zeros((h, w), bool)
    for i in range(k):
        m = (labels == i).astype(np.uint8)
        n, lab_i, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
        thick = np.bincount(lab_i[cv2.erode(m, np.ones((5, 5), np.uint8)) > 0], minlength=n)
        bad = (st[:, cv2.CC_STAT_AREA] < a.color_min) | (thick == 0)
        bad[0] = False
        hole |= bad[lab_i]
    labels = fill_from_neighbours(labels, hole)

    labels, k = regions(labels, lab, known, soft)
    order = np.argsort(-np.bincount(labels.ravel(), minlength=k))
    out, colors = np.zeros_like(labels), []
    for old in order:
        m = labels == old
        if m.any():
            out[m] = len(colors)
            core = m & known & (cv2.erode(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
            colors.append(small[core if core.sum() > 50 else m].astype(float).mean(0)[::-1])
    return out, colors


def colour_cost(d):
    """Colour distance; narrow gaps between lines look darker than they are, so differences towards dark count less."""
    l = np.where(d[..., 0] < 0, 0.35, 0.8) * d[..., 0]
    return np.sqrt(l * l + d[..., 1] ** 2 + d[..., 2] ** 2)


def refine(bgr, ink, margin, labels, colors, touch):
    """Fix the colour of small gaps between lines straight from the scan, then return labels 1050 px wide."""
    free = ~ink & ~margin
    lab = to_lab(bgr)
    dist = cv2.distanceTransform(free.astype(np.uint8), cv2.DIST_L2, 5)
    wgt = np.clip(dist / 4, 0, 1) ** 2

    def average(sigma):
        """Local mean without line pixels; pixels touching a line get a low weight."""
        den = cv2.GaussianBlur(wgt, (0, 0), sigma)
        return cv2.GaussianBlur(lab * wgt[..., None], (0, 0), sigma)[::2, ::2] / np.maximum(den, 1e-4)[::2, ::2, None]

    wide, fine = average(4.0), average(1.5)
    # Half resolution (1050 px) is enough for the rest.
    free, dist, wgt, lab = (np.ascontiguousarray(v[::2, ::2]) for v in (free, dist, wgt, lab))
    h, w = free.shape
    u = w / VB_W
    yy, xx = np.ogrid[:h, :w]
    disc = lambda x, y, r: (xx - u * x) ** 2 + (yy - u * y) ** 2 < (u * r) ** 2
    for x, y, r in touch.get("fine", ()):
        m = disc(x, y, r)
        wide[m] = fine[m]
    pal = to_lab(np.float32([[c[::-1] for c in colors]]))[0]
    cur = cv2.resize(labels, (w, h), interpolation=cv2.INTER_NEAREST)
    dcur = np.where(free, colour_cost(wide - pal[cur]), 0)

    idx = np.nonzero(free & (dcur > 12))
    A, B = wide[idx], fine[idx]
    agree = np.linalg.norm(A - B, axis=1) < 14
    best = np.full(len(A), 1e9, np.float32)
    who = np.zeros(len(A), np.int32)

    def offer(j):
        c = colour_cost(A - pal[j])
        k = c < best
        best[k], who[k] = c[k], j

    picks = []  # One pick stands in for similar colours, so neighbouring gaps merge.
    for j in range(len(pal)):
        if all(np.linalg.norm(pal[j] - pal[q]) > 8 for q in picks):
            picks.append(j)
            offer(j)
    for _ in range(12):  # Colours missing from the palette.
        bad = np.zeros((h, w), np.uint8)
        sel = (best > 13) & agree
        bad[idx[0][sel], idx[1][sel]] = 1
        n, comp, st, _ = cv2.connectedComponentsWithStats(bad, connectivity=8)
        if n < 2 or len(pal) > 230:
            break
        big = 1 + int(st[1:, cv2.CC_STAT_AREA].argmax())
        if st[big, cv2.CC_STAT_AREA] < 24:
            break
        m = comp == big
        core = m & (dist >= np.percentile(dist[m], 60))
        pal = np.vstack([pal, np.median(wide[core], axis=0)[None]]).astype(np.float32)
        offer(len(pal) - 1)
    gain = dcur[idx] - best
    gain2 = colour_cost(B - pal[cur[idx]]) - colour_cost(B - pal[who])
    ok = (gain > 8) & (gain2 > 3)
    chg = np.zeros((h, w), np.uint8)
    chg[idx[0][ok], idx[1][ok]] = 1
    n, comp, st, _ = cv2.connectedComponentsWithStats(chg, connectivity=8)
    ys, xs = np.nonzero(comp)
    rough = cv2.GaussianBlur(np.linalg.norm(lab - wide, axis=-1) * wgt, (0, 0), 2) / np.maximum(cv2.GaussianBlur(wgt, (0, 0), 2), 1e-4)
    size = np.maximum(st[:, cv2.CC_STAT_AREA], 1)
    rough = np.bincount(comp[ys, xs], rough[ys, xs], minlength=n) / size
    thick = np.zeros(n)
    inner = cv2.distanceTransform(chg, cv2.DIST_L2, 5)
    np.maximum.at(thick, comp[ys, xs], inner[ys, xs])
    far = np.bincount(comp[ys, xs], dist[ys, xs], minlength=n) / size
    # Gaps between lines are always fixed; open areas only where the print is solid, not leftover hatching.
    off = np.bincount(comp[ys, xs], dcur[ys, xs], minlength=n) / size
    lift = np.bincount(comp[ys, xs], (wide[..., 0] - pal[cur][..., 0])[ys, xs], minlength=n) / size
    solid = (thick >= 1.8) & (rough < 7) & ((off > 22) | ((off > 14) & (lift > 8)))  # lift: bright highlights on metal
    keep = (st[:, cv2.CC_STAT_AREA] >= 10) & ((far < 4.5) | solid)
    keep[0] = False
    new = cur.astype(np.int32)
    m = keep[comp[idx]]
    new[idx[0][m], idx[1][m]] = who[m]

    heal = np.zeros((h, w), bool)
    for x, y, r in touch.get("heal", ()):
        heal |= disc(x, y, r)
    new = fill_from_neighbours(new, ~free | heal)
    for x, y, r, limit in touch.get("flat", ()):  # One area bounded by lines: even it out to its dominant colour.
        _, cell = cv2.connectedComponents(free.astype(np.uint8), connectivity=4)
        cx, cy = round(u * x), round(u * y)
        box = cell[cy - 15:cy + 15, cx - 15:cx + 15]
        m = cell == np.bincount(box[box > 0]).argmax()
        main = np.bincount(new[m]).argmax()
        near = np.linalg.norm(pal - pal[main], axis=1) < limit
        new[m & disc(x, y, r) & near[new]] = main
        new = fill_from_neighbours(new, ~free)

    # Smooth the edges between colours: Gaussian-weighted majority vote.
    small = new
    hidden = dist == 0
    hidden &= cv2.distanceTransform(hidden.astype(np.uint8), cv2.DIST_L2, 5) > 2.5
    top, out = np.zeros(small.shape, np.float32), np.zeros(small.shape, np.int32)
    deep, under = np.zeros(small.shape, np.float32), np.zeros(small.shape, np.int32)
    for j in np.unique(small):
        one = (small == j).astype(np.float32)
        v = cv2.GaussianBlur(one, (0, 0), 1.3)
        k = v > top
        top[k], out[k] = v[k], j
        v = cv2.GaussianBlur(one, (0, 0), 4)  # Under a line the edge is hidden, so it can be smoother.
        k = v > deep
        deep[k], under[k] = v[k], j
    out[hidden] = under[hidden]
    rgb = cv2.cvtColor(pal[None].astype(np.float32), cv2.COLOR_LAB2RGB)[0] * 255
    order = np.argsort(-np.bincount(out.ravel(), minlength=len(pal)))
    order = [j for j in order if (out == j).any()]
    rank = np.zeros(len(pal), np.uint8)
    rank[order] = np.arange(len(order))
    return rank[out], [rgb[j] for j in order], int(keep.sum())


TOKEN = re.compile(r"[MmclzLC]|-?\d+(?:\.\d+)?")


def compact(d, height, scale):
    """Potrace path (1/10 px units, flipped y axis) -> compact relative integers."""
    tok = TOKEN.findall(d)
    out, nodes = [], 0
    i, n = 0, len(tok)
    fx = fy = 0.0  # exact position
    ix = iy = 0  # position already written
    sx = sy = px = py = 0
    R = lambda x, y: (round(x / 10 * scale), round((height - y / 10) * scale))
    cmd, last, seg, start = "", "", [], (0, 0)

    def nums(v):
        s = ""
        for t in map(str, v):
            s += t if not s or t[0] == "-" else " " + t
        return s

    while i < n:
        t = tok[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd == "z":
                if len(seg) > 1:
                    out.append("".join(seg) + "z")
                    px, py = start
                fx, fy, seg = sx, sy, []
            continue
        if cmd in "Mm":
            x, y = float(tok[i]), float(tok[i + 1])
            i += 2
            fx, fy = (x, y) if cmd == "M" else (fx + x, fy + y)
            sx, sy = fx, fy
            ix, iy = start = R(fx, fy)
            ab, rel = "M" + nums(start), "m" + nums((ix - px, iy - py))
            seg, last = [rel if out and len(rel) < len(ab) else ab], ""
            continue
        step = 6 if cmd == "c" else 2
        v = [float(q) for q in tok[i:i + step]]
        i += step
        pts = [R(fx + v[j], fy + v[j + 1]) for j in range(0, step, 2)]
        fx, fy = fx + v[-2], fy + v[-1]
        if all(p == (ix, iy) for p in pts):
            continue
        ex, ey = pts[-1]
        c = "l" if len(pts) == 1 else "c"
        if c == "c":
            dx, dy = ex - ix, ey - iy
            size = (dx * dx + dy * dy) ** 0.5
            if size > 1 and all(abs((p[0] - ix) * dy - (p[1] - iy) * dx) / size < 0.6
                                and 0 <= (p[0] - ix) * dx + (p[1] - iy) * dy <= size * size for p in pts[:2]):
                c, pts = "l", pts[-1:]
        if c == "l" and ex == ix:
            c, body = "v", str(ey - iy)
        elif c == "l" and ey == iy:
            c, body = "h", str(ex - ix)
        else:
            body = nums([q for p in pts for q in (p[0] - ix, p[1] - iy)])
        seg.append(c + body if c != last else (body if body[0] == "-" else " " + body))
        last, ix, iy = c, ex, ey
        nodes += 1
    return "".join(out), len(out), nodes


def grade(rgb):
    """Same correction for every card: less aged-paper tint, slightly richer colours."""
    l, a, b = cv2.cvtColor(np.float32([[rgb]]) / 255, cv2.COLOR_RGB2LAB)[0, 0]
    out = cv2.cvtColor(np.float32([[[l, a * 1.13 - 2.5, b * 1.13 - 1.5]]]), cv2.COLOR_LAB2RGB)[0, 0]
    return np.clip(out, 0, 1) * 255


def hexc(rgb):
    return "#%02x%02x%02x" % tuple(int(round(float(v))) for v in rgb)


def convert(src, dst, title, a, tracer):
    t = [time.time()]
    bgr = load(src)
    if bgr.shape[1] != a.ink_width:
        bgr = cv2.resize(bgr, (a.ink_width, round(a.ink_width * VB_H / VB_W)), interpolation=cv2.INTER_AREA if bgr.shape[1] > a.ink_width else cv2.INTER_CUBIC)
    ink = ink_mask(to_lab(bgr), a.bias, a.ink_min)
    t.append(time.time())
    margin, share = margin_mask(ink)
    touch = TOUCH.get(os.path.basename(dst).split(".")[0], {})
    for x, y in touch.get("dust", ()):
        u = a.ink_width / VB_W
        box = ink[round((y - 6) * u):round((y + 6) * u), round((x - 6) * u):round((x + 6) * u)]
        _, comp, st, _ = cv2.connectedComponentsWithStats(box.astype(np.uint8), connectivity=8)
        box &= ~np.isin(comp, 1 + np.flatnonzero(st[1:, cv2.CC_STAT_AREA] < 400))
    core = cv2.erode(ink.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2).astype(bool)
    ink_col = np.median(bgr[core], axis=0)[::-1] if core.any() else (22, 18, 18)
    if a.ink_blur:
        ink = drop_small(cv2.GaussianBlur(ink.astype(np.float32), (0, 0), a.ink_blur) > 0.5, a.ink_min)
    labels, colors = flat_colors(bgr, ink, margin, a, touch.get("soft", a.soft))
    labels, colors, fixed = refine(bgr, ink, margin, labels, colors, touch)
    lh, lw = labels.shape
    inside = ~margin[::2, ::2]
    t.append(time.time())

    H = round(a.grid * VB_H / VB_W)
    r = round(CORNER * a.grid / VB_W)
    body, nodes = [f'<rect width="{a.grid}" height="{H}" rx="{r}" fill="#fff"/>'], 0
    for i, col in enumerate(colors):
        if i == 0:
            m = inside
        else:  # Spread slightly under the next layer so no gaps show.
            m = cv2.dilate((labels == i).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) & (labels >= i) & inside
        d, _, n = compact(tracer(m, 12, 1.1, a.color_tol), lh, a.grid / lw)
        nodes += n
        if d:
            body.append(f'<path fill="{hexc(grade(col))}" d="{d}"/>')
    d, subs, n = compact(tracer(ink, a.ink_min, 1.0, a.ink_tol), ink.shape[0], a.grid / a.ink_width)
    nodes = f"{nodes}+{n}"
    body.append(f'<path fill="{hexc(ink_col)}" d="{d}"/>')
    k = f"{VB_W / a.grid:.6g}".removeprefix("0")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VB_W} {VB_H}" role="img">'
           f'<title>{title}</title><g transform="scale({k})">{"".join(body)}</g></svg>\n')
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    t.append(time.time())
    times = "/".join(f"{y - x:.1f}" for x, y in zip(t, t[1:]))
    times += f' tepi {share:.3f} celah {fixed}'
    return len(svg), len(gzip.compress(svg.encode(), 9)), len(colors), subs, nodes, times


def card_name(slug):
    return " ".join(w if w == "of" else w.capitalize() for w in slug.split("-"))


def args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--ink-width", type=int, default=2100)
    p.add_argument("--color-width", type=int, default=840)
    p.add_argument("--grid", type=int, default=1400)
    p.add_argument("--colors", type=int, default=26)
    p.add_argument("--merge", type=float, default=8)
    p.add_argument("--miss", type=float, default=11)
    p.add_argument("--soft", type=float, default=7)
    p.add_argument("--potts", type=float, default=8)
    p.add_argument("--potts-sigma", type=float, default=2.6)
    p.add_argument("--sigma-color", type=float, default=28)
    p.add_argument("--sigma-space", type=float, default=2.4)
    p.add_argument("--bias", type=float, default=0.5)
    p.add_argument("--ink-min", type=int, default=36)
    p.add_argument("--ink-blur", type=float, default=2.0)
    p.add_argument("--color-min", type=int, default=50)
    p.add_argument("--ink-tol", type=float, default=0.8)
    p.add_argument("--color-tol", type=float, default=1.3)
    p.add_argument("--out", default="out")
    p.add_argument("slugs", nargs="*")
    return p.parse_args(argv)


if __name__ == "__main__":
    a = args()
    cv2.setNumThreads(2)
    os.makedirs(a.out, exist_ok=True)
    tr = Tracer()
    for s in a.slugs:
        raw, gz, k, subs, nodes, times = convert(f"src/{s}.png", f"{a.out}/{s}.svg", card_name(s), a, tr)
        print(f"{s:22s} {raw / 1024:6.0f} KB | gzip {gz / 1024:4.0f} KB | {k} colours | {subs} shapes | {nodes} points | {times} s", flush=True)
    tr.close()
