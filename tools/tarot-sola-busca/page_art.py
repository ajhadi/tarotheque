"""The pictures of the library page, cut from the cards: python page_art.py

Writes work/page-land.svg (the horizon, repeats sideways), page-tree.svg, page-capital.svg, page-shaft.svg (repeats downwards),
page-foot.svg, page-clouds.svg and page-title.svg. One unit in them is half a card unit. index.html holds a copy of each.
"""
import cv2
import numpy as np

import build
import letters
import paint
import repair
import shading
from flat import FRAME, SCALE

R = .9                                      # pixels per card unit while the pieces are put together
INK = build.INK
TONES = ("#6e5440", "#94744f", "#c1955a", "#dcab66", "#f0c987")         # the ground of all cards in one set of colours, dark to light
STEPS = (46, 60, 69, 80)                    # lightness between two of them
STONE = ("#7d4a5c", "#b06f73", "#d48b8c")   # the purple marble of trump XV

# Horizon: card, first and last x, height of the horizon line at both ends, and what stands above the line
LAND = (
    ("two-of-wands", 398, 578, 990, 984, ([(408, 940), (438, 940), (446, 992), (400, 992)], [(476, 915), (504, 915), (520, 978), (520, 988), (476, 988)])),
    ("five-of-cups", 513, 604, 917, 917, ()),
    ("the-hanged-man", 166, 330, 937, 937, ()),
    ("six-of-swords", 166, 282, 912, 912, ()),
    ("five-of-wands", 92, 342, 944, 949, ()),
)
JOINT = 10                                  # the pieces overlap by twice this, and the joint wanders inside
ABOVE, BELOW = 70, 190                      # how far a piece reaches above and below the horizon line

# Page of Swords: the tree, without the lute and the sword in front of it
TREE = (338, 28, 628, 962)
TREE_OUTLINE = [(366, 250), (366, 60), (480, 28), (560, 28), (607, 100), (616, 142), (624, 165), (613, 190), (622, 215), (610, 236), (625, 252), (608, 270), (616, 284), (590, 292), (572, 299), (552, 318),
                (520, 342), (497, 356), (499, 430), (503, 470), (496, 518), (477, 550), (466, 575), (478, 592), (476, 622), (452, 640), (442, 676), (462, 684), (474, 712), (484, 728), (497, 716), (530, 710), (554, 699),
                (558, 706), (546, 738), (520, 744), (508, 753), (546, 752), (552, 790), (540, 795), (525, 782), (505, 792), (501, 815), (505, 845), (512, 862), (535, 850), (552, 852), (574, 870), (600, 895), (613, 925),
                (622, 962), (338, 962), (346, 945), (362, 913), (380, 892), (396, 888), (406, 880), (411, 850), (402, 812), (384, 792), (380, 765), (400, 760), (390, 730), (384, 690), (396, 640), (408, 600), (426, 566), (446, 548), (462, 525),
                (472, 500), (474, 482), (464, 478), (464, 410), (461, 400), (461, 366), (452, 352), (440, 340), (430, 310), (436, 290), (420, 280)]
SWORD = [(560, 510), (605, 502), (650, 483), (700, 463), (750, 449), (800, 440), (850, 435), (900, 424), (962, 408)], [(560, 560), (605, 548), (650, 530), (700, 506), (750, 499), (800, 486), (850, 475), (900, 463), (962, 446)]
BARK = "#a98d74", "#c8ab90"
HILLS = [(338, 966), (346, 945), (362, 913), (380, 892), (396, 888), (416, 897), (424, 910), (424, 966)], [(510, 864), (535, 846), (556, 848), (580, 868), (606, 895), (618, 925), (626, 966), (474, 966), (482, 930), (496, 890)]
SLOPE = (340, 962), (347, 943), (363, 913), (381, 893), (400, 889)      # the left hill, where the page's leg stands on the card
BARK_LINES = (((466, 706), (468, 726), (463, 765), (457, 815), (452, 858), (440, 905), (432, 958)), ((484, 730), (478, 775), (470, 822), (466, 868), (452, 915), (446, 958)), ((497, 720), (488, 738), (484, 730), (474, 716)),
              ((492, 744), (490, 775), (483, 806)), ((474, 742), (471, 772)), ((462, 838), (457, 872), (448, 900)), ((476, 838), (472, 862)), ((446, 868), (438, 896)), ((458, 902), (452, 930)))
