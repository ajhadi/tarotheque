"""Draws the cards: python build.py the-fool queen-of-cups ..."""
import json
import os
import re
import sys
import time
import traceback

import cv2
import numpy as np

import clouds
import gold
import letters
import lines
import paint
import repair
import shading
from flat import FACES, FRAME, HERE, SCALE, blur, straight, title

sys.path.insert(1, str(HERE.parent / "tarot-svg"))
import card2svg  # noqa: E402  Potrace and the path writer of the Rider-Waite-Smith tool

INK, SHADE, CREAM, OCHRE, CORD = "#33201a", "#4b2c1e", "#f3dfb8", ("#dfc18d", "#c29d66"), "#7c2f2a"
SKY = ("#8da5cb", "#f8ebd2")                # the blue at the top and the cream at the horizon, as new
SCAN_SKY = np.float32([(86.92627, 4.8125, 13.5), (63.92212, 3.265625, -3.765625)])      # its cream and its blue in the scans, in Lab, measured beside the frame of all cards
LINE = 14.5                                 # thickness of the frame line, in card units
WORK = HERE / "work"
_tracer = None


def trace(mask, turd, corner, loose, height, scale):
    """The outline of a mask as a path."""
    global _tracer
    if _tracer is None:
        here = os.getcwd()
        os.chdir(os.environ.get("TRACER_HOME", HERE.parent / "tarot-svg"))
        _tracer = card2svg.Tracer()
        os.chdir(here)
    rows, cols = np.flatnonzero(mask.any(1)), np.flatnonzero(mask.any(0))
    if not len(rows):
        return ""
    y0, y1, x0, x1 = rows[0], rows[-1] + 1, cols[0], cols[-1] + 1                  # only the box around it, which is much faster
    path = _tracer(np.pad(mask[y0:y1, x0:x1].astype(np.uint8), 1), turd, corner, loose)
    path = re.sub(r"M\s*(-?[\d.]+)[\s,]+(-?[\d.]+)", lambda m: f"M{float(m[1]) + 10 * (x0 - 1):g} {float(m[2]) + 10 * (len(mask) - y1 - 1):g}", path)
    return card2svg.compact(path, height, scale)[0]


def striped_border():
    """Two tones of slanted ochre strokes, like a twisted cord, with mitred corners. The same for every card, in half card units."""
    x0, y0, x1, y1 = FRAME
    rng, tones, t = np.random.default_rng(7), ["", ""], np.linspace(0, 1.03, 104)                   # t: 0 at the edge of the card, 1 at the frame line
    sides = (((0, 0), (700, 0), (x1, y0), (x0, y0)), ((0, 1200), (700, 1200), (x1, y1), (x0, y1)), ((0, 0), (0, 1200), (x0, y1), (x0, y0)), ((700, 0), (700, 1200), (x1, y1), (x1, y0)))
    for q in sides:
        q = np.array(q, float)
        level = q[0][1] == q[1][1]
        along, across = (0, 1) if level else (1, 0)
        outer, inner = q[0][across], q[2][across]
        wide, length = abs(inner - outer), 700 if level else 1200
        first, last = (q[i][along] + (q[j][along] - q[i][along]) * t for i, j in ((0, 3), (1, 2)))  # the mitres
        slant, wave, thick = (1.55, .16, 13) if level else (1, .05, 14)            # the wide sides get the same strokes, only longer
        pitch = 39 if level else 42
        for s0 in np.arange(-2.5 * wide, length + 2.5 * wide, pitch):
            s0 += rng.uniform(-.06, .06) * pitch
            up = 1 if (inner > outer) == level else -1                   # every stroke leans to the right
            middle = s0 - up * slant * wide * (t - .5) + up * wave * wide * np.sin(2 * np.pi * t)
            for i, (part, shift) in enumerate(((1, 0), (.4, 3))):
                half, line = part * thick * (.62 + .38 * np.sin(np.pi * np.clip(t, 0, 1))) / 2 * rng.uniform(.9, 1.1), middle + shift
                spot = np.stack([line, outer + (inner - outer) * t], 1)[:, [along, across]]
                far = np.maximum(np.abs(spot - (350, 600)) - (350 - 28, 600 - 28), 0)
                inside = np.flatnonzero((line > first) & (line < last) & (np.hypot(*far.T) < 28 - 2))
                if len(inside) < 14:
                    continue
                k = np.linspace(inside[0], inside[-1], 4).round().astype(int)
                path = ""
                for side, k in ((-1, k), (1, k[::-1])):                              # one curve down, one back
                    p = np.stack([line[k] + side * half[k], spot[k][:, across]], 1)[:, [along, across]] * 2
                    bend = np.stack([(-5 * p[0] + 18 * p[1] - 9 * p[2] + 2 * p[3]) / 6, (2 * p[0] - 9 * p[1] + 18 * p[2] - 5 * p[3]) / 6, p[3]])
                    start = np.round(p[0]).astype(int)
                    path += ("L" if path else "M") + "%d %d" % tuple(start) + "c" + " ".join("%d" % v for v in (np.round(bend).astype(int) - start).ravel())
                tones[i] += path.replace(" -", "-") + "z"
    return tones


