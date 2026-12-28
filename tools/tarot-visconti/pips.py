"""Number cards: plants traced from the scan (three greens), signs as vectors on top. python pips.py [card ...] -> out/*.svg"""
import cv2, numpy as np, os, sys, math, random, time, multiprocessing as mp
SHARED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tarot-svg"); sys.path.insert(1, SHARED); import card2svg
from plants import stored, G, u8, disk
import signs as sg
S = 2.0; CW, CH = 1400, 2400; PIPS = {}
def pip(slug):
    def reg(f): PIPS[slug] = f; return f
    return reg
def ellipse(x, y, rx, ry=None): m = np.zeros((CH, CW), np.uint8); cv2.ellipse(m, (int(x * S * 16), int(y * S * 16)), (int(rx * S * 16), int((ry or rx) * S * 16)), 0, 0, 360, 1, -1, cv2.LINE_8, 4); return m > 0
def polygon(p): m = np.zeros((CH, CW), np.uint8); cv2.fillPoly(m, [np.int32(np.round(np.float32([q[:2] for q in p]) * S * 16))], 1, shift=4); return m > 0
def band(p, w): m = np.zeros((CH, CW), np.uint8); cv2.polylines(m, [np.int32(np.round(np.float32([q[:2] for q in p]) * S * 16))], False, 1, int(w * S), cv2.LINE_8, 4); return m > 0
def cross(p, q):
    """Meeting point of two lines and how far along each it lies."""
    (x0, y0), (x1, y1) = p; (x2, y2), (x3, y3) = q; d = (x1 - x0) * (y3 - y2) - (y1 - y0) * (x3 - x2)
    if abs(d) < 1e-6: return None
    t = ((x2 - x0) * (y3 - y2) - (y2 - y0) * (x3 - x2)) / d; u = ((x2 - x0) * (y1 - y0) - (y2 - y0) * (x1 - x0)) / d; return x0 + t * (x1 - x0), y0 + t * (y1 - y0), t * math.hypot(x1 - x0, y1 - y0), u * math.hypot(x3 - x2, y3 - y2)
class Pip:
    def __init__(self, slug, k=1.0, close=4, speck=70):
        self.slug = slug; self.o = sg.Pen(); self.lab, self.d = stored(slug, k); self.zone = np.zeros((CH, CW), bool); self.close, self.speck = close, speck
        e = 43; b = np.ones((CH, CW), bool); b[int(e * S):int(CH - e * S), int(e * S):int(CW - e * S)] = False; self.zone |= b; self.gr = np.isin(self.lab, (1, 2, 3)); self.ink = np.isin(self.lab, (4, 5, 6)); self.unframe()
    def unframe(self):
        """Take the painted frame line out; field.py has moved it to 40 units from the edge."""
        e = int(43.5 * S); self.zone[:e] = self.zone[-e:] = True; self.zone[:, :e] = self.zone[:, -e:] = True
    def signs(self, area=1300, filled=False, grow=4, keep=None):
        """Clear the places of the painted signs."""
        from blooms import signs; z = signs(self.lab, area, filled); z = cv2.dilate(u8(z), disk(int(grow * S))) > 0; self.zone |= z if keep is None else z & ~keep
    def flowers(self, scale=1.0, skip=(), petals=6, **k):
        from spots import spots
        for i, (x, y, r, b) in enumerate(spots(self.slug)):
            if i not in skip: self.flower(x, y, r * scale, b, petals, **k)
    def clear(self, *m):
        for t in m: self.zone |= t
    def cut(self, *spots):
        """Remove stray marks: circles (x, y, r)."""
        for x, y, r in spots: self.zone |= ellipse(x, y, r)
    def flower(self, x, y, r=25, blue=True, petals=6, green=True, **k): self.clear(ellipse(x, y, r * 1.62 * 1.08, r * 1.62)); sg.flower(self.o, 1, x, y, r, blue, petals, self.slug, green, **k)
    def cells(self, a, b, w, h):
        """Little green crosses in the cells of a lattice of lines a and b, where the card has them."""
        X = [[cross(p, q)[:2] for q in b] for p in a]; k = 0
        for i in range(len(a) - 1):
            for j in range(len(b) - 1):
                x, y = np.mean([X[i][j], X[i + 1][j], X[i][j + 1], X[i + 1][j + 1]], 0); m = ellipse(x, y, 15, 17)
                if self.gr[m].mean() > .16: sg.sprig(self.o, 2, x, y, w, h, f"{i}{j}"); k += 1
                self.clear(polygon([X[i][j], X[i + 1][j], X[i + 1][j + 1], X[i][j + 1]]))
        return k
    def plants(self):
        """Greens as three smooth layers."""
        g = u8(self.gr & ~self.zone); stray = u8(np.isin(self.lab, (4, 6)) & ~self.zone); near = cv2.dilate(g, disk(3)); n, lb, st, _ = cv2.connectedComponentsWithStats(stray)      # dark leaves that look blue or black
        keep = np.zeros(n, bool); keep[np.unique(lb[(near > 0) & (stray > 0)])] = True; keep[0] = False; keep &= st[:, 4] < 15000; g |= u8(keep[lb]); g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, disk(self.close)) & u8(~self.zone)
        g = u8(G(g.astype(np.float32), 1.5) > .42)
        for v, a in ((1, self.speck), (0, 90)): n, lb, st, _ = cv2.connectedComponentsWithStats(u8(g == v), connectivity=4); bad = st[:, 4] < a; bad[0] = False; g[bad[lb]] = 1 - v
        m = g > 0; core = cv2.erode(u8(m), disk(2)) > 0; w = G(core.astype(np.float32), 4.5) + 1e-4; v = G(np.where(core, np.clip(self.d, -48, -6), 0), 4.5) / w; v[w < .004] = np.median(v[m]) if m.any() else 0; t1, t2 = np.percentile(v[m], (42, 86)) if m.any() else (0, 0); return m, m & (v < t1), m & (v > t2)
    def svg(self, name, pal=("#4c7f3c", "#33602f", "#7fa552")):
        m, dark, lite = self.plants(); cwd = os.getcwd(); os.chdir(SHARED); tr = card2svg.Tracer(); body = ""
        for q, c, turd in ((m, pal[0], 30), (dark, pal[1], 170), (lite, pal[2], 150)):
            d, _, _ = card2svg.compact(tr(u8(q), turd, 1.1, .5), CH, 2 / S)
            if d: body += f'<path fill="{c}" d="{d}"/>'
        tr.close(); os.chdir(cwd); sg.frame(self.o, self.slug); under = {k: v for k, v in self.o.q.items() if k[0] < 0}; over = {k: v for k, v in self.o.q.items() if k[0] >= 0}; a, b = sg.Pen(), sg.Pen(); a.q, b.q = under, over
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 1200" role="img"><title>{name}</title><rect width="700" height="1200" rx="28" fill="{sg.EDGE}"/><path fill="{sg.PAPER}" d="M20 20H680V1180H20z"/>{a.out()}<g transform="scale(.5)">{body}</g>{b.out()}</svg>\n'
title = lambda slug: " ".join(w if w == "of" else w.capitalize() for w in slug.split("-"))
def run(n):
    t = time.time(); s = PIPS[n]().svg(title(n)); open(f"out/{n}.svg", "w", encoding="utf-8", newline="\n").write(s); return n, f"{len(s) // 1024} KB", round(time.time() - t, 1)
def main(todo):
    os.makedirs("out", exist_ok=True); cv2.setNumThreads(1)
    with mp.Pool(min(6, len(todo))) as p:
        for r in p.imap_unordered(run, todo): print(*r, flush=True)
