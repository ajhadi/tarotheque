"""The thin lines in shell gold on some of the clothes, and a few other light lines. On the scans they are worn and faint, so every
line has a guide drawn by hand along what is left of it, and is then pulled onto the trace itself. All places are in card units."""
import cv2
import numpy as np

import letters
import lines
import repair
from flat import FRAME, blur, path, straight

GOLD, FINE = "#f3cd8d", 2.0                 # the units a line may be measured in are those of the card; two pixels each are enough here


def even(points, step):
    """Points at equal distances along a line."""
    long = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(points, axis=0).T))])
    n = max(2, int(round(long[-1] / step)) + 1)
    return np.stack([np.interp(np.linspace(0, long[-1], n), long, points[:, i]) for i in (0, 1)], 1)


def ticks(edge, step, length, lean=0.0):
    """Short strokes side by side along an edge, like a fringe. A positive length points to the left of the way the edge is drawn."""
    p = even(repair.curve(edge, True), step)
    way = np.gradient(p, axis=0)
    way /= np.maximum(np.hypot(*way.T), 1e-6)[:, None]
    up = np.stack([way[:, 1], -way[:, 0]], 1)
    return [[a, a + length * u + lean * length * w] for a, u, w in zip(p, up, way)]


def rays(centre, near, far, first, last, count):
    """Straight lines that spread from a centre; every second one is shorter."""
    out = []
    for i, a in enumerate(np.deg2rad(np.linspace(first, last, count))):
        d = np.array([np.cos(a), np.sin(a)])
        out.append([np.array(centre) + near * d, np.array(centre) + (far if i % 2 else near + .72 * (far - near)) * d])
    return out


def star(centre, r):
    """A small star of eight fine rays, every second one shorter."""
    out = []
    for i in range(4):
        d = np.array([np.cos(np.pi / 4 * i), np.sin(np.pi / 4 * i)]) * r * (.68 if i % 2 else 1)
        out.append([np.array(centre) - d, np.array(centre) + d])
    return out


