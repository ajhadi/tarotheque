"""Paints new parts in the manner of the deck: soft light and shade first, then fine strokes along the form. The paint goes into the scan of the card, so that it is traced like the old paint."""
from common import *
from things import at, smooth, fill
from fig import grade
def lab(c): return cv2.cvtColor(np.float32([[hx(c)]]) / 255, cv2.COLOR_RGB2LAB)[0, 0]
def unlook(a, fine=False):
    """Colours as on the finished card -> colours of the scan, before fig.grade changes them."""
    o = np.array(a, np.float32); o[..., 0] = 100 * (np.clip(o[..., 0], 0, 100) / 100) ** (1 / .84); o[..., 1] /= 1.06; o[..., 2] = (o[..., 2] + 1) / (.86 if fine else .93); return o
def scan(c, fine=True): r = cv2.cvtColor(unlook(lab(c), fine)[None, None], cv2.COLOR_LAB2RGB)[0, 0]; return "#%02x%02x%02x" % tuple(int(np.clip(t, 0, 1) * 255) for t in r)
class Canvas:
    """Colours are given as they look on the finished card."""
    def __init__(self, c, seed=1): self.c = c; self.a = np.zeros((CH, CW, 3), np.float32); self.m = np.zeros((CH, CW), np.float32); self.r = random.Random(f"{c.slug}{seed}")
    def box(self, m, g=0): ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]; return slice(max(ys[0] - g, 0), min(ys[-1] + g + 1, CH)), slice(max(xs[0] - g, 0), min(xs[-1] + g + 1, CW))
    def lay(self, m, col, k=1.0, soft=0):
        """Flat colour inside a mask."""
        s = self.box(m, int(soft * 3) + 2); w = m[s].astype(np.float32); w = (G(w, soft) if soft else w)[..., None] * k; self.a[s] += (lab(col) - self.a[s]) * w; self.m[s] = np.maximum(self.m[s], w[..., 0] / max(k, 1e-6)); return m
    def form(self, m, tones, depth=12, light=(-.55, -.45), gain=1.0, soft=1.2):
        """Rounded form: tones from the shade at the outline to the light. light: where it comes from; depth in card units."""
        s = self.box(m, 6); q = u8(m[s]); d = cv2.distanceTransform(cv2.copyMakeBorder(q, 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1] / S; t = np.clip(d / depth, 0, 1); h = G(np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)).astype(np.float32), 1.6 * S) * depth; gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * S, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * S; lit = .5 + gain * .5 * (gx * -light[0] + gy * -light[1]); v = np.clip(.62 * lit + .38 * t, 0, 1) * (len(tones) - 1); T = np.stack([lab(c) for c in tones]); i = np.clip(np.floor(v).astype(int), 0, len(tones) - 2); f = (v - i)[..., None]; col = T[i] * (1 - f) + T[i + 1] * f; w = G(q.astype(np.float32), soft * .5)[..., None] if soft else q[..., None].astype(np.float32); self.a[s] += (col - self.a[s]) * w; self.m[s] = np.maximum(self.m[s], w[..., 0]); return m
    def stroke(self, p, w0, w1, col, k=1.0, clip=None, tip=0.0):
        """Brush stroke along pixel points, w0 at its foot and w1 at its end (card units); tip: 0 = both ends pointed."""
        p = np.float32(p); n = len(p); d = np.gradient(p, axis=0); d /= np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6; nn = np.stack([-d[:, 1], d[:, 0]], 1); t = np.linspace(0, 1, n); r = (w0 + (w1 - w0) * t) * S / 2 * np.maximum(np.minimum(1, np.minimum(t / .18, (1 - t) / .3)), tip) ** .7; P = np.vstack([p + nn * r[:, None], (p - nn * r[:, None])[::-1]]); x0, y0 = np.floor(P.min(0)).astype(int) - 2; x1, y1 = np.ceil(P.max(0)).astype(int) + 3; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, CW), min(y1, CH)
        if x1 <= x0 or y1 <= y0: return
        q = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(q, [np.int32(np.round((P - [x0, y0]) * 16))], 255, cv2.LINE_AA, 4); w = q.astype(np.float32) / 255 * k; s = (slice(y0, y1), slice(x0, x1))
        if clip is not None: w *= clip[s]
        self.a[s] += ((lab(col) if isinstance(col, str) else col) - self.a[s]) * w[..., None]; self.m[s] = np.maximum(self.m[s], (w > .3) if clip is None else (w > .3) & clip[s])
    def lines(self, s_, w0, w1, col, k=1.0, clip=None): [self.stroke(self.c.pts(q, True, False), w0, w1, col, k, clip) for q in ([s_] if isinstance(s_, str) else s_)]
    def round(self, m, depth, dark=-22, light=9, side=(-.6, -.35)):
        """Light and shade of a rounded form over paint that is already there."""
        s = self.box(m, 4); q = u8(m[s]); d = cv2.distanceTransform(cv2.copyMakeBorder(q, 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1] / S; t = np.clip(d / depth, 0, 1); h = G(np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)).astype(np.float32), 4 * S) * depth; gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * S, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * S; v = -gx * side[0] - gy * side[1]; self.a[s][..., 0] += np.where(v > 0, v * light, v * -dark) * q + (t - 1) * 8 * q
    def done(self, m=None, fine=True, edge=1.5, ec=INK):
        """Put the paint on the card (undoes the colour change that the scans get later on)."""
        c = self.c; m = self.m > .5 if m is None else m; z = self.box(m, 26); a, k, q = self.a[z].copy(), self.m[z], m[z]; a[..., 0] = np.maximum(a[..., 0], 7 + .25 * np.maximum(a[..., 0], 0)); a[..., 1:] *= np.clip(a[..., 0] / 22, .45, 1)[..., None]; g = np.clip(cv2.cvtColor(unlook(a, fine), cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8)
        old = (c.paint & (c.fixed < 0))[z]; d = (cv2.dilate(u8(q), disk(6)) > 0) & (~old | q); near = d & ~(k > .02); g = cv2.inpaint(g, u8(near), 3, cv2.INPAINT_TELEA) if near.any() else g
        c.img[z][d], c.sharp[z][d] = g[d], g[d]; c.zones[m] = fine; c.show(m, edge, ec); self.a[z] = 0; self.m[z] = 0; return m