CROWN = [(490, 46), (500, 36), (514, 31), (530, 30), (546, 35), (557, 46)]

# Trump XV: the column
CAPITAL, SHAFT = (502, 288, 650, 380), (524, 388, 616, 1040)      # the capital in the middle of its box

# Ace of Swords: the clouds, and where their left upper corners are in the sky of the page. The heights are those of the gaps between the first rows of cards.
# The picture is as wide as 12 cards and ends at the right edge, so in a narrow window everything left of 1560 would lie behind the list of decks
CLOUDS = (([(74, 352), (108, 322), (160, 312), (300, 340), (300, 372), (74, 378)], (1560, 8)), ([(436, 500), (612, 500), (612, 560), (436, 560)], (3330, 606)), ([(94, 122), (331, 122), (331, 192), (94, 192)], (2790, 0)), ([(394, 316), (514, 316), (514, 390), (394, 390)], (1840, 600)))
SKY = 3800, 680                             # its size


def scene(card, strokes=False):
    """The lines of a card, its colours, and where it is not sky, all in R pixels per unit. On request also the thin strokes of the shadows, as curves in card units."""
    ink, f, colours, shade, _, lab, free = build.read(card)
    f, hexes = repair.spots(card, f, paint.fresh(colours), SCALE / 2, lab, free)
    size = round((FRAME[2] - FRAME[0]) * R), round((FRAME[3] - FRAME[1]) * R)
    curves = shading.as_curves(shade & ~ink)[0] / SCALE if strokes else None
    ink = cv2.resize(ink.astype(np.float32), size, interpolation=cv2.INTER_AREA) > .42
    f = cv2.resize(f.astype(np.float32), size, interpolation=cv2.INTER_NEAREST).astype(int)
    found = ink, np.array([(0, 0, 0)] + [rgb(h) for h in hexes[1:]], np.uint8)[f], f > 0
    return (*found, curves + np.tile([*FRAME[:2], 0], 3)[[0, 1, 0, 1, 0, 1, 2]]) if strokes else found


rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
lightness = lambda a: cv2.cvtColor(np.float32(a) / 255, cv2.COLOR_RGB2LAB)[..., 0]


def cut(a, x0, y0, x1, y1):
    """A box in card units."""
    r = lambda v, o: int(round((v - o) * R))
    return a[r(y0, FRAME[1]):r(y1, FRAME[1]), r(x0, FRAME[0]):r(x1, FRAME[0])].copy()


def fill(shape, points, left, top):
    """A polygon in card units as a mask."""
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.round((np.float64(points) - (left, top)) * R * 16).astype(np.int32)], 1, cv2.LINE_8, 4)
    return m > 0


def curve(points, n=40):
    """A smooth line through points."""
    p = np.float64(points)
    p = np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    parts = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p, p[1:], p[2:], p[3:])]
    return np.concatenate(parts + [p[-2:-1]])


def pen(ink, points, left, top, wide=4.6):
    """A line as the engraver cuts it: thin at both ends."""
    p = curve(points)
    for i, (x, y) in enumerate((p - (left, top)) * R):
        r = wide * R / 2 * min(1, .3 + 5 * min(i, len(p) - 1 - i) / len(p))
        cv2.circle(ink, (round(x * 16), round(y * 16)), round(r * 16), 1, -1, cv2.LINE_8, 4)


