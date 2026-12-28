"""Draws the names on the cards with one alphabet of Roman capitals, made after the originals.

Every letter is a list of strokes in a box one unit high, with the baseline at 0:
L = straight stroke (x0, y0, x1, y1, width), A = part of an ellipse (cx, cy, rx, ry, from, to in degrees), S = serif (x, y, half length).
"""
import cv2
import numpy as np

THICK, THIN, SERIF = .14, .075, .05
_stem = lambda x, top=.1, foot=.1: [("L", x, 0, x, 1, THICK)] + ([("S", x, 0, foot)] if foot else []) + ([("S", x, 1, top)] if top else [])
_P = _stem(.17, .11) + [("A", .24, .735, .32, .245, -90, 90), ("L", .17, .975, .25, .975, .05), ("L", .17, .495, .25, .495, .05)]
_E = _stem(.17, 0, 0) + [("L", .06, .97, .55, .97, .06), ("L", .55, .99, .56, .8, .05), ("L", .17, .52, .45, .52, .055), ("L", .45, .62, .45, .42, .05)]
LETTERS = {
    "A": (.84, [("L", .11, 0, .43, 1, THIN), ("L", .40, 1.02, .73, 0, THICK), ("L", .2, .34, .63, .34, .055), ("S", .11, 0, .09), ("S", .73, 0, .1)]),
    "B": (.68, _stem(.17, .11, .11) + [("A", .22, .755, .27, .225, -90, 90), ("A", .22, .265, .34, .245, -90, 90)] + [("L", .17, y, .24, y, .05) for y in (.975, .52, .025)]),
    "C": (.80, [("A", .46, .5, .39, .48, 42, 318), ("L", .74, .9, .76, .66, .05), ("L", .74, .1, .78, .3, .04)]),
    "D": (.84, _stem(.17, .11, .11) + [("A", .28, .5, .46, .475, -90, 90), ("L", .17, .975, .3, .975, .05), ("L", .17, .025, .3, .025, .05)]),
    "E": (.64, _E + [("L", .06, .03, .57, .03, .06), ("L", .57, .01, .59, .22, .05)]),
    "F": (.60, _E + [("S", .17, 0, .11)]),
    "H": (.90, _stem(.17) + _stem(.73) + [("L", .17, .5, .73, .5, .055)]),
    "I": (.36, _stem(.18)),
    "L": (.62, _stem(.17, .11, 0) + [("L", .06, .03, .56, .03, .06), ("L", .56, .01, .58, .24, .05)]),
    "M": (1.04, [("L", .15, 0, .22, 1, THIN), ("L", .2, 1, .52, .08, THICK), ("L", .52, .08, .83, 1, THIN), ("L", .82, 1, .89, 0, THICK), ("S", .15, 0, .09), ("S", .89, 0, .1), ("S", .15, 1, .06), ("S", .87, 1, .06)]),
    "N": (.90, [("L", .16, 0, .16, 1, THIN), ("L", .74, 0, .74, 1, THIN), ("L", .13, 1, .76, 0, THICK), ("S", .16, 0, .09), ("S", .74, 1, .09), ("S", .1, 1, .07)]),
    "O": (.92, [("A", .46, .5, .40, .485, 0, 360)]),
    "P": (.64, _P),
    "R": (.76, _P + [("L", .32, .5, .64, .02, THICK), ("S", .67, .02, .06)]),
    "S": (.60, [("A", .3, .745, .2, .235, 25, 270), ("A", .3, .265, .225, .245, -155, 90), ("L", .5, .93, .5, .74, .045), ("L", .08, .06, .08, .27, .045)]),
    "T": (.78, _stem(.39, 0) + [("L", .05, .97, .73, .97, .06), ("L", .06, .99, .05, .8, .05), ("L", .72, .99, .73, .8, .05)]),
    "V": (.84, [("L", .1, 1, .44, 0, THICK), ("L", .42, 0, .74, 1, THIN), ("S", .1, 1, .1), ("S", .74, 1, .09)]),
    "X": (.84, [("L", .12, 1, .72, 0, THICK), ("L", .12, 0, .72, 1, THIN), ("S", .12, 1, .09), ("S", .72, 0, .09), ("S", .12, 0, .08), ("S", .72, 1, .08)]),
    ".": (.34, [("A", .17, .42, .045, .045, 0, 360)]),
    "-": (.42, [("L", .08, .42, .36, .5, .07)]),
    " ": (.4, []),
}
LETTERS["×"] = (1.2, [(k, x * 1.43, y, z * 1.43 if k == "L" else z, *more) for k, x, y, z, *more in LETTERS["X"][1]])      # the wide X of trump XXI
LETTERS["@"] = (LETTERS["O"][0], LETTERS["O"][1] + [(s[0], s[1] + .04, *s[2:3], s[3] + .04, *s[4:]) if s[0] == "L" else (s[0], s[1] + .04, *s[2:]) for s in LETTERS["A"][1]])      # the A over the O of Bocho

