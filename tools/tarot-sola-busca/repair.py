"""What the scans no longer show clearly, set right by hand: the silver shields, stains and leftovers of old letters.

All places are in card units (700 x 1200). The arms on the silver shields were scratched off. Three red bars, three silver
bars and a golden band can still be read on five of them, so these are drawn. What is lost stays plain silver.
"""
import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt

import letters
import paint
from flat import FRAME, blur
from repairs import BARE, CLEAR, CORDS, KEEP, PEN, RUB, SPOTS

SILVER, DULL, BRIGHT, RED, DARK_RED, GOLD, DARK_GOLD = "#c4c2be", "#a09e9d", "#dedad0", "#a03339", "#7b272f", "#d8ad5a", "#b1853f"
LEFT, RIGHT, LOW = 66, 634, 1165            # the middle of the frame line: a shield that it cuts ends here

# shape = the shield, edge = its thick outline, bars = red, band = gold (upper edge, lower edge), lines = thin lines, round = drawn as a smooth curve
SHIELDS = {
    "the-magician": dict(
        round=True, edge=[[(440, 425), (429, 470), (420, 520), (408, 570), (396, 620), (381, 660), (373, 710), (371, 760), (378, 820), (390, 880), (401, 930), (409, 970), (421, 1010), (439, 1044), (466, 1071), (497, 1081), (528, 1073), (555, 1050), (576, 1018), (592, 984), (608, 956), (634, 926)]],
        close=[(RIGHT, 536), (560, 530), (512, 526), (484, 508), (466, 478), (456, 440)]),
    "the-emperor": dict(
        round=True, edge=[[(66, 374), (84, 346), (107, 321), (138, 296), (170, 274), (200, 258), (232, 248), (262, 245), (292, 252), (318, 269), (333, 296), (338, 330), (334, 360), (321, 390), (302, 417), (279, 441), (250, 464), (222, 482), (195, 496), (165, 508), (135, 516), (105, 519), (66, 516)]],
        close=[], bars=[[(60, 330), (80, 340), (153, 456), (185, 520), (105, 540), (60, 470)], [(125, 270), (187, 230), (300, 480), (253, 510)], [(214, 238), (330, 424), (380, 330), (290, 210)]],
        band=([(238, 246), (226, 275), (213, 300), (210, 325), (212, 360), (208, 390), (198, 416), (192, 442), (196, 470), (202, 500)], [(176, 262), (179, 285), (185, 305), (187, 340), (186, 370), (182, 396), (171, 420), (159, 450), (146, 480), (136, 520)])),
    "temperance": dict(
        round=False, edge=[[(252, 508), (261, 478), (282, 432), (313, 422), (359, 431), (373, 450), (401, 490), (437, 517)], [(467, 577), (465, 632), (472, 690), (474, 737), (447, 790), (421, 862), (416, 975), (416, 1092), (396, 1115), (376, 1146), (350, 1118), (324, 1094), (322, 1060), (312, 985), (296, 920), (284, 860), (243, 808), (227, 764), (204, 737), (201, 622)]],
        shape=[(252, 508), (261, 478), (282, 432), (313, 422), (359, 431), (373, 450), (401, 490), (437, 517), (416, 572), (426, 576), (450, 549), (460, 546), (467, 577), (465, 632), (472, 690), (474, 737), (447, 790), (421, 862), (416, 975), (416, 1092), (396, 1115), (376, 1146), (350, 1118), (324, 1094), (322, 1060), (312, 985), (296, 920), (284, 860), (243, 808), (227, 764), (204, 737), (201, 622), (236, 606), (262, 632), (282, 650), (287, 612), (276, 575), (262, 535)],
        bars=[[(240, 400), (400, 400), (450, 524), (318, 530), (240, 533)], [(190, 648), (262, 647), (327, 633), (480, 637), (480, 742), (401, 748), (369, 753), (190, 768)], [(270, 858), (430, 849), (430, 963), (270, 973)]],
        band=([(286, 612), (320, 626), (339, 650), (360, 681), (374, 709), (383, 744), (396, 764), (420, 775), (460, 786)], [(279, 646), (292, 656), (313, 684), (333, 711), (348, 739), (361, 764), (380, 792), (398, 822), (412, 866)]),
        lines=[[(357, 857), (361, 970), (369, 1060), (376, 1138)]], sign=("N", 317, 351, 778, 812)),
    "the-devil": dict(
        round=True, edge=[[(66, 740), (76, 718), (96, 702), (132, 696), (165, 701), (195, 717), (222, 745), (248, 787), (273, 848), (290, 902), (300, 956), (299, 996), (290, 1046), (270, 1088), (240, 1113), (206, 1108), (172, 1084), (142, 1053), (114, 1010), (92, 968), (66, 930)]],
        close=[], bars=[[(40, 781), (199, 736), (260, 700), (40, 640)], [(40, 860), (120, 837), (243, 801), (330, 776), (330, 858), (220, 880), (40, 912)], [(60, 1022), (120, 1005), (233, 969), (330, 942), (330, 994), (208, 1046), (120, 1086)]],
        band=([(60, 800), (80, 818), (99, 839), (116, 856), (157, 870), (191, 879), (210, 897), (225, 921), (250, 927), (285, 926), (310, 930)], [(60, 874), (78, 877), (103, 879), (141, 889), (178, 898), (199, 914), (212, 930), (228, 944), (256, 966), (276, 978), (310, 992)])),
    "ace-of-wands": dict(
        round=True, edge=[[(532, 856), (546, 843), (567, 835), (592, 840), (612, 858), (623, 886), (628, 920), (627, 962), (621, 1004), (611, 1038), (596, 1068), (576, 1098), (556, 1124), (531, 1142), (506, 1142), (489, 1128), (478, 1100), (470, 1060), (465, 1020), (465, 980), (470, 950), (481, 922)]],
        close=[(498, 922), (520, 928), (533, 916), (534, 885)], bars=[[(500, 820), (640, 820), (640, 896), (500, 876)], [(440, 940), (540, 939), (640, 946), (640, 993), (540, 989), (440, 986)], [(440, 1028), (550, 1022), (640, 1026), (640, 1086), (550, 1084), (440, 1086)]],
        band=([(528, 915), (556, 922), (573, 955), (584, 990), (593, 1022), (600, 1060), (604, 1100)], [(520, 922), (536, 950), (548, 990), (555, 1030), (561, 1070), (566, 1120)])),
    "ace-of-cups": dict(
        round=False, edge=[[(350, 716), (398, 736), (424, 742), (438, 780), (458, 820), (484, 860), (509, 893), (474, 930), (448, 970), (428, 1010), (416, 1050), (408, 1088), (396, 1102), (352, 1148), (304, 1098), (292, 1060), (284, 1012), (262, 966), (234, 926), (194, 893), (214, 876), (238, 848), (262, 798), (288, 740), (300, 736), (350, 716)]], close=[]),
    "ace-of-swords": dict(
        round=False, edge=[[(602, 689), (519, 699), (516, 740), (511, 778), (500, 800), (494, 820), (506, 850), (510, 895), (506, 925), (497, 966), (500, 982), (530, 1014), (560, 1062), (576, 1098), (588, 1132), (612, 1154), (634, 1160)], [(602, 689), (614, 726), (634, 756)]],
        shape=[(602, 689), (519, 699), (516, 740), (511, 778), (500, 800), (494, 820), (506, 850), (510, 895), (506, 925), (497, 966), (500, 982), (530, 1014), (560, 1062), (576, 1098), (588, 1132), (612, 1154), (634, 1160), (634, 756), (614, 726)],
        bars=[[(480, 680), (660, 680), (660, 764), (480, 768)], [(480, 836), (660, 838), (660, 920), (480, 922)], [(480, 996), (660, 994), (660, 1060), (480, 1064)]],
        band=([(490, 798), (510, 789), (540, 799), (562, 820), (600, 850), (640, 880)], [(490, 830), (508, 836), (536, 836), (560, 856), (600, 886), (640, 916)])),
    "ace-of-pentacles": dict(
        round=False, edge=[[(351, 208), (374, 230), (398, 236), (406, 256), (420, 284), (446, 306), (463, 316), (463, 478), (440, 492), (424, 508), (406, 536), (398, 572), (376, 600), (352, 618), (328, 600), (300, 576), (297, 540), (284, 506), (262, 482), (237, 470), (237, 318), (268, 288), (294, 256), (300, 234), (328, 232), (351, 208)]], close=[]),
}