def net(shape, families):
    """Families of parallel lines (direction in degrees, distance, a point on one of them) across a piece of cloth."""
    q, out = np.array(shape, float), []
    for angle, gap, on in families:
        t = np.deg2rad(angle)
        along, over = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
        s, r = (q - on) @ along, (q - on) @ over
        for k in range(int(np.ceil(r.min() / gap)), int(r.max() // gap) + 1):
            out.append([np.array(on) + k * gap * over + v * along for v in np.linspace(s.min(), s.max(), 9)])
    return out


# card: (lines, width, how far a line may be pulled, shape outside which nothing is drawn or None)
HEM = [(218, 360), (210, 379), (207, 402), (208, 426), (213, 446), (229, 462), (253, 475), (278, 487), (303, 499), (326, 508), (346, 506), (354, 487), (362, 467), (370, 442)]
SKIRT = [(193, 352), (183, 379), (180, 408), (185, 441), (196, 466), (217, 487), (241, 501), (266, 513), (295, 525), (324, 529), (349, 523), (366, 511)]
ROBE = [(322, 560), (400, 535), (480, 520), (560, 495), (590, 560), (604, 700), (604, 955), (560, 960), (500, 905), (420, 870), (330, 800), (318, 700)]
BACK = [(405, 262), (470, 318), (540, 348), (566, 380), (556, 430), (470, 470), (402, 480)]
SLEEVE = [(318, 262), (400, 255), (402, 480), (392, 545), (345, 560), (288, 485), (300, 400)]
STARS = [(229, 242), (293, 226), (259, 263), (174, 276), (293, 287), (368, 226), (435, 236), (488, 264), (417, 272), (452, 297), (535, 302), (117, 340), (153, 372), (99, 417), (580, 438)]     # on the globe of trump XXI
LINES = {
    "the-moon": [(net(ROBE, [(-28, 33.5, (520, 715)), (48, 38, (528, 741))]), 1.5, 9, ROBE), (net(BACK, [(-33, 36, (432, 434)), (53, 37.5, (467, 377))]), 1.5, 9, BACK),
                 (net(SLEEVE, [(-21, 36, (360, 309)), (84, 37, (362, 400))]), 1.5, 9, SLEEVE)],
    "four-of-wands": [([
        [(407, 437), (403, 425), (407, 414), (417, 408), (427, 411), (433, 420), (432, 432), (424, 440), (416, 437), (413, 429), (418, 421)],
        [(484, 471), (480, 458), (484, 447), (495, 440), (508, 439), (520, 445), (527, 456), (528, 468), (521, 479), (510, 484), (499, 481), (494, 472), (497, 463), (505, 460), (511, 467)],
        [(497, 577), (494, 563), (499, 549), (510, 541), (522, 540), (533, 546), (538, 557), (536, 569), (528, 577), (518, 578), (512, 570), (517, 562)],
        [(421, 380), (433, 393), (445, 408), (455, 430), (461, 452), (463, 475), (466, 493), (476, 507), (494, 515), (515, 518)],
        [(432, 378), (446, 394), (455, 408), (462, 425), (466, 442)],
        [(505, 522), (522, 517), (540, 521), (553, 533), (561, 549), (564, 568), (560, 586), (551, 602)],
        [(368, 581), (388, 589), (411, 585), (427, 574)]], 2.2, 3, None),
        ([[(499, 578), (507, 587), (517, 589), (525, 583)]], 5, 0, None)],
    "king-of-pentacles": [([
        [(310, 404), (298, 402), (290, 391), (289, 377), (296, 366), (307, 362), (316, 368), (318, 379), (313, 388), (304, 388), (302, 379)],
        [(388, 401), (381, 390), (381, 376), (389, 366), (402, 363), (415, 369), (423, 382), (421, 398), (411, 410), (399, 408), (393, 398), (394, 387), (402, 381), (408, 387)],
        [(341, 340), (347, 360), (348, 385), (344, 408), (333, 422), (316, 428), (297, 424), (281, 410), (274, 390)],
        [(354, 340), (355, 365), (356, 390), (360, 412), (374, 426), (394, 430), (414, 424), (427, 408), (431, 388)],
        [(268, 346), (300, 339), (330, 341), (352, 340), (368, 335), (400, 331), (426, 332)],
        [(272, 432), (290, 446), (312, 445), (349, 442), (375, 445), (402, 446), (428, 442)]], 2.2, 3, None)],
    "knight-of-wands": [([
        [(394, 266), (390, 254), (394, 243), (404, 237), (414, 240), (420, 250), (418, 262), (409, 269), (401, 264), (402, 254), (409, 251)],
        [(428, 300), (426, 291), (431, 284), (437, 288), (435, 297), (430, 299)], [(383, 306), (394, 319), (408, 326)], [(428, 226), (436, 242), (437, 260), (430, 277)],
        [(184, 262), (200, 251), (224, 245), (250, 249), (262, 259), (282, 273), (311, 281), (316, 291)], [(276, 218), (288, 234), (297, 249), (308, 262)],
        HEM, [(p[0] + .16 * (290 - p[0]), p[1] + .14 * (410 - p[1])) for p in HEM[1:-1]]], 2, 3, None),
        (ticks(SKIRT, 6.5, 12), 1.8, 0, None)],
    "queen-of-wands": [([
        [(381, 1021), (399, 1023)], [(383, 1029), (400, 1031)], [(385, 1036), (385, 1054)], [(392, 1035), (392, 1054)], [(399, 1032), (399, 1052)],
        [(375, 1077), (376, 1067), (384, 1062), (393, 1065), (398, 1073), (396, 1081), (390, 1082)], [(376, 1074), (392, 1092), (413, 1112)]], 2.4, 2, None)],
    "page-of-cups": [([[(230, 533), (241, 540), (262, 554), (293, 568), (319, 579), (346, 586), (378, 594), (416, 594), (446, 589), (482, 585), (516, 580)]], 2.4, 3, None),
                     (ticks([(222, 556), (250, 572), (275, 585), (300, 595), (330, 606), (360, 613), (400, 617), (440, 616), (480, 610), (510, 601), (523, 595)], 7.5, 12), 3, 0, None)],
    "the-world": [(sum((star(p, 10) for p in STARS), []), 1.7, 0, None), (star((365, 284), 14), 2.6, 0, None)],
    "ace-of-pentacles": [(rays((347, 430), 60, 172, 0, 360, 121), 1.2, 0, None)],
}
TONE = {"ace-of-pentacles": ("#c8d6e6", .55), "the-moon": (GOLD, .62)}         # colour and strength where they are not those of the others
ON_BLUE = {"ace-of-pentacles", "the-world"}
LETTERS = {"queen-of-wands": [("D", 91, 126, 921, 954), ("P", 170, 201, 921, 954), (".", 209, 217, 921, 954)]}


def pulled(points, light, reach):
    """A guide moved sideways onto the lightest line within reach."""
    p = even(points, .5)
    if not reach or len(p) < 24:
        return p
    way = np.gradient(p, axis=0)
    side = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(np.hypot(*way.T), 1e-6)[:, None]
    step = np.arange(-reach, reach + .01, .5)
    at = (p[:, None] + side[:, None] * step[None, :, None] - FRAME[:2]) * FINE
    seen = cv2.remap(light, at[..., 0].astype(np.float32), at[..., 1].astype(np.float32), cv2.INTER_LINEAR)
    return p + side * (step[0] + .5 * path(blur(seen, .8) - .012 * step ** 2, .5))[:, None]


def cloth(card, f, hexes):
    """Where light lines may be: on the red and purple cloth, for the Ace of Coins on the blue disc. At two pixels a unit."""
    rgb = np.float32([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for h in hexes])
    lab = cv2.cvtColor(rgb[None], cv2.COLOR_RGB2LAB)[0]
    good = lab[:, 2] < -8 if card in ON_BLUE else lab[:, 1] > 8
    good[0] = False
    high, wide = (round((FRAME[i + 2] - FRAME[i]) * FINE) for i in (1, 0))
    return good[cv2.resize(f.astype(np.int32), (wide, high), interpolation=cv2.INTER_NEAREST)]


def curves(card, where):
    """The lines of a card as (width, points), only where `where` (at two pixels a unit) allows it."""
    bgr = straight(card, FINE)[0]
    dark = lines.darkness(bgr)
    light = blur(-dark, .7) - blur(-dark, 3.2)
    light = np.clip(light / (blur(np.abs(light), 12) + .01), -1, 2.5)
    for guides, width, reach, shape in LINES.get(card, ()):
        room = where & repair.fill(where.shape, shape, FINE) if shape else where
        for g in guides:
            p = pulled(repair.curve(g, True), light, reach)
            x, y = ((p - FRAME[:2]) * FINE).astype(int).T
            good = (x >= 0) & (y >= 0) & (x < room.shape[1]) & (y < room.shape[0])
            good[good] = room[y[good], x[good]]
            for run in np.split(np.arange(len(p)), np.flatnonzero(np.diff(good.astype(int))) + 1):
                if good[run[0]] and len(run) > 9:
                    yield width, even(p[run], 5)


def signs(card, shape, scale):
    """The light letters of a card as a mask."""
    page = np.zeros((shape[0] * 3, shape[1] * 3), np.uint8)
    for words, x0, x1, y0, y1 in LETTERS.get(card, ()):
        letters.text(page, words, x0, x1, y0, y1, scale * 3, *FRAME[:2])
    return cv2.resize(page, shape[::-1], interpolation=cv2.INTER_AREA) > 120


def smooth(p):
    """A soft curve through the points as path data, in half units."""
    q = np.round(p * 2).astype(int)
    if len(q) < 3:
        return "M" + "L".join(f"{x} {y}" for x, y in q)
    middle = np.round((q[1:-2] + q[2:-1]) / 2).astype(int) if len(q) > 3 else q[:0]
    ends = np.concatenate([middle, q[-1:]])
    return f"M{q[0][0]} {q[0][1]}" + "".join(f"Q{a} {b} {c} {d}" for (a, b), (c, d) in zip(q[1:-1], ends))


def layer(card, where):
    """The light lines of a card as SVG, for a drawing with two units to one of the card."""
    colour, strength = TONE.get(card, (GOLD, .85))
    by = {}
    for width, p in curves(card, where):
        by.setdefault(width, []).append(smooth(p))
    return "".join(f'<path fill="none" stroke="{colour}" stroke-opacity="{strength:g}" stroke-width="{2 * w:g}" stroke-linecap="round" d="{"".join(d)}"/>' for w, d in by.items())
