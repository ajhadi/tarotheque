"""Lists the flowers of the number cards: place, radius, colour (card units). python blooms.py out.png cols card ... -> numbered overview, blooms/*.json"""
import cv2, numpy as np, sys, json, os
from plants import stored, u8, disk
S = 2.0
def signs(lab, area=1300, fill=False, close=5):
    """Large painted signs: closed groups of gold, blue and red."""
    m = u8(np.isin(lab, (4, 5, 6))); e = int(43 * S); m[:e] = m[-e:] = 0; m[:, :e] = m[:, -e:] = 0; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, disk(close)); n, lb, st, _ = cv2.connectedComponentsWithStats(m); ok = st[:, 4] > area * S * S; ok[0] = False; z = u8(ok[lb])
    if fill: cs, _ = cv2.findContours(z, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); z = np.zeros_like(z); cv2.drawContours(z, cs, -1, 1, -1)
    return z > 0
def blooms(n, area=2400):
    lab, _ = stored(n); z = signs(lab, area); out = []; e = int(44 * S)
    for lb_, name in ((4, "b"), (5, "r")):
        m = u8((lab == lb_) & ~z); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, disk(9)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, disk(3)); k, lb, st, ce = cv2.connectedComponentsWithStats(m)
        for i in range(1, k):
            x, y, w, h, a = st[i]
            if a < 230 * S * S or max(w, h) > 90 * S or min(w, h) < 20 * S or max(w, h) > 2.1 * min(w, h) or x < e or y < e or x + w > 1400 - e or y + h > 2400 - e: continue
            out.append([round((x + w / 2) / S), round((y + h / 2) / S), round((w / 1.19 + h) / 4 / S * .98), name])
    keep = []                                                                                   # the same flower found in both colours: the larger one stays
    for q in sorted(out, key=lambda q: -q[2]):
        if all((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 > 30 ** 2 for p in keep): keep.append(q)
    return sorted(keep, key=lambda q: (q[1] // 40, q[0]))
if __name__ == "__main__":
    os.makedirs("blooms", exist_ok=True); o = []; cols = int(sys.argv[2])
    for n in sys.argv[3:]:
        q = blooms(n); json.dump(q, open(f"blooms/{n}.json", "w")); f = cv2.resize(cv2.imread(f"field/{n}.png"), (700, 1200), interpolation=cv2.INTER_AREA); f = np.clip(255 * (f / 255.) ** .7, 0, 255).astype(np.uint8)
        for i, (x, y, r, c) in enumerate(q): cv2.circle(f, (x, y), r, (255, 0, 0) if c == "b" else (0, 0, 255), 2); cv2.putText(f, str(i), (x + r - 4, y - r + 8), 0, .8, (0, 0, 0), 4); cv2.putText(f, str(i), (x + r - 4, y - r + 8), 0, .8, (0, 255, 255), 2)
        o.append(cv2.resize(f, (430, 737), interpolation=cv2.INTER_AREA)); print(n, " ".join(f"{i}:{x},{y},{r}{c}" for i, (x, y, r, c) in enumerate(q)))
    while len(o) % cols: o.append(np.zeros_like(o[0]))
    cv2.imwrite(sys.argv[1], np.vstack([np.hstack(o[i:i + cols]) for i in range(0, len(o), cols)]))
