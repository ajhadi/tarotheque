"""Draws the card back: porphyry, the red-purple stone with pale specks, as a painter imitates it. The same both ways up."""
import cv2
import numpy as np

from build import WORK, trace
from flat import blur, title

GROUND, DEEP, WARM = "#5d2233", "#55202f", "#672838"
SPECKS = (("#3a1220", 1500, (2, 6)), ("#96505a", 1700, (2, 6)), ("#d9a79b", 1700, (2, 6.5)), ("#f0d9c3", 700, (2, 7.5)))


def clouds(rng, share, spread=17, size=(1200, 700)):
    """Soft blotches that cover a share of the card and look the same upside down."""
    a = blur(rng.standard_normal(size).astype(np.float32), spread)
    a = a + a[::-1, ::-1]
    return a > np.quantile(a, 1 - share)


def speck(rng, x, y, r):
    """An angular crystal: few corners, longer than wide."""
    n = rng.integers(4, 7)
    t = np.sort(rng.uniform(0, 2 * np.pi, n)) if rng.random() < .3 else (np.arange(n) + rng.uniform(-.3, .3, n)) * 2 * np.pi / n
    p = np.stack([np.cos(t) * r * rng.uniform(.75, 1.25, n), np.sin(t) * r * rng.uniform(.45, .85) * rng.uniform(.8, 1.2, n)], 1)
    a = rng.uniform(0, np.pi)
    return p @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + (x, y)


def place(rng, count, low, high, taken):
    """Specks on the upper half that do not touch each other. The lower half is the same, turned round."""
    out = []
    for _ in range(count * 6):
        if len(out) >= count // 2:
            break
        r = low + (high - low) * rng.random() ** 2.6
        x, y = rng.uniform(-3, 703), rng.uniform(-3, 598 - r)
        near = taken[max(int(y / 20) - 1, 0):int(y / 20) + 2, max(int(x / 20) - 1, 0):int(x / 20) + 2]
        if any(np.hypot(x - q[0], y - q[1]) < r + q[2] + .8 for cell in near.ravel() for q in cell):
            continue
        taken[max(int(y / 20), 0), min(max(int(x / 20), 0), 35)].append((x, y, r))
        out.append(speck(rng, x, y, r))
    return out


def path(shapes):
    """Closed shapes as one path in half units, with relative steps."""
    text = lambda v: "".join(str(a) if i == 0 or a < 0 else f" {a}" for i, a in enumerate(v))
    out = []
    for p in shapes:
        p = np.round(2 * p).astype(int)
        out.append("M" + text(p[0].tolist()) + "l" + text(np.diff(p, axis=0).ravel().tolist()) + "z")
    return "".join(out)


def main():
    rng = np.random.default_rng(1491)
    layers = [(DEEP, clouds(rng, .34, 26)), (WARM, clouds(rng, .24, 20))]
    body = "".join(f'<path fill="{c}" d="{trace(m, 30, 1.3, 1, 1200, 2)}"/>' for c, m in layers)
    taken = np.empty((31, 36), object)
    for i in np.ndindex(taken.shape):
        taken[i] = []
    for colour, count, (low, high) in SPECKS[::-1]:
        half = place(rng, count, low, high, taken)
        body += f'<path fill="{colour}" d="{path(half + [np.array((700, 1200)) - p for p in half])}"/>'
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 1200">' + f'<title>{title("card-back")}</title>'
           '<clipPath id="a"><rect width="1400" height="2400" rx="56"/></clipPath><g transform="scale(.5)">'
           f'<rect width="1400" height="2400" fill="{GROUND}" rx="56"/><g clip-path="url(#a)">{body}</g></g></svg>\n')
    (WORK / "out").mkdir(parents=True, exist_ok=True)
    (WORK / "out" / "card-back.svg").write_text(svg, encoding="utf-8", newline="\n")
    print(f"card-back: {len(svg) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
