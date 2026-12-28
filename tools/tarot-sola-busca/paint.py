"""Turns the paint of a card into a few clean, flat colours."""
import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter1d
from skimage.measure import label

from flat import blur


def to_lab(bgr):
    return cv2.cvtColor(bgr.astype(np.float32), cv2.COLOR_BGR2LAB)


def without_lines(bgr, force):
    """The paint at half size, with the printed lines filled from the paint beside them."""
    small = cv2.resize(bgr.astype(np.float32), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    free = 1 - cv2.resize(np.clip(force / .11, 0, 1).astype(np.float32), small.shape[1::-1], interpolation=cv2.INTER_AREA)
    free = free ** 2 + 1e-4
    out = None
    for s, low, high in ((8, 0, 0), (4, .06, .2), (1.7, .12, .35)):
        sure = blur(free, s)
        mean = blur(small * free[..., None], s) / sure[..., None]
        k = np.clip((sure - low) / max(high - low, 1e-3), 0, 1)[..., None]
        out = mean if out is None else out + (mean - out) * k
    return out


def sky_blue(lab, cream, blue, near=13):
    """How blue the sky is in every row and every pixel, from 0 (cream) to 1, and the squared distance of every pixel from being sky.

    The sky is blue paint worn down to the cream paper, so any mixture of the two counts as sky.
    """
    h = len(lab)
    d, y = blue - cream, np.arange(h)
    low = lab[int(.42 * h):int(.78 * h)].reshape(-1, 3)
    low = low[(low[:, 0] > 74) & (((low - cream) ** 2).sum(1) < 17 ** 2)]
    if len(low) > 4000:
        cream = np.median(low, 0)                                      # the paper of this card
    mix = ((lab - cream) @ d) / (d @ d)
    def far(most):                                                     # stains are pink rather than orange, skin is orange
        off = lab - cream - np.clip(mix, 0, most)[..., None] * d
        return off[..., 0] ** 2 + .6 * off[..., 1] ** 2 + np.where(off[..., 2] > 0, 1.5, 1) * off[..., 2] ** 2

    is_sky = far(1.2) < near ** 2
    count = is_sky.sum(1)
    rows = np.where(count > 30, (np.clip(mix, 0, 1.2) * is_sky).sum(1) / np.maximum(count, 1), np.nan)
    good = ~np.isnan(rows)
    rows = gaussian_filter1d(np.interp(y, y[good], rows[good]), 40, mode="nearest") * np.clip((.49 - y / h) / .23, 0, 1)
    rows = np.maximum.accumulate(rows[::-1])[::-1]                     # it only fades on the way down
    return rows, mix, far(np.interp(y / h, (0, .3, .5), (1.9, 1.4, .3))[:, None])


def clusters(lab, k, seed=1):
    cv2.setRNGSeed(seed)
    take = np.random.default_rng(seed).choice(len(lab), min(50000, len(lab)), replace=False)
    _, _, mean = cv2.kmeans(lab[take], k, None, (3, 40, .1), 4, cv2.KMEANS_PP_CENTERS)
    return mean


def tidy(f, area):
    """Give every spot smaller than `area` pixels to its neighbours."""
    small = np.zeros(f.shape, bool)
    for value in np.unique(f):
        n, parts, stats, _ = cv2.connectedComponentsWithStats((f == value).astype(np.uint8), connectivity=4)
        bad = stats[:, 4] < area
        bad[0] = False
        small |= bad[parts]
    y, x = distance_transform_edt(small, return_distances=False, return_indices=True)
    return f[y, x]


def sky_area(lab, far, mix, rows, shut, lined, reach=5):
    """The sky, reached from the edges of the picture. A gap in an outline is too narrow to squeeze through."""
    ball = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * reach + 1, 2 * reach + 1))
    like = (far < 15 ** 2) & ~shut
    core = cv2.erode(like.astype(np.uint8), ball, borderType=cv2.BORDER_REPLICATE)
    n, parts, stats, _ = cv2.connectedComponentsWithStats(core, connectivity=4)
    h, edge = len(far), 20
    size = stats[:, 4]
    rim = np.zeros_like(like)
    rim[:edge] = rim[:int(.8 * h), :edge] = rim[:int(.8 * h), -edge:] = True
    touching = np.bincount(parts[rim], minlength=n) > 25
    off = np.bincount(parts.ravel(), np.abs(mix - rows[:, None]).ravel(), n) / size
    good = (touching & (size > 150)) | ((off < .16) & (size > 120)) | ((off < .42) & (size > 2500))
    good[0] = False
    sky = (cv2.dilate(good[parts].astype(np.uint8), ball) > 0) & (far < 19 ** 2)
    # a part that does not reach the edge is sky only when printed lines close it off and it has the colour of the
    # sky beside it; else it is worn paint or pale skin
    n, parts, stats, _ = cv2.connectedComponentsWithStats(sky.astype(np.uint8), connectivity=4)
    around = (cv2.dilate(sky.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~sky
    y, x = distance_transform_edt(~sky, return_distances=False, return_indices=True)
    owner = parts[y, x][around]
    near = cv2.dilate(lined.astype(np.uint8), np.ones((7, 7), np.uint8))[around]
    closed = np.bincount(owner, near, n) > .6 * np.bincount(owner, None, n)
    outer = np.bincount(parts[rim], minlength=n) > 25
    outer[0] = False
    main, y = outer[parts], np.arange(h)
    count = main.sum(1)
    if (count > 15).sum() > 30:
        there = np.stack([gaussian_filter1d(np.interp(y, y[count > 15], (lab[..., k] * main).sum(1)[count > 15] / count[count > 15]), 25, mode="nearest") for k in range(3)], 1)
        size = np.maximum(stats[:, 4], 1)
        gap = np.sqrt(sum((np.bincount(parts.ravel(), (lab[..., k] - there[:, None, k]).ravel(), n) / size) ** 2 for k in range(3)))
        closed &= gap < 7.5
    keep = closed | outer
    keep[0] = False
    return keep[parts]


def take_stains(f, inked, lined, light, far):
    """Pale spots that touch the sky without a printed line between them are stains, so they become sky."""
    lined = lined.astype(float)
    for _ in range(3):
        parts = label(f, background=255, connectivity=1)
        sky = f == 0
        rim = (cv2.dilate(sky.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~sky
        n = parts.max() + 1
        count = lambda where, w=None: np.bincount(parts[where].ravel(), None if w is None else w[where].ravel(), n)
        size, edge = count(...), count(rim)
        stain = (edge > 10) & (count(rim, lined) < .38 * edge) & (count(..., light) > 66 * size) & (count(..., far) < 21 ** 2 * size)
        f = np.where(stain[parts], 0, f).astype(np.uint8)
    # what is left between the sky and a printed outline is only a blurred edge
    solid = (f != 0) & ~inked
    thick = cv2.morphologyEx(solid.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    n, parts, stats, _ = cv2.connectedComponentsWithStats((solid & ~thick).astype(np.uint8), connectivity=4)
    grown = cv2.dilate((f == 0).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    edge = np.bincount(parts[grown & (f != 0)], minlength=n) > .3 * np.sqrt(stats[:, 4])
    edge[0] = False
    return np.where(edge[parts], 0, f).astype(np.uint8)


def areas(lab, inked, shut, lined, cream, blue, k=22, soft=2.1, area=150):
    """A map of flat areas: 0 is the sky, then the colours of the card. Returns the map, the colours and the sky."""
    smooth = cv2.ximgproc.l0Smooth(lab / 100, None, .0028, 2.0) * 100
    rows, mix, far = sky_blue(blur(lab, 2.5), cream, blue)
    sky = cv2.medianBlur(sky_area(blur(lab, 2.5), far, mix, rows, shut | inked, lined).astype(np.uint8), 7) > 0
    mean = clusters(smooth[~sky & ~inked], k)
    f = np.argmin([blur(np.minimum(((smooth - m) ** 2).sum(-1), 900), soft) for m in mean], 0).astype(np.uint8) + 1
    f[sky] = 0
    y, x = distance_transform_edt(inked, return_distances=False, return_indices=True)      # under a line goes the colour beside it
    f = tidy(take_stains(f[y, x], inked, lined, lab[..., 0], far), area)
    colours = np.array([[0, 0, 0]] + [np.median(lab[f == i + 1], 0) if (f == i + 1).any() else m for i, m in enumerate(mean)])
    return f, colours, rows


def shades(f, colours):
    """Splits every dark tone into a lighter paint and the share of it that strokes will cover."""
    n = len(colours)
    share = np.bincount(f.ravel(), minlength=n) / f.size
    small = f[::4, ::4]
    near = [cv2.dilate((small == i).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0 for i in range(n)]
    new, cover = colours.copy(), np.zeros(n)
    worn = [i for i in range(1, n) if colours[i][2] < 0 and colours[i][1] < 9 and share[i] > .004]        # blue paint
    for i in range(1, n):                                                       # grey beside it is the same paint, worn down
        me = small == i
        if worn and i not in worn and 42 < colours[i][0] < 80 and abs(colours[i][1]) < 8 and colours[i][2] < 8 and (np.any([near[j] for j in worn], 0) & me).sum() > .55 * me.sum():
            colours[i][2] -= 9
            new[i] = colours[i]
    for i in range(1, n):
        me = small == i
        kin = [j for j in range(1, n) if share[j] > .004 and 5 < colours[j][0] - colours[i][0] < 34
               and np.hypot(*(colours[j][1:] - colours[i][1:])) < 14 and (near[j] & me).sum() > .3 * me.sum()]
        if kin:
            top = max(kin, key=lambda j: colours[j][0])
            new[i] = colours[i] + .38 * (colours[top] - colours[i])
            cover[i] = min(.42, (new[i][0] - colours[i][0]) / (new[i][0] - 18))
    return new, cover


def fresh(lab):
    """The colours as they were before they faded: a little more contrast, stronger red and green, much stronger blue, purple with less yellow in it."""
    lab = np.array(lab, np.float32).reshape(-1, 3)
    a, b = lab[:, 1], lab[:, 2]
    red, blue = np.clip((a - 14) / 16, 0, 1), np.clip((5 - b) / 9, 0, 1) * np.clip((11 - a) / 6, 0, 1)
    green = np.clip((2.4 - a) / 3.5, 0, 1) * np.clip((b - 1) / 4, 0, 1) * np.clip((17 - b) / 4, 0, 1) * np.clip((82 - lab[:, 0]) / 10, 0, 1)      # neutral paint is redder than this on the scans
    purple = np.clip((a - 6) / 6, 0, 1) * np.clip((10 - b) / 3, 0, 1)
    a, b = a * (1.12 + .16 * red), b * (1.08 + .16 * red)
    out = np.stack([15 + 78 * np.clip((lab[:, 0] - 20) / 67, 0, 1) - 3 * red, a + (.3 * a - 1.5 - a) * blue - 7.5 * green, np.maximum(b + (2 * b - 7 - b) * blue + 2 * green - 5 * purple, -34)], 1)
    return to_hex(out)


def to_hex(lab):
    rgb = cv2.cvtColor(np.float32(lab)[None], cv2.COLOR_LAB2RGB)[0]
    return ["#%02x%02x%02x" % tuple(int(round(c * 255)) for c in np.clip(q, 0, 1)) for q in rgb]


def medians(values, groups, n, least=60):
    """The median colour of every group of pixels, NaN where a group is too small. Also returns the sizes."""
    order = np.argsort(groups, kind="stable")
    values, groups = values[order], groups[order]
    ends = np.searchsorted(groups, np.arange(n + 1))
    out = np.full((n, values.shape[1]), np.nan)
    for i in np.flatnonzero(np.diff(ends) >= least):
        out[i] = np.median(values[ends[i]:ends[i + 1]], 0)
    return out, np.diff(ends)


def local(f, colours, lab, free, most=16):
    """Gives every separate area its own shade of the colour it shares with others, as measured on the scan.

    A green hat and a brown tree of the same lightness fall into one of the few colours of a card. Here they part again.
    """
    parts = label(f, background=0, connectivity=1)
    n = parts.max() + 1
    use = free & (f > 0)
    mine, size = medians(lab[use], parts[use], n)
    shared, _ = medians(lab[use], f[use], len(colours))
    kind = np.zeros(n, int)
    kind[parts.ravel()] = f.ravel()
    shift = np.nan_to_num(mine - shared[kind]) * np.clip(size / 300, 0, 1)[:, None]
    own = colours[kind] + np.clip(shift, -most, most)
    own = np.round(own / 2.5) * 2.5                                             # nearly equal shades become one again
    own[0] = 0
    new, back = np.unique(own[1:], axis=0, return_inverse=True)
    return np.concatenate([[0], back.ravel() + 1])[parts], np.concatenate([[[0, 0, 0]], new])


def skin(f, lab, free, inked):
    """Pale skin that was taken for sky gets a colour of its own. Skin is more orange than the paper, stains are more pink.

    Returns the new map and the colours to add.
    """
    sky, y = (f == 0) & free, np.arange(len(f))
    rim = np.zeros(f.shape, bool)
    rim[:, 12:70] = rim[:, -70:-12] = True                                      # the open sky beside the frame
    count = (sky & rim).sum(1)
    good = count > 12
    if good.sum() < 40:
        return f, np.zeros((0, 3))
    there = np.stack([gaussian_filter1d(np.interp(y, y[good], (lab[..., k] * (sky & rim)).sum(1)[good] / count[good]), 30, mode="nearest") for k in range(3)], 1)
    weight = blur(sky.astype(np.float32), 5) + 1e-3
    off = np.stack([blur(((lab[..., k] - there[:, None, k]) * sky).astype(np.float32), 5) / weight for k in range(3)], -1)
    like = (f == 0) & (weight > .08) & (off[..., 2] > 5) & (off[..., 1] > 2.2)
    ball = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    found = cv2.morphologyEx(like.astype(np.uint8), cv2.MORPH_OPEN, ball)
    room = ((f == 0) & ~inked & (off[..., 2] > 1.5)).astype(np.uint8)
    for _ in range(10):                                                         # up to the printed lines
        found = cv2.dilate(found, np.ones((3, 3), np.uint8)) & (room | found)
    # a body that is found in part is skin as a whole, as far as printed lines close it off
    shut = cv2.dilate(inked.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    n, parts, stats, _ = cv2.connectedComponentsWithStats(((f == 0) & ~shut).astype(np.uint8), connectivity=4)
    edge = np.zeros(f.shape, bool)
    edge[:16] = edge[:, :16] = edge[:, -16:] = True
    body = (np.bincount(parts[found > 0], minlength=n) > .12 * stats[:, 4]) & (np.bincount(parts[edge], minlength=n) < 20) & (stats[:, 4] > 300)
    body[0] = False
    found |= cv2.dilate(body[parts].astype(np.uint8), np.ones((7, 7), np.uint8)) & (f == 0).astype(np.uint8)
    found = cv2.dilate(found, np.ones((3, 3), np.uint8), iterations=3) & ((f == 0) & (inked | (found > 0))).astype(np.uint8)
    n, parts, stats, _ = cv2.connectedComponentsWithStats(found, connectivity=4)
    f, new, top = f.copy(), [], f.max()
    for i in range(1, n):
        me = parts == i
        if stats[i, 4] > 900 and (me & free).sum() > 200:
            new.append(np.median(lab[me & free], 0))
            f[me] = top + len(new)
    return f, np.array(new).reshape(-1, 3)


def dirt(f, colours, inked, keep, height=.5):
    """Dull spots in the upper sky that no printed line sets off are dirt or worn paint, so they become sky. `keep` marks what is not."""
    h = len(f)
    lined = cv2.dilate(inked.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    y = np.arange(h)[:, None] * np.ones(f.shape[1])
    f = f.copy()
    for _ in range(4):
        parts = label(f, background=0, connectivity=1)
        n = parts.max() + 1
        sky = f == 0
        rim = (cv2.dilate(sky.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~sky
        size, edge = np.bincount(parts.ravel(), minlength=n), np.bincount(parts[rim], minlength=n)
        dull = (np.hypot(colours[f][..., 1], colours[f][..., 2] - 4) < 21) & (colours[f][..., 0] > 43)
        lines = np.bincount(parts.ravel(), inked.ravel(), n) / np.maximum(size, 1)
        bad = (edge > 12) & (np.bincount(parts[rim], lined[rim], n) < .36 * edge) & (np.bincount(parts.ravel(), y.ravel(), n) < height * h * size) \
            & (np.bincount(parts.ravel(), dull.ravel(), n) > .5 * size) & (((lines < .13) & (edge > 1.1 * np.sqrt(size))) | ((lines < .08) & (edge > .45 * np.sqrt(size))))
        bad[0] = False
        bad &= np.bincount(parts[keep], minlength=n) < .5 * size
        if not bad.any():
            break
        f[bad[parts]] = 0
    return f


def rim(f, inked, edge, wide):
    """The worn inner edge of the frame line left brown slivers beside the sky. What is that narrow, and has no outline towards the sky, becomes sky."""
    f, view = f.copy(), np.zeros(f.shape, bool)
    view[edge:-edge, edge:-edge] = True
    n, parts, stats, _ = cv2.connectedComponentsWithStats(((f != 0) & view & ~inked).astype(np.uint8), connectivity=4)
    sky, bare, closed = (f == 0) & view & ~inked, np.zeros(n), np.zeros(n)
    for y, x in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        beside = lambda a: np.roll(a, (y, x), (0, 1))
        bare += np.bincount(parts[beside(sky)], minlength=n)
        closed += np.bincount(parts[beside(inked & view)], minlength=n)
    left, top, w, h, _ = stats.T
    slim = (w <= wide) & ((left == edge) | (left + w == f.shape[1] - edge)) | (h <= wide) & (top == edge)
    bad = slim & (bare > 1.5 * closed)
    bad[0] = False
    gone = bad[parts]
    f[gone] = 0
    f[:, :edge][gone[:, edge]] = f[:, -edge:][gone[:, -edge - 1]] = 0           # and what goes on under the frame line
    f[:edge, gone[edge]] = 0
    return f


def beside(f, lab, free):
    """The colour of the open sky in every row, as it is on the scan, or None when a card shows too little of it."""
    sky, y = (f == 0) & free, np.arange(len(f))
    count = sky.sum(1)
    good = count > 40
    if good.sum() < 40:
        return None
    return np.stack([gaussian_filter1d(np.interp(y, y[good], (lab[..., k] * sky).sum(1)[good] / count[good]), 25, mode="nearest") for k in range(3)], 1)


def like_sky(f, lab, free):
    """The separate areas whose colour on the scan is close to the sky at the same height: worn or dirty sky, but also pale skin and cups."""
    there = beside(f, lab, free)
    if there is None:
        return np.zeros(f.shape, bool)
    parts = label(f, background=0, connectivity=1)
    n, use = parts.max() + 1, free & (f > 0)
    count = np.bincount(parts[use], minlength=n)
    l, a, b = (np.bincount(parts[use], (lab[..., k] - there[:, None, k])[use], n) / np.maximum(count, 1) for k in range(3))
    good = (np.abs(a) <= 3.6) & (b > -11) & (b < 10.5) & (l > -21) & (l < 14.5) & (count > 60)
    good[0] = False
    return good[parts]


def gaps(f, lab, free, scale, by_hand):
    """Small patches of sky between the lines of a figure take the paint beside them if the scan shows that paint there.

    Sky that was set by hand stays, unless the scan is clearly red there. So do small patches beside skin: they are the whites of eyes.
    """
    there = beside(f, lab, free)
    if there is None:
        return f
    apart = lambda p, q: np.sqrt((((p - q) * (.7, 1, 1)) ** 2).sum())
    n, parts, stats, _ = cv2.connectedComponentsWithStats(((f == 0) & free).astype(np.uint8), connectivity=4)
    hand = np.bincount(parts.ravel(), by_hand.ravel(), n) > .3 * stats[:, 4]
    y, x = distance_transform_edt(parts == 0, return_distances=False, return_indices=True)
    whole = np.where(f == 0, parts[y, x], 0)                                    # the patches with what lies under the lines around them
    reach, e = round(13 * scale), round(14 * scale)                             # past the thickest line; the old frame line darkens what lies this close to it
    clear = np.zeros(f.shape, bool)
    clear[e:-e, e:-e] = True
    ball = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * reach + 1,) * 2)
    out = f.copy()
    for i in range(1, n):
        x, y, w, h, size = stats[i]
        if not 8 < size / scale ** 2 < 1800:
            continue
        box = slice(max(0, y - reach), y + h + reach), slice(max(0, x - reach), x + w + reach)
        me, near, on_scan = (parts[box] == i) & clear[box], f[box], lab[box]
        if me.sum() < 8 * scale ** 2:
            continue
        mine = np.median(on_scan[me], 0)
        sky = there[y + h // 2]
        off = apart(mine, sky)
        if off < 9 or hand[i] and mine[1] - sky[1] < 12:
            continue
        ring = cv2.dilate(me.astype(np.uint8), ball) & (near != 0) & free[box]
        found = [(apart(np.median(on_scan[(near == v) & (ring > 0)], 0), mine), v) for v, k in zip(*np.unique(near[ring > 0], return_counts=True)) if k > 20]
        if not found or min(found)[0] > (.5 if off < 25 else .75) * off:          # what is much darker than the sky is never sky
            continue
        v = min(found)[1]
        l, a, b = np.median(on_scan[(near == v) & (ring > 0)], 0)
        if size / scale ** 2 < 150 and l > 60 and a < 18 and b > 11 or apart(np.array((l, a, b)), sky) < 10:
            continue
        out[box][whole[box] == i] = v
    return out


def run_on(lab, seen, scale, pale=76):
    """Cloth that has lost paint: every place takes the mean of the paint that is left above and below it, so that upright folds run on."""
    left = (seen & (lab[..., 0] < pale)).astype(np.float32)
    soft = lambda a: cv2.GaussianBlur(a.astype(np.float32), (0, 0), 2.5 * scale, sigmaY=40 * scale)
    return np.stack([soft(lab[..., k] * left) / (soft(left) + 1e-4) for k in range(3)], -1)


def tones(lab, where, free, n, soft=3.0, area=260):
    """A shape that has hardly any colour of its own, such as a white horse, in `n` steps from light to dark as measured on the scan.

    Returns the steps as numbers from 1 (0 outside the shape) and their colours.
    """
    use = where & free
    weight = blur(use.astype(np.float32), soft) + 1e-4
    smooth = np.stack([blur((lab[..., k] * use).astype(np.float32), soft) / weight for k in range(3)], -1)
    mean = clusters(smooth[use].astype(np.float32), n)
    mean = mean[np.argsort(-mean[:, 0])]
    step = np.argmin([blur(np.minimum(((smooth - m) ** 2).sum(-1), 900).astype(np.float32), 1.5) for m in mean], 0) + 1
    y, x = distance_transform_edt(~use, return_distances=False, return_indices=True)            # under a line goes the step beside it
    step = tidy(step[y, x] * where, area) * where
    y, x = distance_transform_edt(step == 0, return_distances=False, return_indices=True)
    return step[y, x] * where, mean
