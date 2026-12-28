"""Armour for the painted cards. The silver of the old cards has turned black; here it is steel again: plates with white edges, mail, tooled horse armour, and the hats of green feathers."""
from things import *
from fig import *
import pen
DARK = "#191821"; TONES = ("#4a536b", "#6a748c", "#8b95aa", "#a9b2c3")
def steel(c, s, depth=8, edge=1.8, tones=TONES, lift=1.0):
    """One plate: dark at its outline, light towards the upper left."""
    m = s if not isinstance(s, str) else c.area(s); c.flat(c.rim(m, edge), DARK); d = G((cv2.distanceTransform(u8(m), cv2.DIST_L2, 5) / S).astype(np.float32), .8 * S); k = round(2.6 * S); t = np.roll(d, (-k, -k), (0, 1)); t = np.minimum(t, d + 2)
    c.flat(m, tones[0]); c.flat(m & (d > depth * .3), tones[1]); c.flat(m & (t > depth * lift), tones[2]); c.flat(m & (t > depth * 1.9 * lift), tones[3]); return m
def seams(c, clip, *q, w=2.3, W=7.5):
    """White plate edges with a shadow on their right-hand side (seen along the line). A line, or (line, shadow width; negative = other side)."""
    for s in q:
        s, k = (s, W) if isinstance(s, str) else s; p = c.pts(s, True, False); d = np.gradient(p, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6); t = np.linspace(0, 1, len(p)); r = (k * S * np.sin(np.pi * np.clip(t * .92 + .04, 0, 1)) ** .5)[:, None]; g = np.sign(k)
        for f, col in ((1, TONES[1]), (.55, TONES[0])): dab(c, [np.vstack([p, (p + n * r * f)[::-1]])], col, clip)
        dab(c, [p + n * g * w * .75 * S], DARK, clip, 1.3); e = (w * S / 2 * np.clip(np.sin(np.pi * np.clip(t * .96 + .02, 0, 1)) * 1.6, .35, 1))[:, None]; dab(c, [np.vstack([p + n * e, (p - n * e)[::-1]])], "#eceef3", clip)
def mail(c, s, step=5.2):
    """Chain mail: wavy upright lines."""
    m = s if not isinstance(s, str) else c.area(s); c.flat(c.rim(m, 1.8), DARK); c.flat(m, "#626c86"); ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); yy = np.arange(y0, y1 + 8, 3.0); q = [np.float32(np.stack([x + 1.5 * S * np.sin(yy / S / 1.75 + (i % 2) * .9), yy], 1)) for i, x in enumerate(np.arange(x0, x1, step * S))]
    c.flat(lines([p + [1.9 * S, 0] for p in q], 1.3) & m, "#aeb7c8"); c.flat(lines(q, 1.7) & m, "#2b2f40"); return m
class tooled:
    """with tooled(): pressed lines come out in steel colours instead of gold."""
    def __init__(self, dark="#252a3b", lite="#93a0b8"): self.new = dict(dark=dark, lite=lite)
    def __enter__(self): self.old = dict(GOLD); GOLD.update(self.new)
    def __exit__(self, *a): GOLD.update(self.old)
def scrolls(c, clip, step=44, w=1.4, dx=0, dy=0, cut=None):
    """Tooled leaf scrolls on the horse armour, turning left and right by turns."""
    free = clip if cut is None else clip & ~cut; ys, xs = np.nonzero(clip); x0, x1, y0, y1 = xs.min() / S, xs.max() / S, ys.min() / S, ys.max() / S; out = []; j = 0; y = y0 + dy
    while y < y1 + step / 2:
        x = x0 + dx + (j % 2) * step / 2; i = 0
        while x < x1 + step / 2:
            f = 1 if (i + j) % 2 else -1; R = step * .47; t = np.linspace(0, 4.1 * np.pi, 46); r = R * (1 - t / (4.6 * np.pi)); a0 = (i * 2 + j) * .8; out.append(np.float32(np.stack([x + f * r * np.cos(t + a0), y + r * np.sin(t + a0)], 1) * S))
            for b in (1.1, 2.6, 4.2, 5.6):
                rr = R * (1 - b / (4.6 * np.pi)); X = lambda q, e: (x + f * q * math.cos(b + a0 + e), y + q * math.sin(b + a0 + e)); out.append(np.float32(pen.sample([X(rr, 0), X(rr * .8, .28), X(rr * .62, .2), X(rr * .74, .02)], 4)) * S)
            x += step; i += 1
        y += step * .87; j += 1
    c.pressed(out, free, w)