def analyse(card):
    """Everything that is read from the scan: lines, flat areas with their colours, shading strokes and the sky. Slow, so it is kept."""
    kept = WORK / "parts" / f"{card}.npz"
    if kept.exists():
        return dict(np.load(kept))
    bgr, _ = straight(card)
    dark = lines.darkness(bgr)
    force = lines.strength(dark)
    ink = lines.ink(force)
    b = round(LINE * SCALE)                 # under the frame line the picture goes on as it is beside it
    bgr, dark, force = (cv2.copyMakeBorder(a[b:-b, b:-b], b, b, b, b, cv2.BORDER_REPLICATE) for a in (bgr, dark, force))
    ink[:b] = ink[-b:] = ink[:, :b] = ink[:, -b:] = False
    lab = paint.to_lab(paint.without_lines(bgr, force))
    half = lab.shape[1::-1]
    shrink = lambda a: cv2.resize(a.astype(np.float32), half, interpolation=cv2.INTER_AREA)
    share = shrink(ink)
    lined = cv2.dilate((share > .15).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    f, colours, sky = paint.areas(lab, share > .4, shrink(lines.barrier(force)) > .3, lined, *SCAN_SKY)
    zone = cv2.erode(cv2.morphologyEx((f == 0).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), np.ones((5, 5), np.uint8))
    ink |= lines.signs(dark, cv2.resize(zone, ink.shape[1::-1], interpolation=cv2.INTER_NEAREST) > 0)
    colours, cover = paint.shades(f, colours)
    shade = shading.strokes(shrink(dark), shrink(force), cover[f], sum(map(ord, card)), ink.shape[1::-1])
    ink[:b] = ink[-b:] = ink[:, :b] = ink[:, -b:] = False
    found = dict(ink=lines.without_rim(ink, b), areas=f, colours=colours, shade=shade, sky=sky)
    kept.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(kept, **found)
    return found


def inside(mask, zone, part=.85):
    """The parts of a mask that lie inside a zone."""
    n, parts, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    good = np.bincount(parts[zone], minlength=n) > part * stats[:, 4]
    good[0] = False
    return good[parts]


def read(card):
    """The lines, the map of flat areas with their colours (as on the scan), the shading, the sky, and the scan itself with the places free of lines."""
    found = analyse(card)
    ink, f, shade, sky = (found[k] for k in ("ink", "areas", "shade", "sky"))
    names, zone, box = letters.write(ink.shape, card, SCALE, *FRAME[:2])
    small_zone = cv2.resize(zone.astype(np.uint8), f.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0
    ink = ink & ~inside(ink, zone) & ~box & ~repair.rubbed(card, ink.shape, SCALE) | repair.pen(card, ink.shape, SCALE) | names
    f = np.where(inside(f != 0, small_zone, .7), 0, f)
    inked = cv2.resize(ink.astype(np.float32), f.shape[::-1], interpolation=cv2.INTER_AREA)
    f = paint.dirt(f, found["colours"], inked > .3, repair.kept(card, f.shape, SCALE / 2))
    lab = paint.to_lab(cv2.resize(straight(card)[0], f.shape[::-1], interpolation=cv2.INTER_AREA))
    free = cv2.dilate((inked > .05).astype(np.uint8), np.ones((3, 3), np.uint8)) == 0
    f, more = paint.skin(f, lab, free, inked > .3)
    f, colours = paint.local(f, np.concatenate([found["colours"], more]), lab, free)
    return ink, f, colours, shade, sky, lab, free


def draw(card):
    start = time.time()
    ink, f, colours, shade, sky, lab, free = read(card)
    f, hexes = repair.spots(card, f, paint.fresh(colours), SCALE / 2, lab, free)
    ink, f, shade, hexes = repair.shield(card, ink, f, shade, hexes, SCALE)
    inked = cv2.resize(ink.astype(np.float32), f.shape[::-1], interpolation=cv2.INTER_AREA)
    f = np.where(clouds.loose(f, hexes, inked > .2, SCALE / 2), 0, f)
    cloud = clouds.find(card, f, lab, free, inked > .2, sky, SCALE / 2)
    brushed = clouds.strokes(ink, f, cloud, SCALE)
    f = paint.rim(f, inked > .3, round(LINE * SCALE / 2), 9 * SCALE / 2)
    shade = shade & (cv2.resize((f > 0).astype(np.uint8), ink.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0) & ~ink & ~repair.bare(card, ink.shape, SCALE)

    H, W = int(1200 * SCALE), int(700 * SCALE)
    ox, oy = round(FRAME[0] * SCALE), round(FRAME[1] * SCALE)
    full, lower, red, grey, light = (np.zeros((H, W), np.uint8) for _ in range(5))
    cords = repair.cords(card, ink, f, SCALE)
    brushed &= ~cords
    full[oy:oy + ink.shape[0], ox:ox + ink.shape[1]] = ink
    for page, some in ((red, cords), (grey, brushed)):                         # reaches a little under the dark lines
        page[oy:oy + ink.shape[0], ox:ox + ink.shape[1]] = cv2.dilate(some.astype(np.uint8), np.ones((7, 7), np.uint8)) & ink
    light[oy:oy + ink.shape[0], ox:ox + ink.shape[1]] = gold.signs(card, ink.shape, SCALE)
    curves, rest = shading.as_curves(shade)
    lower[oy:oy + ink.shape[0], ox:ox + ink.shape[1]] = rest
    haze = np.zeros((H // 2, W // 2), np.uint8)
    haze[oy // 2:oy // 2 + f.shape[0], ox // 2:ox // 2 + f.shape[1]] = cloud
    haze = "".join(f'<path opacity="{cover}" d="{trace(haze >= i, 60, 1.3, 1, H // 2, 1400 / (W // 2))}"/>' for i, (_, cover) in enumerate(clouds.DEPTHS, 1) if (haze >= i).any())
    small = np.zeros((H // 2, W // 2), np.int32)
    small[oy // 2:oy // 2 + f.shape[0], ox // 2:ox // 2 + f.shape[1]] = f
    hidden = cv2.resize(full, (W // 2, H // 2), interpolation=cv2.INTER_AREA) > 0
    size = np.bincount(small.ravel())
    order = sorted((v for v in range(1, len(size)) if size[v]), key=lambda v: -size[v])
    rank = np.zeros(len(size), int)
    rank[order] = np.arange(1, len(order) + 1)
    rank = rank[small]
    body = []
    for i, v in enumerate(order, 1):
        g = cv2.dilate((rank == i).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) & ((rank >= i) | hidden)
        d = trace(g, 16, 1.2, .8, H // 2, 1400 / (W // 2))
        if d:
            body.append(f'<path fill="{hexes[v]}" d="{d}"/>')
    dark = full.copy()
    dark[oy:oy + ink.shape[0], ox:ox + ink.shape[1]] &= ~cords & ~brushed
    d, e, *rest = (trace(a, turd, 1.15, .6, H, 2800 / W) for a, turd in ((dark, 16), (lower, 40), (red, 16), (grey, 16), (light, 16)))
    more = "".join(f'<path fill="{c}" transform="scale(.5)" d="{p}"/>' for c, p in zip((CORD, clouds.STROKE, gold.GOLD), rest) if p)
    widths = np.array([.9, 1.3, 1.7, 2.2, 2.9]) * SCALE                  # the widths a stroke can have
    group = np.abs(curves[:, 6:] - widths).argmin(1)
    fine = "".join(f'<path stroke-width="{4 * w / SCALE:.3g}" d="{shading.curve_path(curves[group == i], 2800 / W, (ox, oy))}"/>' for i, w in enumerate(widths) if (group == i).any())
    border = "".join(f'<path fill="{c}" d="{p}"/>' for c, p in zip(OCHRE, striped_border()))
    stops = np.linspace(0, len(sky) - 1, 9).astype(int)
    ends = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) for c in SKY]
    tones = ["#%02x%02x%02x" % tuple(np.round(ends[1] + (ends[0] - ends[1]) * min(1, sky[s])).astype(int)) for s in stops]
    fade = "".join(f'<stop offset="{s / (len(sky) - 1):.3g}" stop-color="{c}"/>' for s, c in zip(stops, tones))
    x0, y0, x1, y1 = (2 * v for v in FRAME)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 1200"><title>{title(card)}</title>'
           f'<linearGradient id="a" x1="0" y1="{y0}" x2="0" y2="{y1}" gradientUnits="userSpaceOnUse">{fade}</linearGradient>'
           f'<g transform="scale(.5)"><rect width="1400" height="2400" fill="{CREAM}" rx="56"/>{border}'
           f'<path fill="url(#a)" d="M{x0} {y0}H{x1}V{y1}H{x0}z"/><g fill="{clouds.SLATE}">{haze}</g>{"".join(body)}'
           f'<g transform="scale(.5)" opacity=".8" fill="none" stroke="{SHADE}">{fine}<path fill="{SHADE}" stroke="none" d="{e}"/></g>'
           f'{gold.layer(card, gold.cloth(card, f, hexes))}{more}'
           f'<path fill="{INK}" transform="scale(.5)" d="{d}"/>'
           f'<path fill="none" stroke="{INK}" stroke-width="{2 * LINE:g}" d="M{x0 + LINE:g} {y0 + LINE:g}H{x1 - LINE:g}V{y1 - LINE:g}H{x0 + LINE:g}z"/></g></svg>\n')
    (WORK / "out").mkdir(parents=True, exist_ok=True)
    (WORK / "out" / f"{card}.svg").write_text(svg, encoding="utf-8", newline="\n")
    return f"{card}: {len(svg) / 1024:.0f} KB (lines {len(d) / 1024:.0f}, strokes {len(fine) / 1024:.0f} + {len(e) / 1024:.0f}, paint {sum(map(len, body)) / 1024:.0f}), {time.time() - start:.0f} s"


def attempt(card):
    """One card that fails must not stop the others."""
    try:
        return draw(card)
    except Exception:
        return f"{card} FAILED\n{traceback.format_exc()}"


if __name__ == "__main__":
    from multiprocessing import Pool
    WORK.mkdir(exist_ok=True)
    striped_border()
    with Pool(4, cv2.setNumThreads, (2,)) as pool:
        for line in pool.imap_unordered(attempt, sys.argv[1:] or FACES):
            print(line, flush=True)
