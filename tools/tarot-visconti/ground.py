"""The gold ground and frames of the painted cards, as SVG text. All numbers in card units (700 x 1200)."""
import math
GOLD, GDARK, GLITE = "#c2943f", "#87591c", "#e8c877"
X0, Y0, X1, Y1 = 33, 33, 667, 1167                                                      # the picture area
f = lambda v: ("%.1f" % v).rstrip("0").rstrip(".").replace("-0.", "-.").lstrip("0") if abs(v) < 1 and v else ("%.1f" % v).rstrip("0").rstrip(".")
f = lambda v: (lambda s: "0" if s in ("-0", "") else s)(("%.1f" % v).rstrip("0").rstrip("."))
def clip(p, d, r):
    """Part of the endless line p + t d inside the rectangle r."""
    a, b = -1e9, 1e9
    for q, v, lo, hi in ((p[0], d[0], r[0], r[2]), (p[1], d[1], r[1], r[3])):
        if abs(v) < 1e-9:
            if not lo <= q <= hi: return None
        else: s, t = sorted(((lo - q) / v, (hi - q) / v)); a, b = max(a, s), min(b, t)
    return (a, b) if b - a > .5 else None
def ground(bottom=None, gold=GOLD, dark=GDARK, lite=GLITE, top=Y0):
    """Rosette band, beaded strip and woven lozenges. bottom: where the ground ends (its lower band is drawn above it)."""
    full = bottom is None; yb = Y1 if full else bottom; o = [f'<path fill="{gold}" d="M{X0} {top}H{X1}V{f(min(yb + 110, Y1))}H{X0}z"/>']; line, dots, ros, suns = [], [], [], []
    B, S = 38, 15                                                                      # rosette band, beaded strip
    L, R, T, D = X0 + B, X1 - B, top + B, yb - B
    hl = lambda y, a=X0, b=X1: line.append(f"M{f(a)} {f(y)}H{f(b)}"); vl = lambda x, a=top, b=yb: line.append(f"M{f(x)} {f(a)}V{f(b)}")
    for x in (L - 3, L, L + S, L + S + 3, R + 3, R, R - S, R - S - 3): vl(x)
    for y in (T - 3, T, T + S, T + S + 3): hl(y)
    if not full:
        for y in (D + 3, D, D - S, D - S - 3): hl(y)
    r = (L + S + 3, T + S + 3, R - S - 3, (D - S - 3) if not full else yb)              # field of the lozenges
    n = 7 if True else 0; w = r[2] - r[0]; h = r[3] - r[1]
    bead = lambda x0, y0, x1, y1, step: (lambda n_: dots.append((x0, y0, x1, y1, math.hypot(x1 - x0, y1 - y0) / max(n_, 1))))(round(math.hypot(x1 - x0, y1 - y0) / step))
    for x in (L + S / 2, R - S / 2): bead(x, top + 6, x, yb - 6, 11.5)
    bead(r[0] + 5, T + S / 2, r[2] - 5, T + S / 2, 11.5)
    if not full: bead(r[0] + 5, D - S / 2, r[2] - 5, D - S / 2, 11.5)
    k = round((r[2] - r[0]) / 38.5); px = (r[2] - r[0]) / k
    for i in range(k): ros.append((r[0] + (i + .5) * px, top + B / 2 - 1)); (None if full else ros.append((r[0] + (i + .5) * px, yb - B / 2 + 1)))
    a0, a1 = T + S + 3, (D - S - 3) if not full else yb; k = max(1, round((a1 - a0) / 38.5)); py = (a1 - a0) / k
    for i in range(k): ros += [(X0 + B / 2 - 1, a0 + (i + .5) * py), (X1 - B / 2 + 1, a0 + (i + .5) * py)]
    ros += [(X0 + B / 2 - 1, top + B / 2 - 1), (X1 - B / 2 + 1, top + B / 2 - 1)] + ([] if full else [(X0 + B / 2 - 1, yb - B / 2 + 1), (X1 - B / 2 + 1, yb - B / 2 + 1)])
    # lozenges: 6 across, bands of double lines with beads
    cw = w / 6; ch = cw * 1.04; cx, cy = (r[0] + r[2]) / 2, r[1] + ch / 2; ln = math.hypot(cw, ch); u = (cw / ln, ch / ln); nrm = (-u[1], u[0]); bw = 10.5; over, under = [], []
    for sgn, dest in ((-1, under), (1, over)):
        d = (u[0], sgn * u[1]); nn = (-d[1], d[0])
        for j in range(-26, 27):
            p = (r[0] + j * cw, r[1])
            if sgn < 0: p = (r[0] + j * cw, r[1])
            for q in (-bw, -bw + 3, bw - 3, bw):
                c = (p[0] + nn[0] * q, p[1] + nn[1] * q); s = clip(c, d, r)
                if s: dest.append((c, d, s))
    # the upper direction lies over the lower one: cut the lower lines where a band crosses
    def cut(c, d, s):
        out = []; t = s[0]; m = (-u[1], u[0]); v = d[0] * m[0] + d[1] * m[1]; hits = []
        for j in range(-26, 27):
            p = (r[0] + j * cw, r[1]); a = ((p[0] - c[0]) * m[0] + (p[1] - c[1]) * m[1]) / v; hits.append((a - bw / abs(v), a + bw / abs(v)))
        for a, b in sorted(hits):
            if b < s[0] or a > s[1]: continue
            if a > t: out.append((t, a))
            t = max(t, b)
        if t < s[1]: out.append((t, s[1]))
        return out
    fine = [f"M{f(c[0] + d[0] * a)} {f(c[1] + d[1] * a)}L{f(c[0] + d[0] * b)} {f(c[1] + d[1] * b)}" for c, d, s in over for a, b in [s]] + [f"M{f(c[0] + d[0] * a)} {f(c[1] + d[1] * a)}L{f(c[0] + d[0] * b)} {f(c[1] + d[1] * b)}" for c, d, s in under for a, b in cut(c, d, s) if b - a > 2]
    inside = lambda x, y, m=0: r[0] + m <= x <= r[2] - m and r[1] + m <= y <= r[3] - m; pts = []
    rows = int(h / ch) + 2
    for i in range(-1, 2 * 6 + 2):
        for j in range(-1, 2 * rows + 2):
            x, y = r[0] + i * cw / 2, r[1] + j * ch / 2
            if (i + j) % 2 == 0:                                                       # a crossing: one bead, then four along each side
                if inside(x, y, 4): pts.append((x, y))
                for sx in (1, -1):
                    for t in (.29, .43, .57, .71):
                        a, b = x + sx * cw / 2 * t, y + ch / 2 * t
                        if inside(a, b, 4): pts.append((a, b))
            elif inside(x, y, 13): suns.append((x, y))
    st = f'fill="none" stroke-linecap="round"'
    dd = lambda q: "".join(f"M{f(x + q)} {f(y + q)}h.01" for x, y in pts)
    bd = "".join(f'<path stroke-dasharray="0 {f(s * 10) if False else round(s, 3)}" d="M{f(a)} {f(b)}L{f(c)} {f(d)}"/>' for a, b, c, d, s in dots)
    ring = lambda q: "".join(f"M{f(x - 8.2 + q)} {f(y + q)}a8.2 8.2 0 1 1 16.4 0a8.2 8.2 0 1 1-16.4 0" for x, y in ros)
    ray = "".join(f"M{f(3 * math.cos(a))} {f(3 * math.sin(a))}q{f(4 * math.cos(a) - 3 * math.sin(a))} {f(4 * math.sin(a) + 3 * math.cos(a))} {f(7 * math.cos(a))} {f(7 * math.sin(a))}t{f(6 * math.cos(a))} {f(6 * math.sin(a))}" for a in (k * math.pi / 4 for k in range(8)))
    sun = lambda x, y, q: "".join(f"M{f(x + q + 3 * math.cos(a))} {f(y + q + 3 * math.sin(a))}q{f(3.4 * math.cos(a) - 3 * math.sin(a))} {f(3.4 * math.sin(a) + 3 * math.cos(a))} {f(6.6 * math.cos(a))} {f(6.6 * math.sin(a))}t{f(5.6 * math.cos(a))} {f(5.6 * math.sin(a))}" for a in (k * math.pi / 4 for k in range(8)))
    lines = "".join(line) + "".join(fine); sun0 = sun(0, 0, 0); us = "".join('<use href="#s" x="%s" y="%s"/>' % (f(x), f(y)) for x, y in suns)
    o.append(f'<defs><path id="s" d="{sun0}"/><g id="g" {st}><path stroke-width="1.05" d="{lines}"/><path d="{dd(0)}"/>{bd}<path stroke-dasharray="0 6.44" d="{ring(0)}"/><g stroke-width="1.5">{us}</g></g></defs><use href="#g" stroke="{lite}" stroke-width="5.4" transform="translate(1 1)"/><use href="#g" stroke="{dark}" stroke-width="5"/>')
    return "".join(o)
def frame():
    """Parchment edge, blue line, light line. Drawn over the picture so that nothing sticks out."""
    ring = lambda a, b, c, r=0: f'<path fill="{c}" fill-rule="evenodd" d="M{a} {a}H{700 - a}V{1200 - a}H{a}zM{b} {b}V{1200 - b}H{700 - b}V{b}z"/>'
    return f'<path fill="#e8d8b0" fill-rule="evenodd" d="M28 0H672A28 28 0 0 1 700 28V1172A28 28 0 0 1 672 1200H28A28 28 0 0 1 0 1172V28A28 28 0 0 1 28 0zM16 16V1184H684V16z"/>' + ring(16, 18.5, "#a8402c") + ring(18.5, 29, "#24386f") + ring(29, 33, "#efe6cc") + f'<path fill="none" stroke="#2a1c12" stroke-width="1.5" d="M33 33H667V1167H33z"/>'
if __name__ == "__main__":
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 1200">{ground(860)}<path fill="#4d7a3a" d="M33 860H667V1167H33z"/>{frame()}</svg>'; open("t_ground.svg", "w").write(s); print(len(s) // 1024, "KB")