# text, left, right, top and baseline in card units
NAMES = {
    "the-fool": [("MA", 82, 141, 227, 255), ("TO.", 541, 612, 226, 255)],
    "the-magician": [("PANFIL", 97, 352, 57, 94), ("IO", 548, 604, 60, 97), (".I.", 104, 160, 734, 772)],
    "the-empress": [("LENPIO", 450, 606, 60, 90)],
    "the-emperor": [(".MARIO.", 192, 390, 1106, 1135)],
    "the-hierophant": [(".CATVLO.", 364, 608, 98, 132)],
    "the-lovers": [(".SESTO", 86, 248, 85, 119)],
    "the-chariot": [("DEO", 78, 151, 50, 80), ("TAVRO", 178, 341, 50, 80), (".VII.", 82, 148, 779, 803)],
    "justice": [("NERONE.", 259, 442, 169, 197)],
    "the-hermit": [(".FALCO.", 301, 501, 60, 93)],
    "wheel-of-fortune": [(".VENTV-", 76, 280, 1042, 1071), ("RIO.", 131, 230, 1083, 1113)],
    "strength": [("TVLIO.", 111, 246, 67, 100)],
    "the-hanged-man": [("CARB-", 464, 612, 58, 86), ("ONE.", 479, 576, 93, 120)],
    "death": [("CATO", 84, 216, 57, 84), ("NE.", 119, 200, 104, 133)],
    "temperance": [(".B@CHO.", 376, 602, 66, 101)],
    "the-devil": [(".METELO.", 249, 494, 67, 101)],
    "the-tower": [(".OLIVO.", 399, 603, 303, 333)],
    "the-star": [("IPEO.", 166, 291, 53, 84), ("XVII", 76, 152, 433, 459), (".", 129, 138, 409, 435), (".", 143, 152, 409, 435)],
    "the-moon": [(".LENTVLO.", 337, 591, 55, 87)],
    "the-sun": [("SABINO.", 315, 519, 53, 85)],
    "judgement": [("NENBROTO.", 306, 594, 55, 87)],
    "the-world": [("NABVCHODENASOR.", 93, 598, 85, 119), ("×", 80, 112, 674, 700), ("×", 119, 156, 677, 706), ("I", 161, 173, 681, 708), (".", 74, 83, 674, 704), (".", 182, 191, 686, 712)],
    "knight-of-wands": [(".AP", 90, 170, 77, 110), ("OLINO.", 271, 449, 77, 110)],
    "queen-of-wands": [("PALAS.", 394, 602, 88, 123)],
    "king-of-wands": [("LEVIO", 77, 221, 53, 84), ("PLAVT", 464, 617, 53, 81), ("O", 551, 579, 87, 113), (".R.", 541, 590, 123, 150)],
    "knight-of-cups": [("NATANABO.", 140, 459, 58, 91)],
    "queen-of-cups": [(".POLISENA", 95, 402, 142, 175)],
    "king-of-cups": [("LVCIO", 410, 551, 253, 282), ("CECILI-", 420, 570, 293, 322), ("O.R.", 421, 530, 338, 366)],
    "knight-of-swords": [("AMON", 78, 238, 63, 93), ("E.", 326, 360, 63, 93)],
    "queen-of-swords": [("OLINP-", 206, 376, 371, 398), ("I", 243, 257, 419, 444), ("A.", 271, 308, 419, 444)],
    "king-of-swords": [("ALE", 82, 147, 50, 82), ("CXANDRO", 223, 467, 50, 82), ("M.", 554, 600, 50, 82)],
    "knight-of-pentacles": [("SARAFI-", 366, 622, 71, 102), ("NO.", 477, 566, 127, 158)],
    "queen-of-pentacles": [("ELENA.", 383, 592, 143, 175)],
    "king-of-pentacles": [("R.", 269, 306, 1069, 1097), ("FILIPO", 357, 519, 1093, 1121)],
}