def thin(curves, where, left, top, right=0, down=0):
    """The strokes whose middle lies in a mask that starts at left and top, as paths. They can be moved to the right and down."""
    x, y = ((curves[:, i] + 2 * curves[:, i + 2] + curves[:, i + 4]) / 4 - o for i, o in ((0, left), (1, top)))
    x, y = (x * R).astype(int), (y * R).astype(int)
    ok = (x >= 0) & (y >= 0) & (x < where.shape[1]) & (y < where.shape[0])
    ok[ok] = where[y[ok], x[ok]]
    curves, out = curves[ok], ""
    group = np.digitize(curves[:, 6], (1.4, 2.1))
    for i, width in enumerate((1.1, 1.7, 2.5)):
        if (group == i).any():
            out += f'<path stroke-width="{2 * width:g}" d="{shading.curve_path(curves[group == i], 2, (right - left, down - top))}"/>'
    return f'<g fill="none" stroke="{build.SHADE}" opacity=".8">{out}</g>'


def layers(tone, colours, ink, strokes="", simple=1.0, small=7, wrap=(0, 0), coarse=1.0):
    """Paths for a map of colours (0 is empty) with the lines on top. Every colour reaches a little under the next one.
    wrap: a picture that repeats goes on for this many pixels (down, sideways) beyond its edges, so that no joint shows.
    coarse: less than 1 draws the lines with fewer points."""
    tone, ink = (np.pad(a, ((wrap[0],) * 2, (wrap[1],) * 2), "wrap") for a in (tone, ink))
    h, k = len(tone), 2 / R
    if coarse < 1:
        ink = cv2.resize(ink.astype(np.float32), None, fx=coarse, fy=coarse, interpolation=cv2.INTER_AREA) > .48
    size = np.bincount(tone.ravel(), minlength=len(colours) + 1)
    order = sorted((v for v in range(1, len(size)) if size[v]), key=lambda v: -size[v])
    out, left = "", np.isin(tone, order)
    for v in order:
        m = left if v == order[0] else cv2.dilate((tone == v).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        out += f'<path fill="{colours[v - 1]}" d="{build.trace(m & left, 30, 1.2, simple, h, k)}"/>'
    lines = f'<path fill="{INK}" d="{build.trace(ink, small, 1.15, .7 * simple, len(ink), k / coarse)}"/>'
    move = f' transform="translate({-wrap[1] * k:g} {-wrap[0] * k:g})"' if any(wrap) else ""
    return f"<g{move}>{out}</g>{strokes}<g{move}>{lines}</g>" if move else out + strokes + lines


def save(name, wide, high, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide:g} {high:g}">{body}</svg>'
    (build.WORK / f"page-{name}.svg").write_text(svg, encoding="utf-8")
    print(f"{name}: {wide:g} x {high:g}, {len(svg) / 1024:.1f} KB")


def land():
    """Pieces of five horizons in a row. The tones of the ground are brought to one set of colours."""
    high, start = int((ABOVE + BELOW) * R), int(ABOVE * R)
    wide = [int((x1 - x0) * R) for _, x0, x1, *_ in LAND]
    ink, tone, lap, rows = np.zeros((high, sum(wide)), bool), np.zeros((high, sum(wide)), int), int(JOINT * R), np.arange(high)[:, None]
    rng, joints = np.random.default_rng(3), []
    for _ in LAND:
        walk = np.cumsum(rng.normal(0, 1, high + 40))
        joints.append(np.clip((cv2.GaussianBlur(np.float32(walk)[None], (0, 0), 1.5)[0, 20:-20] - np.convolve(walk, np.ones(41) / 41, "valid")[:high]) * 3, 1 - lap, lap - 1).astype(int)[:, None])
    at = 0
    for n, (card, x0, x1, a, b, above) in enumerate(LAND):
        lines, colour, on = scene(card)
        line = (a + b) / 2
        box = x0 - JOINT, line - ABOVE, x1 + JOINT, line + BELOW
        lines, colour, on = (np.concatenate([v, np.repeat(v[-1:], high, 0)])[:high] for v in (cut(v, *box) for v in (lines, colour, on)))
        top = np.linspace(a, b, lines.shape[1]) - line + ABOVE
        plant = np.zeros(lines.shape, bool)
        for shape in above:
            plant |= fill(lines.shape, shape, x0 - JOINT, line - ABOVE)
        light = lightness(colour)
        t = np.digitize(light + 74 - np.median(light[int((ABOVE + 90) * R):]), STEPS) + 1
        near = (rows > (top - 7) * R) & (rows < (top + 9) * R) & (cv2.morphologyEx(lines.astype(np.uint8), cv2.MORPH_OPEN, np.ones((1, 9), np.uint8)) > 0)
        edge = cv2.GaussianBlur(np.float32(np.where(near.any(0), near.argmax(0), top * R))[None], (0, 0), 1)[0]
        dark = plant | (rows < edge + 14 * R)
        t[dark] = np.minimum(t[dark], 2)
        t[~(plant & on | (rows > edge + 1))] = 0
        foot = int((FRAME[3] - 18 - line + ABOVE) * R)                     # below this the card ends
        t[foot:], lines[foot:] = 4, False
        lines &= plant | (rows > (top - 3) * R)
        for v in (1, 2, 3, 5):                                             # patches of the open ground that are small or would end at a joint
            _, parts, stats, _ = cv2.connectedComponentsWithStats((t[start + int(48 * R):] == v).astype(np.uint8))
            for k in set(parts[:, :2 * lap].ravel()) | set(parts[:, -2 * lap:].ravel()) | set(parts[-1]) | set(np.flatnonzero(stats[:, 4] < 220)):
                if k:
                    t[start + int(48 * R):][parts == k] = 4
        cols = np.arange(lines.shape[1])[None]
        mine = (cols >= lap + joints[n]) & (cols < lap + wide[n] + joints[(n + 1) % len(LAND)])
        y, x = np.nonzero(mine)
        ink[y, (x + at - lap) % ink.shape[1]], tone[y, (x + at - lap) % ink.shape[1]] = lines[y, x], t[y, x]
        at += wide[n]
    save("land", tone.shape[1] * 2 / R, len(tone) * 2 / R, layers(tone, TONES, ink, simple=2, small=12, wrap=(0, 12), coarse=.8))


def tree():
    *found, curves = scene("page-of-swords", strokes=True)
    ink, colour, on = (cut(v, *TREE) for v in found)
    ink_there = ink.copy()
    left, top = TREE[:2]
    y, x = np.arange(len(ink))[:, None] / R + top, np.arange(ink.shape[1])[None] / R + left
    keep = fill(ink.shape, TREE_OUTLINE, left, top)
    a, b = (np.interp(y, *zip(*side)) for side in SWORD)
    gap = (x > a) & (x < b) & (y > 690)
    colour[gap] = rgb(BARK[0])
    colour[gap & (x > a * .45 + b * .55)] = rgb(BARK[1])
    on = keep & (on & ~gap | gap & (y > 700))
    mark = (ink & keep & ~gap).astype(np.uint8)
    mark[(x < 392) & (y > 880)] = 0
    for line in (*BARK_LINES, SLOPE):
        pen(mark, line, left, top)
    outside = fill(ink.shape, [(440, 20), (440, 46), *curve(CROWN), (640, 46), (640, 20)], left, top) & (y < 46)
    on &= ~outside
    mark[outside] = 0
    pen(mark, CROWN, left, top, 5)
    _, parts, stats, _ = cv2.connectedComponentsWithStats((on | (mark > 0)).astype(np.uint8))
    whole = parts == 1 + stats[1:, 4].argmax()
    line = fill(ink.shape, [(345, 355), (452, 355), (452, 368), (345, 368)], left, top) | fill(ink.shape, [(494, 356), (530, 356), (530, 367), (494, 367)], left, top)
    light = lightness(colour)
    bark = np.digitize(light, (46, 57, 66, 76)) + 1
    hill = fill(ink.shape, HILLS[0], left, top) | fill(ink.shape, HILLS[1], left, top)
    colours = palette(colour, bark, whole & on & ~hill, 5) + list(TONES)
    tone = np.where(hill, np.where(x < 392, 9, np.digitize(light, STEPS) + 6), bark)
    n, parts, stats, _ = cv2.connectedComponentsWithStats((on & whole & (mark == 0) & (tone == 5)).astype(np.uint8))
    beside = cv2.dilate((~keep).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    for i in set(parts[beside]) - {0}:                                     # crumbs of the sky's light spots
        if stats[i, 4] < 160 * R * R:
            tone[parts == i] = 0
    save("tree", ink.shape[1] * 2 / R, len(ink) * 2 / R, layers(np.where(whole & on, tone, 0), colours, whole & (mark > 0) | line & ink_there, thin(curves, on & whole & ~gap & (y > 52), left, top), simple=1.4, coarse=.9))


def palette(colour, levels, where, n):
    """The mean colour of every level."""
    return ["#%02x%02x%02x" % tuple(np.round(colour[where & (levels == v)].mean(0)).astype(int)) if (where & (levels == v)).any() else "#000000" for v in range(1, n + 1)]


def joint(cost):
    """The cheapest way through a band from its left to its right side, and its height in every column."""
    total = cost.copy()
    for i in range(1, cost.shape[1]):
        before = np.pad(total[:, i - 1], 2, constant_values=np.inf)
        total[:, i] += np.min([before[k:k + len(cost)] for k in range(5)], 0)
    path = [int(total[:, -1].argmin())]
    for i in range(cost.shape[1] - 2, -1, -1):
        low = max(path[-1] - 2, 0)
        path.append(low + int(total[low:path[-1] + 3, i].argmin()))
    return total[:, -1].min() / cost.shape[1], np.array(path[::-1])


def column():
    *found, curves = scene("the-devil", strokes=True)
    whole = [np.pad(v, ((0, 0), (0, int(30 * R))) + ((0, 0),) * (v.ndim - 2)) for v in found]
    # the shaft: between two heights where the marble looks alike, so that it can be repeated
    x0, y0, x1, y1 = SHAFT
    ink, colour, _ = (cut(v, *SHAFT) for v in whole)
    light = cv2.GaussianBlur(lightness(colour) - 45 * ink, (0, 0), 1)
    lap, best = int(70 * R), (np.inf, 0, 0, None)
    for a in range(0, int(110 * R), 3):
        for b in range(a + int(440 * R), len(light) - lap, 3):
            path = joint(np.abs(light[a:a + lap] - light[b:b + lap]) ** 1.5)
            best = min(best, (path[0], a, b, path[1]), key=lambda v: v[0])
    cost, a, b, path = best
    print(f"shaft from {y0 + a / R:.0f} to {y0 + b / R:.0f}, difference {cost:.1f}")
    row, col = np.mgrid[:b - a, :ink.shape[1]]
    source = a + path[None] + (row - path[None]) % (b - a), col
    ink, colour, high = ink[source], colour[source], (b - a) / R
    y = curves[:, 1] * .25 + curves[:, 3] * .5 + curves[:, 5] * .25
    edge = np.interp(curves[:, 2], x0 + np.arange(len(path)) / R, path) / R
    curves = curves[(y > y0 + a / R + edge) & (y < y0 + b / R + edge)]
    curves[:, 1:6:2] -= np.where(curves[:, 3] > y0 + b / R, high, 0)[:, None]
    pad = int(6 * R)
    wide = ink.shape[1] + 2 * pad
    mark, tone = (np.zeros((len(ink), wide), kind) for kind in (np.uint8, int))
    mark[:, pad:-pad] = ink
    light = lightness(colour)
    tone[:, pad:-pad] = np.digitize(light, (50, 60)) + 1
    tone[:, :pad], tone[:, -pad:] = tone[:, pad:pad + 1], tone[:, -pad - 1:-pad]
    t = np.linspace(0, 2 * np.pi, len(ink))
    for x, turn in ((pad - 1, 0), (wide - pad, 2)):                        # the outlines, a little unsteady, the same at both ends
        middle = x + .8 * np.sin(2 * t + turn) + .5 * np.sin(5 * t + turn)
        half = (2.4 + .5 * np.sin(3 * t + turn)) * R
        cols = np.arange(wide)[None]
        mark |= (np.abs(cols - middle[:, None]) < half[:, None]).astype(np.uint8)
        tone[cols < (middle - half)[:, None] if x < wide / 2 else cols > (middle + half)[:, None]] = 0
    save("shaft", wide * 2 / R, len(ink) * 2 / R, layers(tone, STONE, mark > 0, thin(curves, np.ones(ink.shape, bool), x0, y0 + a / R, pad / R), simple=1.4, wrap=(12, 0)))

    # the capital, closed on the right where the card ends. Upside down it is the foot
    x0, y0, x1, y1 = CAPITAL
    ink, colour, on = (cut(v, *CAPITAL) for v in whole)
    keep = fill(ink.shape, [(511, 292), (618, 290), (625, 301), (619, 311), (619, 354), (626, 363), (620, 372), (526, 374), (524, 362), (529, 354), (529, 322), (512, 310), (508, 300)], x0, y0)
    mark = (ink & keep).astype(np.uint8)
    for line in (((515, 292), (565, 291), (618, 291), (625, 301), (618, 311)), ((516, 292), (510, 300), (515, 310)), ((619, 311), (620, 333), (619, 354)), ((612, 355), (621, 355), (626, 363), (619, 371)), ((526, 373), (570, 374), (619, 371))):
        pen(mark, line, x0, y0, 5)
    light = lightness(colour)
    levels = np.digitize(light, (66, 85)) + 1
    tone = np.where(keep, levels, 0)
    wide, high, body = ink.shape[1] * 2 / R, len(ink) * 2 / R, layers(tone, palette(colour, levels, keep & on, 3), mark > 0)
    save("capital", wide, high, body)
    save("foot", wide, high, f'<g transform="matrix(1 0 0 -1 0 {high:g})">{body}</g>')


def clouds():
    ink, colour, on, curves = scene("ace-of-swords", strokes=True)
    light, body = lightness(colour), ""
    for shape, (x, y) in CLOUDS:
        p = np.float64(shape)
        box = *p.min(0), *p.max(0)
        i, o, t = (cut(v, *box) for v in (ink, on, light))
        keep = fill(i.shape, shape, *box[:2])
        tone = np.where(o & keep, np.digitize(t, (72,)) + 1, 0)
        body += f'<g transform="translate({2 * x} {2 * y})">{layers(tone, ("#a39086", "#f3dfca"), i & keep, thin(curves, o & keep, *box[:2]), simple=1.3)}</g>'
    save("clouds", 2 * SKY[0], 2 * SKY[1], body)


def lettering():
    """The word in two lines, as the cards write their longer names, in the alphabet of the cards. Q comes from S.P.Q.R on trump XII."""
    letters.LETTERS["Q"] = (.92, letters.LETTERS["O"][1] + [("L", .50, .12, .95, -.24, .11)])
    high, gap, between, fine = 100, 20, 46, 4
    letters.LETTERS["."] = (.34, [("L", .125, .405, .215, .495, .127)])
    lines = (".TAROT", "HEQVE.")
    natural = [sum(letters.LETTERS[c][0] for c in w) * high + gap * (len(w) - 1) for w in lines]
    wide = max(natural)
    page = np.zeros(((2 * high + between + 20) * fine, int(wide + 8) * fine), np.uint8)
    for i, word in enumerate(lines):
        top = 6 + i * (high + between)
        letters.text(page, word, 4, 4 + wide, top, top + high, fine, 0, 0)
    ys, xs = np.nonzero(page > 127)
    mask = page[ys.min():ys.max() + 1, xs.min():xs.max() + 1] > 127
    save("title", mask.shape[1] / fine * 2, len(mask) / fine * 2, f'<path d="{build.trace(mask, 4, 1, .4, len(mask), 2 / fine)}"/>')


if __name__ == "__main__":
    land(), tree(), column(), clouds(), lettering()