def shapes(table, card, shape, scale):
    page = np.zeros(shape, bool)
    for points in table.get(card, ()):
        page |= fill(shape, points, scale)
    return page


def rubbed(card, shape, scale):
    return shapes(RUB, card, shape, scale)


def bare(card, shape, scale):
    return shapes(BARE, card, shape, scale)


def kept(card, shape, scale):
    return shapes(KEEP, card, shape, scale)


def clear(card, shape, scale):
    return shapes(CLEAR, card, shape, scale)


def cords(card, ink, f, scale):
    """The thin lines in the open sky that are red cords on the scan, at the places listed in CORDS."""
    if card not in CORDS:
        return np.zeros(ink.shape, bool)
    thick = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
    thick = cv2.dilate(thick, np.ones((5, 5), np.uint8)) > 0
    sky = cv2.resize((f == 0).astype(np.float32), ink.shape[::-1], interpolation=cv2.INTER_NEAREST)
    return ink & ~thick & (blur(sky, 6 * scale) > .5) & shapes(CORDS, card, ink.shape, scale)


def to_lab(hexes):
    rgb = np.float32([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for h in hexes])
    return cv2.cvtColor(rgb[None], cv2.COLOR_RGB2LAB)[0]


def lightness(hexes):
    """Lightness and strength of colour of every flat colour."""
    lab = to_lab(hexes)
    return lab[:, 0], np.hypot(lab[:, 1], lab[:, 2])