def stroke(page, s, put):
    """One stroke of a letter as a filled shape. `put` turns letter coordinates into pixels."""
    if s[0] == "S":
        s = ("L", s[1] - s[3], s[2] + (.02 if s[2] < .5 else -.02), s[1] + s[3], s[2] + (.02 if s[2] < .5 else -.02), SERIF)
    if s[0] == "L":
        a, b = np.array(s[1:3], float), np.array(s[3:5], float)
        n = np.array([a[1] - b[1], b[0] - a[0]]) / max(np.hypot(*(b - a)), 1e-6) * s[5] / 2
        shape = np.array([a + n, b + n, b - n, a - n])
    else:
        _, cx, cy, rx, ry, t0, t1 = s
        t = np.deg2rad(np.linspace(t0, t1, 60))
        w = (THIN * .8 + (THICK - THIN * .8) * np.cos(t) ** 2) / 2 if rx > .1 else np.full(60, .045)       # thick at the sides, thin above and below
        shape = np.concatenate([np.stack([cx + (rx - w + k * w) * np.cos(t), cy + (ry - w * .6 + k * w * .6) * np.sin(t)], 1)[::k] for k in (1, -1)])
    cv2.fillPoly(page, [np.round(put(shape) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)


def text(page, words, x0, x1, y0, y1, scale, left, top):
    """One line of letters between x0 and x1, from the top y0 to the baseline y1."""
    high = y1 - y0
    wide = sum(LETTERS[c][0] for c in words) * high
    narrow, gap = min(1, (x1 - x0) / wide), max(0, x1 - x0 - wide) / max(len(words) - 1, 1)
    x = x0
    for c in words:
        put = lambda p, x=x: np.stack([(x + p[:, 0] * high * narrow - left) * scale, (y1 - p[:, 1] * high - top) * scale], 1)
        for s in LETTERS[c][1]:
            stroke(page, s, put)
        x += LETTERS[c][0] * high * narrow + gap


def boxes(shape, card, scale, left, top, more):
    """The boxes around the names of a card as a mask, `more` card units larger on every side."""
    mask = np.zeros(shape, bool)
    for _, x0, x1, y0, y1 in NAMES.get(card, ()):
        a, b, c, d = (int(v * scale) for v in (y0 - more - top, y1 + more - top, x0 - more - left, x1 + more - left))
        mask[max(a, 0):b, max(c, 0):d] = True
    return mask


def write(shape, card, scale, left, top):
    """The names of a card as a mask, the zones where traced letters have to go, and the boxes where every traced line has to go."""
    fine = 3
    page = np.zeros((shape[0] * fine, shape[1] * fine), np.uint8)
    for words, x0, x1, y0, y1 in NAMES.get(card, ()):
        text(page, words, x0, x1, y0, y1, scale * fine, left, top)
    return cv2.resize(page, shape[::-1], interpolation=cv2.INTER_AREA) > 120, boxes(shape, card, scale, left, top, 9), boxes(shape, card, scale, left, top, 3)
