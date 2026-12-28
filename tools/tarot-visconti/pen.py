"""Small helpers to write smooth SVG paths."""
import math
def num(v, p=1):
    s = f"{v:.{p}f}"
    if "." in s: s = s.rstrip("0").rstrip(".")
    if s in ("-0", ""): s = "0"
    return s.replace("-0.", "-.") if s.startswith("-0.") else (s[1:] if s.startswith("0.") else s)
def join(v, p=1):
    s = ""
    for t in (num(q, p) for q in v): s += t if not s or t[0] == "-" else " " + t
    return s
def curve(pts, closed=True, t=.5, p=1):
    """Smooth curve through the points (Catmull-Rom). A point given as (x, y, 1) is a sharp corner."""
    P = [tuple(q) + (0,) * (3 - len(q)) for q in pts]; n = len(P); k = t / 3 * 1.0; out = "M" + join(P[0][:2], p); cx, cy = (float(num(v, p) or 0) for v in P[0][:2])
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]; a0 = P[i - 1] if closed or i else a; b1 = P[(i + 2) % n] if closed or i + 2 < n else b
        d1 = (0, 0) if a[2] else ((b[0] - a0[0]) * k, (b[1] - a0[1]) * k); d2 = (0, 0) if b[2] else ((b1[0] - a[0]) * k, (b1[1] - a[1]) * k)
        if a[2] and not b[2]: pass
        v = [a[0] + d1[0] - cx, a[1] + d1[1] - cy, b[0] - d2[0] - cx, b[1] - d2[1] - cy, b[0] - cx, b[1] - cy]
        if a[2] and b[2]: out += "l" + join(v[4:], p)
        else: out += "c" + join(v, p)
        cx += float(num(v[4], p)); cy += float(num(v[5], p))
    return out + ("z" if closed else "")
def poly(pts, closed=True, p=1):
    o = "M" + join(pts[0], p); x, y = (float(num(v, p)) for v in pts[0])
    for a, b in pts[1:]: d = (a - x, b - y); o += "l" + join(d, p); x += float(num(d[0], p)); y += float(num(d[1], p))
    return o + ("z" if closed else "")
def circle(x, y, r, p=1): return f"M{join((x - r, y), p)}a{join((r, r, 0, 1, 0, 2 * r, 0), p)}a{join((r, r, 0, 1, 0, -2 * r, 0), p)}"
def mirror(pts): return [(-q[0],) + tuple(q[1:]) for q in reversed(pts)]
def sym(right):
    """Closed outline from its right half, top to bottom."""
    left = [q for q in mirror(right) if abs(q[0]) > .01]; return list(right) + left
def path(d, fill=None, stroke=None, w=None, extra=""):
    return "<path" + (f' fill="{fill}"' if fill else "") + (f' stroke="{stroke}"' if stroke else "") + (f' stroke-width="{num(w, 2)}"' if w else "") + extra + f' d="{d}"/>'
def ribbon(pts, w0, w1=None, n=6, mid=None):
    """Tapering brush stroke along a smooth line: returns a closed path. w0, w1: width at both ends."""
    w1 = w0 if w1 is None else w1; S = sample(pts, n); m = len(S); L, R = [], []
    for i, (x, y) in enumerate(S):
        a, b = S[max(i - 1, 0)], S[min(i + 1, m - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; q = math.hypot(dx, dy) or 1; t = i / (m - 1); w = (w0 + (w1 - w0) * t) / 2
        if mid is not None: w = (w0 * (1 - t) ** 2 + 2 * (2 * mid - (w0 + w1) / 2) * t * (1 - t) + w1 * t * t) / 2
        L.append((x - dy / q * w, y + dx / q * w)); R.append((x + dy / q * w, y - dx / q * w))
    return curve(L[::2] + ([L[-1]] if (m - 1) % 2 else []) + (R[::2] + ([R[-1]] if (m - 1) % 2 else []))[::-1])
def sample(pts, n=6):
    """Points along the smooth curve through pts."""
    out = []; N = len(pts)
    for i in range(N - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, N - 1)]
        for j in range(n):
            t = j / n; t2, t3 = t * t, t * t * t; out.append(tuple(.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    return out + [tuple(pts[-1][:2])]