def closed(f, free, scale):
    """The areas in the colour of the sky that printed lines close off, numbered. A gap of up to 4 units in a line counts as closed."""
    room = (f == 0) & (cv2.erode(free.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
    parts = cv2.connectedComponents(room.astype(np.uint8), connectivity=4)[1]
    far, (y, x) = distance_transform_edt(parts == 0, return_indices=True)
    return np.where((f == 0) & (far < 9 * scale), parts[y, x], 0)


def spots(card, f, hexes, scale, lab, free):
    """Gives single places another colour, as listed in SPOTS."""
    f, hexes, open_sky = f.copy(), list(hexes), np.zeros(f.shape, bool)
    at = lambda p: (int((p[1] - FRAME[1]) * scale), int((p[0] - FRAME[0]) * scale))
    for place, colour, *only in SPOTS.get(card, ()):
        only = only[0] if only else None
        if only == "closed":                                                    # things as pale as the sky, one point in each area
            parts = closed(f, free, scale)
            found = [parts[at(p)] for p in place]
            if 0 in found:
                print(f"{card}: no closed area of sky at {[p for p, k in zip(place, found) if not k]}")
            where = np.isin(parts, found) & (parts > 0)
        elif isinstance(place, tuple):                                          # the separate areas at one or more points
            where = np.zeros(f.shape, bool)
            for p in (place if isinstance(place[0], tuple) else (place,)):
                if f[at(p)] == 0:
                    if colour != "sky":
                        print(f"{card}: there is only sky at {p}")
                    continue
                parts = cv2.connectedComponents((f == f[at(p)]).astype(np.uint8), connectivity=4)[1]
                where |= parts == parts[at(p)]
        else:
            where = fill(f.shape, place, scale)
        light, strong = lightness(hexes)
        if only == "sky":
            where &= f == 0
        elif only == "paint":
            where &= f != 0
        elif only == "light":                                                   # sky and pale paint
            where &= ((light > 66) | (f == 0).any() & (np.arange(len(hexes)) == 0))[f]
        elif only == "plain":                                                   # sky and everything that has hardly any colour
            where &= ((strong < 17) & (light > 42) | (np.arange(len(hexes)) == 0))[f]
        elif only == "purple":
            _, a, b = to_lab(hexes).T
            where &= ((a > 8) & (a < 34) & (b < .8 * a))[f] & (f != 0)
        elif only in ("near", "whole"):                                         # separate areas that lie in the shape for the most part
            n, parts = 0, np.zeros(f.shape, np.int32)
            for v in np.unique(f[where]):
                if v:
                    k, one = cv2.connectedComponents((f == v).astype(np.uint8), connectivity=4)
                    parts[one > 0] = one[one > 0] + n
                    n += k
            inside = np.bincount(parts[where], minlength=n + 1) > .6 * np.bincount(parts.ravel(), minlength=n + 1)
            inside[0] = False
            where = inside[parts]
            if only == "near":
                where &= paint.like_sky(f, lab, free)
        open_sky &= ~where
        if colour == "sky":
            f[where] = 0
            open_sky |= where
        elif colour == "blue":                                                  # blue cloth that has yellowed to grey on the scans
            for v in np.unique(f[where & (f != 0)]):
                if strong[v] < 15:
                    f[where & (f == v)] = len(hexes)
                    hexes.append(paint.to_hex([(light[v], -1.5, .1 * light[v] - 17)])[0])
        elif colour == "folds":                                                 # worn cloth: the folds run on from above and below
            step, mean = paint.tones(paint.run_on(lab, where & free, scale), where, np.ones(f.shape, bool), 5)
            f = np.where(where, step + len(hexes) - 1, f)
            hexes += paint.fresh(mean)
        elif isinstance(colour, list):                                          # every colour in the place moved: lighter, redder, yellower
            for v in np.unique(f[where & (f != 0)]):
                f[where & (f == v)] = len(hexes)
                hexes.append(paint.to_hex(to_lab(hexes[v:v + 1]) + np.float32(colour))[0])
        elif isinstance(colour, int):
            step, mean = paint.tones(lab, where, free, colour)
            f = np.where(where, step + len(hexes) - 1, f)
            hexes += paint.fresh(mean)
        elif isinstance(colour, tuple):
            f[where] = f[at(colour)]
        else:
            hexes.append(colour)
            f[where] = len(hexes) - 1
    return paint.gaps(f, lab, free, scale, open_sky), hexes


def pen(card, shape, scale):
    """Outlines that the scan shows too weakly, drawn by hand along the original ones: thin at the ends, like an engraved line."""
    page = np.zeros(shape, np.uint8)
    for points, width in PEN.get(card, ()):
        if len(points) == 1:                                                    # a dot, such as the iris of an eye
            x, y = (np.array(points[0], float) - FRAME[:2]) * scale * 16
            cv2.circle(page, (int(round(x)), int(round(y))), int(round(width / 2 * scale * 16)), 255, -1, cv2.LINE_AA, 4)
            continue
        p = curve(points, True)
        way = np.gradient(p, axis=0)
        side = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(np.hypot(*way.T), 1e-6)[:, None]
        long = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        half = width / 2 * (.4 + .6 * np.sqrt(np.clip(np.minimum(long, long[-1] - long) / 14, 0, 1)))
        cv2.fillPoly(page, [put(np.concatenate([p + side * half[:, None], (p - side * half[:, None])[::-1]]), scale)], 255, cv2.LINE_AA, 4)
    return page > 127


def curve(points, smooth):
    """The points themselves, or a smooth curve through them (Catmull-Rom)."""
    p = np.array(points, float)
    if not smooth or len(p) < 3:
        return p
    q = np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    t = np.linspace(0, 1, 9)[:-1, None]
    out = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.concatenate(out + [p[-1:]])


def outline(card):
    """The shield as one closed shape."""
    s = SHIELDS[card]
    return np.array(s["shape"], float) if "shape" in s else np.concatenate([curve(s["edge"][0], s["round"]), np.array(s["close"], float).reshape(-1, 2)])


def put(points, scale):
    return np.round((np.array(points, float) - FRAME[:2]) * scale * 16).astype(np.int32)


def fill(shape, points, scale):
    page = np.zeros(shape, np.uint8)
    cv2.fillPoly(page, [put(points, scale)], 1, cv2.LINE_8, 4)
    return page > 0


def strokes(shape, lines, scale, thick):
    page = np.zeros(shape, np.uint8)
    for points in lines:
        cv2.polylines(page, [put(points, scale)], False, 255, max(1, round(thick * scale)), cv2.LINE_AA, 4)
    return page > 127


def moved(mask, x, y):
    return cv2.warpAffine(mask.astype(np.uint8), np.float32([[1, 0, x], [0, 1, y]]), mask.shape[::-1]) > 0


def shield(card, ink, f, shade, hexes, scale):
    """Replaces the damaged silver by a clean shield with its outline. `ink` and `shade` have the full size, `f` half of it."""
    if card not in SHIELDS:
        return ink, f, shade, hexes
    s, whole, half = SHIELDS[card], outline(card), scale / 2
    edges = [curve(e, s["round"]) for e in s["edge"]]
    band = [curve(e, True) for e in s.get("band", ())]
    ribbon = np.concatenate([band[0], band[1][::-1]]) if band else np.zeros((3, 2))

    area = fill(ink.shape, whole, scale)
    old = area | strokes(ink.shape, edges, scale, 17)
    cloth = fill(ink.shape, ribbon, scale) & area
    bars = strokes(ink.shape, [b + b[:1] for b in s.get("bars", ())] + s.get("lines", []), scale, 2.6) & area & ~cloth
    thin = strokes(ink.shape, band, scale, 2.8) & area
    page = np.zeros(ink.shape, np.uint8)
    if "sign" in s:
        letters.text(page, *s["sign"], scale, *FRAME[:2])
    outer = strokes(ink.shape, edges, scale, 10)
    ink = ink & ~old | bars | thin | outer | (page > 120)

    small = fill(f.shape, whole, half)
    near = strokes(f.shape, edges, half, 19) & ~small                           # the dark rest of the old outline
    y, x = distance_transform_edt(near | small, return_distances=False, return_indices=True)
    f = np.where(near, f[y, x], f)
    n, hexes = len(hexes), list(hexes) + [SILVER, DULL, BRIGHT, RED, DARK_RED, GOLD, DARK_GOLD]
    red = np.zeros(f.shape, bool)
    for b in s.get("bars", ()):
        red |= fill(f.shape, b, half)
    kind = np.where(fill(f.shape, ribbon, half), 5, np.where(red, 3, 0))         # silver, red or gold
    core = cv2.erode(small.astype(np.uint8), np.ones((9, 9), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=1) > 0
    deep = .13 * min(np.ptp(whole, 0))                                           # how far the shadow of the edge reaches
    dark = small & ~moved(small, -deep * half, -.6 * deep * half)                # the side turned away from the light
    light = core & ~moved(core, .7 * deep * half, .4 * deep * half) & (kind == 0)
    tone = np.where(dark, kind + 1, np.where(light, 2, kind))
    f = np.where(small, n + tone, f)

    side = area & ~moved(area, -1.7 * deep * scale, -deep * scale)
    yy, xx = np.mgrid[:ink.shape[0], :ink.shape[1]] / scale
    lines = np.abs((yy + .22 * xx) % 5 - 2.5) < .75
    return ink, f, (shade & ~old) | (side & lines & ~ink), hexes
