"""Lettering and gold pattern of the library page, written to page-title.svg and page-gold.svg. The title is in the broad-nib letters of the ribbons ("a bon droyt"). h, e, q and u are built from the strokes of b, o, d and n."""
import math, cv2, numpy as np
from ribbons import ABC
ABC = dict(ABC)
ABC["h"] = (8.2, [[(.7, 14.6), (1.7, 13.8), (1.7, 1), (2.9, 0)], [(1.7, 8), (4.4, 10), (6.2, 8.4), (6.2, 2.6), (4.6, -2.6)]])
ABC["e"] = (7.0, [[(5.6, 1.6), (3.8, 0), (1.4, 2), (1.4, 8), (3.8, 10), (5.6, 8.2), (5.2, 6.6), (1.6, 4.9)]])
ABC["q"] = (8.2, [[(6.3, 9.2), (3.8, 10), (1.4, 8), (1.4, 2), (3.4, .2), (6.3, 2.2)], [(6.3, 9.4), (6.3, -4.6)]])
ABC["u"] = (8.4, [[(.4, 9), (1.8, 10), (1.8, 1.8), (3.8, .1), (6.4, 2.2)], [(6.4, 10), (6.4, 1), (7.6, 0)]])
def draw(text, size=20, nib=2.7, angle=.62, gap=.5):
    x, quads = 1.5, []
    for ch in text:
        w, strokes = ABC[ch]
        for s in strokes:
            for a, b in zip(s, s[1:]):
                p, r = [np.array([(x + u) * size, (15.6 - v) * size]) for u, v in (a, b)]; k = np.array([math.cos(angle), -math.sin(angle)]) * nib * size / 2
                quads.append(np.array([p - k, p + k, r + k, r - k]))
        x += w + gap
    W, H = int((x + .8) * size), int(21.6 * size); m = np.zeros((H * 4, W * 4), np.uint8)
    for q in quads: cv2.fillConvexPoly(m, np.round(cv2.convexHull(np.float32(q * 4))).astype(int), 255)
    m = (cv2.GaussianBlur(m, (0, 0), size * .16) > 127).astype(np.uint8)            # the ink rounds the corners a little
    ys, xs = np.nonzero(m); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; cs, _ = cv2.findContours(cv2.copyMakeBorder(m, 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); d = ""
    for c in cs:
        c = cv2.approxPolyDP(c, 1.6, True)[:, 0] / 4
        if len(c) > 2: d += "M" + "L".join(f"{u:.0f} {v:.0f}" for u, v in c) + "z"
    return m.shape[1] // 4, m.shape[0] // 4, d
FIELD, DARK, LITE = "#ad8036", "#7f5820", "#cfa658"
# ---- one repeat of the gold leaf: woven bands with beads, a sun in every lozenge
W, H, B = 100, 104, 11.5; n = math.hypot(W, H); ux, uy = W / n, H / n
def band(sg):
    o = []
    for x in (-W, 0, W):
        for q in (-B, 3 - B, B - 3, B):
            nx, ny = -sg * uy * q, ux * q; a = (x - (0 if sg > 0 else 0) + nx, (0 if sg > 0 else H) + ny); o.append(f"M{a[0]:.1f} {a[1]:.1f}l{W} {sg * H}")
    return "".join(o)
def beads(sg): return "".join(f"M{x} {0 if sg > 0 else H}l{W} {sg * H}" for x in (-W, 0, W))
sun = lambda x, y: "".join(f"M{x + 3 * math.cos(a):.1f} {y + 3 * math.sin(a):.1f}q{3.6 * math.cos(a) - 3 * math.sin(a):.1f} {3.6 * math.sin(a) + 3 * math.cos(a):.1f} {7 * math.cos(a):.1f} {7 * math.sin(a):.1f}t{6 * math.cos(a):.1f} {6 * math.sin(a):.1f}" for a in (k * math.pi / 4 for k in range(8)))
suns = "".join(sun(x, y) for x, y in ((50, 0), (50, H), (0, 52), (W, 52)))
two = lambda d, w, more="": f"<path stroke='{LITE}' stroke-width='{w}'{more} transform='translate(1 1)' d='{d}'/><path stroke='{DARK}' stroke-width='{w}'{more} d='{d}'/>"
dash = f" stroke-dasharray='0 {n / 14:.3f}'"
tile = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' fill='none' stroke-linecap='round'><path fill='{FIELD}' d='M0 0h{W}v{H}H0z'/>" + two(band(-1), 1.1) + two(beads(-1), 4.4, dash)
        + f"<path stroke='{FIELD}' stroke-width='{2 * B}' d='{beads(1)}'/>" + two(band(1), 1.1) + two(beads(1), 4.4, dash) + two(suns, 1.5) + "</svg>")
if __name__ == "__main__":
    w, h, d = draw("tarotheque"); open("page-title.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><path fill-rule="evenodd" d="{d}"/></svg>'); open("page-gold.svg", "w").write(tile)
