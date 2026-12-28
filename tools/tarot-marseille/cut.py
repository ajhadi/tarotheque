"""Step 1: cut the cards out of the sheets. sheets/<id>.jpg -> cards/<card>.png"""
import json, multiprocessing as mp, os, sys
import cv2, numpy as np
R = "ace two three four five six seven eight nine ten".split()
pip = lambda s, a, b: [f"{R[i-1]}-of-{s}" for i in range(a, b + 1)]
SHEETS = {
 32296394: ["king-of-swords", "queen-of-swords", "knight-of-swords", "page-of-swords", "king-of-wands", "queen-of-wands"],
 32296396: ["knight-of-wands", "page-of-wands", "king-of-pentacles", "queen-of-pentacles", "knight-of-pentacles", "page-of-pentacles"],
 32296398: ["king-of-cups", "queen-of-cups", "knight-of-cups", "page-of-cups", "ace-of-swords", "two-of-swords"],
 32296400: pip("swords", 3, 8), 32296402: pip("swords", 9, 10) + pip("wands", 1, 4), 32296404: pip("wands", 5, 10),
 32296406: pip("pentacles", 1, 6), 32296408: pip("pentacles", 7, 10), 32296410: pip("cups", 1, 6),
 32296412: pip("cups", 7, 10) + ["the-magician", "the-high-priestess"],
 32296414: ["the-empress", "the-emperor", "the-hierophant", "the-lovers", "the-chariot", "justice"],
 32296416: ["the-hermit", "wheel-of-fortune", "strength", "the-hanged-man", "death", "temperance"],
 32296418: ["the-devil", "the-tower", "the-star", "the-moon", "the-sun", "judgement"],
 32296420: ["the-world", "the-fool"], 32296421: ["back-a", "back-b"]}

def find_cards(im):
    s = cv2.resize(im, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(s, cv2.COLOR_BGR2LAB).astype(int)
    m = ((lab[..., 0] > 118) & (lab[..., 2] > 133) | (lab[..., 1] > 150)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
    full = np.zeros_like(m)                                                    # fill the cards, so dark clothing does not matter
    cv2.drawContours(full, [c for c in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(c) > .03 * m.size], -1, 1, -1)
    m = cv2.morphologyEx(full, cv2.MORPH_OPEN, np.ones((45, 45), np.uint8))    # drop slivers of the plastic sleeve
    n, lb, st, _ = cv2.connectedComponentsWithStats(m)
    big = [i for i in range(1, n) if st[i, 4] > .04 * m.size]
    out = []
    for i in big:
        c = max(cv2.findContours((lb == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)
        out.append(cv2.minAreaRect(c))
    out.sort(key=lambda r: r[0][1]); rows = []
    for r in out:
        if rows and abs(rows[-1][0][0][1] - r[0][1]) < 200: rows[-1].append(r)
        else: rows.append([r])
    return [r for row in rows for r in sorted(row, key=lambda r: r[0][0])]

def deskew(im, rect):
    p = cv2.boxPoints(rect) * 4; p = p[np.argsort(p[:, 1])]                 # two upper corners, two lower corners
    tl, tr = p[:2][np.argsort(p[:2, 0])]; bl, br = p[2:][np.argsort(p[2:, 0])]
    W, H = round(np.linalg.norm(tr - tl)), round(np.linalg.norm(bl - tl))
    M = cv2.getAffineTransform(np.float32([tl, tr, bl]), np.float32([[0, 0], [W, 0], [0, H]]))
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderValue=(65, 55, 50))

def work(a):
    i, slugs, want = a; im = cv2.imread(f"sheets/{i}.jpg"); rects = find_cards(im)
    if len(rects) != len(slugs): return [f"sheet {i}: found {len(rects)} cards, expected {len(slugs)}"]
    for rect, slug in zip(rects, slugs):
        if slug not in want: continue
        c = deskew(im, rect); cv2.imwrite(f"cards/{slug}.png", c, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        if list(c.shape[1::-1]) != FRAMES[slug]["size"]: return [f"{slug}: size {c.shape[1::-1]} differs from frames.json, so its frame lines do not fit"]
    return []

FRAMES = json.load(open("frames.json"))               # the four printed frame lines of every card: found automatically, checked by eye
if __name__ == "__main__":
    os.makedirs("cards", exist_ok=True); want = sys.argv[1:] or list(FRAMES)
    with mp.Pool(4) as p: bad = [r for rs in p.imap(work, [(i, s, want) for i, s in SHEETS.items() if set(s) & set(want)]) for r in rs]
    print("cards cut out" if not bad else "\n".join(bad)); sys.exit(bool(bad))