def hat(c, lower, upper, mid, tips=(.12, .12), rows=6, w=20, L=95, col=("#7a9c46", "#4b6b2c", "", "#33491d"), seed=1):
    """Wide hat of green feathers. lower and upper edge run from the left tip to the right one; the feathers (L card units long) point away from the place mid (0..1) and stand out over the edge."""
    a, b = c.pts(lower, True, False), c.pts(upper, True, False); g = lambda p, t: np.array([np.interp(t, np.linspace(0, 1, len(p)), p[:, k]) for k in (0, 1)]); r = random.Random(seed); m = fill([np.vstack([a, b[::-1]])]); k = cv2.erode(u8(m), disk(int(5 * S))) > 0; c.flat(c.rim(k, 1.6), INK); c.flat(k, "#2f4620"); jobs = []; P = lambda t, f: g(a, t) * (1 - f) + g(b, t) * f
    for sg, st in ((-1, tips[0]), (1, tips[1])):
        far = mid if sg < 0 else 1 - mid
        for j in range(int(far / st) + 2):
            for i in range(rows):
                e = j * st + (i % 2) * st * .5
                if e > far + st * .4: continue
                t = min(max(mid + sg * (far - e), 0), 1); f = (i + .5) / rows; f = f + .1 * (f - .5); tip = P(t, f); d = P(min(max(t + sg * .04, 0), 1), f) - P(min(max(t - sg * .04, 0), 1), f); d = d / (np.hypot(*d) + 1e-6); up = P(t, 1) - P(t, 0); up = up / (np.hypot(*up) + 1e-6); d = d + up * (f - .5) * .55; d = d / np.hypot(*d); jobs.append((e + r.uniform(0, .02), tip - d * L * S, tip + d * 5 * S, sg))
    for e, o, tip, sg in sorted(jobs, key=lambda q: q[0]):
        q = r.choice((0, 0, 1, 2)); cc = [col, ("#98b25a", "#617f38", "", "#46602a"), ("#5f8440", "#3a5a26", "", "#273f18")][q]; uv = lambda p: (float(c.u(p[0] / S)), (p[1] / S - Y0) / KY); u0, v0 = uv(o); u1, v1 = uv(tip); plume(c, u0, v0, u1, v1, w * r.uniform(.9, 1.1), r.uniform(-4, 4) * sg, cc)
    return m
def glow(c, m, g=.75, soft=3):
    """Lighten a dark part of the scan."""
    k = G(m.astype(np.float32), soft)
    for nm in ("img", "sharp"): lab = cv2.cvtColor(getattr(c, nm).astype(np.float32) / 255, cv2.COLOR_BGR2LAB); L = np.clip(lab[..., 0], 0, 100); lab[..., 0] = L * (1 - k) + 100 * (L / 100) ** g * k; setattr(c, nm, np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8))
def pale(c, m, colour="#e9dfca", keep=.25, lift=.35):
    """White horse or cloth: take stains out of the colour and lift the darkest patches."""
    t = cv2.cvtColor(np.float32([[hx(colour)]]) / 255, cv2.COLOR_RGB2LAB)[0, 0]; k = G(m.astype(np.float32), 2)[..., None]
    for nm in ("img", "sharp"):
        lab = cv2.cvtColor(getattr(c, nm).astype(np.float32) / 255, cv2.COLOR_BGR2LAB); q = lab.copy(); med = np.percentile(lab[..., 0][m], 65); q[..., 0] = np.where(lab[..., 0] < med, med + (lab[..., 0] - med) * (1 - lift), lab[..., 0]) + (t[0] - med) * .6
        for i in (1, 2): q[..., i] = t[i] + (lab[..., i] - t[i]) * keep
        setattr(c, nm, np.clip(cv2.cvtColor(lab * (1 - k) + q * k, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8))
def guard(c, *s, depth=4):
    """Gold parts of a sword hilt."""
    for q in s: goldshape(c, c.area(q), 1.6, depth)
