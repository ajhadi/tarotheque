"""Straightens a scan on its dark frame line and enlarges it."""
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parent))
from check_cards import CARDS, title  # noqa: E402,F401

SCALE = 2.4                              # working pixels per card unit (the card is 700 x 1200 units)
FRAME = (58, 28, 642, 1172)              # outer edge of the frame line, in card units
FACES = [card for card in CARDS if card != "card-back"]
LESS_CLEANED = {"the-fool", "ace-of-cups", "queen-of-cups", "three-of-swords"}      # the four trial cards, cleaned a little less than the rest


def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), s)


def path(score, bend=.6):
    """The best way through a score picture from top to bottom, at most one column per row."""
    h, w = score.shape
    total, back = -score.copy(), np.zeros((h, w), np.int8)
    for y in range(1, h):
        p = np.pad(total[y - 1], 1, constant_values=1e9)
        ways = np.stack([p[:-2] + bend, p[1:-1], p[2:] + bend])
        k = ways.argmin(0)
        total[y] += ways[k, np.arange(w)]
        back[y] = k - 1
    x = np.zeros(h, int)
    x[-1] = total[-1].argmin()
    for y in range(h - 1, 0, -1):
        x[y - 1] = x[y] + back[y, x[y]]
    return gaussian_filter1d(median_filter(x.astype(float), 41, mode="nearest"), 14, mode="nearest")


def outer_edge(light, depth=62, skip=7):
    """Where the pale border turns into the dark line, seen from the left side of the picture."""
    a = light[:, :depth + 6]
    step = np.clip(a[:, :-5] - a[:, 5:], 0, None) * np.clip(75 - a[:, 5:], 0, None) / 50
    return path(step[:, skip:depth]) + skip + 2.5


def straight(card, scale=SCALE):
    """The picture inside the frame line, as a BGR float picture, and the shape of the original."""
    scan = cv2.imread(str(HERE / "scan" / f"{card}.jpg"))
    h, w = scan.shape[:2]
    kept = HERE / "work" / "clean" / f"{card}.png"          # the slow step, done once per card
    if not kept.exists():
        kept.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(kept), cv2.fastNlMeansDenoisingColored(scan, None, 2.6 if card in LESS_CLEANED else 4, 8, 5, 15))
    clean = cv2.imread(str(kept))
    light = blur(cv2.cvtColor(clean.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)[..., 0], 1.1)
    left, right = outer_edge(light), w - 1 - outer_edge(light[:, ::-1])
    top, low = outer_edge(light.T), h - 1 - outer_edge(light.T[:, ::-1])
    at = lambda curve, v: np.interp(v, np.arange(len(curve)), curve)

    def corner(side, end):
        x, y = side.mean(), end.mean()
        for _ in range(6):
            x, y = at(side, y), at(end, x)
        return x, y
    tl, tr, bl, br = corner(left, top), corner(right, top), corner(left, low), corner(right, low)
    nx, ny = (round((FRAME[k + 2] - FRAME[k]) * scale) for k in (0, 1))
    u, v = np.meshgrid((np.arange(nx) + .5) / nx, (np.arange(ny) + .5) / ny)
    mix = lambda a, b, t: a + (b - a) * t
    xt, xb = mix(tl[0], tr[0], u), mix(bl[0], br[0], u)
    yl, yr = mix(tl[1], bl[1], v), mix(tr[1], br[1], v)
    x = mix(xt, xb, v) + mix(at(left, yl), at(right, yr), u) - mix(mix(tl[0], tr[0], u), mix(bl[0], br[0], u), v)
    y = mix(at(top, xt), at(low, xb), v) + mix(yl, yr, u) - mix(mix(tl[1], tr[1], u), mix(bl[1], br[1], u), v)
    ratio = (tr[0] + br[0] - tl[0] - bl[0]) / (bl[1] + br[1] - tl[1] - tr[1])
    big = cv2.remap(clean.astype(np.float32), x.astype(np.float32), y.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return np.clip(big, 0, 255) / 255, (ratio, tl, tr, bl, br)


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as pool:
        found = [shape for _, shape in pool.imap(straight, FACES)]
    ratios = np.array([shape[0] for shape in found])
    print("width / height of the picture:", ratios.mean().round(4), "from", ratios.min().round(4), FACES[ratios.argmin()], "to", ratios.max().round(4), FACES[ratios.argmax()])
    for name, k in (("top left", 1), ("top right", 2), ("bottom left", 3), ("bottom right", 4)):
        q = np.array([shape[k] for shape in found])
        far = np.abs(q - np.median(q, 0)).max(1)
        print(name, np.median(q, 0).round(1), "largest differences:", [(FACES[i], float(far[i].round(1))) for i in far.argsort()[-3:]])
