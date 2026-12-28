"""Puts cards next to their scans: python look.py sheet.png the-fool queen-of-cups,290,220,490,420 ...

A name alone shows the whole card, a name with four numbers shows that part of it, in card units. With --green as the last
word the sky is bright green and has no clouds, so that a sleeve or a leg in the colour of the sky stands out at once.
"""
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

from clouds import SLATE
from flat import FRAME, HERE, SCALE, straight

WORK = HERE / "work"
CHROME = next((p for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if Path(p).exists()), "chrome")


def render(card, folder=WORK / "out"):
    """The card as Chrome draws it, at the working scale."""
    out = WORK / "look" / f"{card}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", f"--user-data-dir={WORK / 'chrome' / card}",
                    f"--window-size={int(700 * SCALE)},{int(1200 * SCALE)}", f"--screenshot={out}", (folder / f"{card}.svg").as_uri()],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    return cv2.imread(str(out))


def green(card):
    """The card with a green sky and without clouds."""
    text = (WORK / "out" / f"{card}.svg").read_text(encoding="utf-8")
    sky = re.search("<linearGradient.*?</linearGradient>", text, re.S)[0]
    text = text.replace(sky, re.sub('stop-color="#[0-9a-f]{6}"', 'stop-color="#00e000"', sky))
    text = re.sub(f'<g fill="{SLATE}">.*?</g>', "", text, count=1, flags=re.S)
    out = WORK / "green" / f"{card}.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    return render(card, out.parent)


def original(card):
    page = np.full((int(1200 * SCALE), int(700 * SCALE), 3), 255, np.uint8)
    a = (straight(card)[0] * 255).astype(np.uint8)
    x, y = round(FRAME[0] * SCALE), round(FRAME[1] * SCALE)
    page[y:y + a.shape[0], x:x + a.shape[1]] = a
    return page


def pair(job, height=700):
    card, *box = job.split(",")
    x0, y0, x1, y1 = (int(float(v) * SCALE) for v in box) if box else (0, 0, int(700 * SCALE), int(1200 * SCALE))
    size = (round(height * (x1 - x0) / (y1 - y0)), height)
    return np.hstack([cv2.resize(a[y0:y1, x0:x1], size, interpolation=cv2.INTER_AREA if y1 - y0 > height else cv2.INTER_CUBIC) for a in (original(card), PICTURES[card])])


if __name__ == "__main__":
    jobs = [a for a in sys.argv[2:] if a != "--green"]
    cards = sorted({job.split(",")[0] for job in jobs})
    with ThreadPoolExecutor(4) as pool:
        PICTURES = dict(zip(cards, pool.map(green if "--green" in sys.argv else render, cards)))
        tiles = list(pool.map(lambda job: pair(job, 760 if len(job.split(",")) == 1 else 460), jobs))
    rows, row = [], []
    for tile in tiles:
        if row and (sum(t.shape[1] for t in row) + tile.shape[1] > 1900 or tile.shape[0] != row[0].shape[0]):
            rows.append(np.hstack(row))
            row = []
        row.append(tile)
    rows.append(np.hstack(row))
    wide = max(r.shape[1] for r in rows)
    cv2.imwrite(sys.argv[1], np.vstack([cv2.copyMakeBorder(r, 0, 6, 0, wide - r.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for r in rows]))
