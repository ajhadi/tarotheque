"""Draw the card back: the diamond lattice of the original as plain shapes. Writes out/card-back.svg."""
import math, os
INK, PAPER = "#1f1a1c", "#f1e3c0"
S = 2                                                                    # card units -> group units
def n(v): t = f"{v * S:.1f}"; return (t[:-2] if t.endswith(".0") else t)
def pt(x, y): return f"{n(x)} {n(y)}"
def turn(p, k):                                                          # quarter turns
    for _ in range(k): p = [(-y, x) for x, y in p]
    return p
def path(cmds, k=0):                                                     # cmds: list of (letter, points)
    return "".join(c + " ".join(pt(*q) for q in turn(p, k)) for c, p in cmds)
H = 86                                                                   # half diagonal of a diamond
solid, line = [], []
for k in range(4):
    solid += [path([("M", [(0, -H)]), ("L", [(6.6, -79.4), (0, -72.8), (-6.6, -79.4)]), ("Z", [])], k)]                                    # corner stones
    solid += [path([("M", [(0, -26)]), ("C", [(1.6, -30.5), (4.2, -34), (7.4, -37.4)]), ("C", [(4.6, -45), (3.6, -56), (3.4, -68.6)]), ("L", [(-3.4, -68.6)]),
                    ("C", [(-3.6, -56), (-4.6, -45), (-7.4, -37.4)]), ("C", [(-4.2, -34), (-1.6, -30.5), (0, -26)]), ("Z", [])], k)]        # middle petal and stem
    for m in (1, -1):
        solid += [path([("M", [(5.4 * m, -62.5)]), ("C", [(5.4 * m, -54), (7.4 * m, -46), (11.8 * m, -43.6)]), ("C", [(16.6 * m, -44.6), (20.2 * m, -50), (18.6 * m, -57.6)]),
                        ("C", [(16 * m, -62.6), (10.6 * m, -61.4), (9.4 * m, -56.6)]), ("C", [(8.6 * m, -58.6), (7.2 * m, -61), (5.4 * m, -62.5)]), ("Z", [])], k)]   # side petals
    line += [path([("M", [(-11.6, -70.4)]), ("L", [(11.6, -70.4)])], k)]                                                                    # foot line
q = math.sqrt(.5); D = H * q                                             # distance of a side from the centre
def side(u, v): return (u * q + v * q, -(v * q) + u * q)                 # u along the side, v outward, for the upper right side
for k in range(4):
    a = [side(-13.4, D), side(-13.4, D - 12), side(-13.4, D - 27), side(0, D - 27), side(13.4, D - 27), side(13.4, D - 12), side(13.4, D)]
    line += [path([("M", [a[0]]), ("L", [a[1]]), ("C", [side(-13.4, D - 20.4), side(-7.4, D - 27), a[3]]), ("C", [side(7.4, D - 27), side(13.4, D - 20.4), a[5]]), ("L", [a[6]])], k)]
    solid += [path([("M", [side(-4.6, D)]), ("L", [side(-4.6, D - 14.5), side(4.6, D - 14.5), side(4.6, D)]), ("Z", [])], k)]
line += [path([("M", [(0, -H)]), ("L", [(H, 0), (0, H), (-H, 0)]), ("Z", [])])]
def circle(r): return f"M{pt(-r, 0)}a{n(r)} {n(r)} 0 1 0 {n(2 * r)} 0a{n(r)} {n(r)} 0 1 0 {n(-2 * r)} 0Z"
solid.append(circle(3.6)); ring = circle(19.2)
def motif(): return f'<path fill="{INK}" d="{"".join(solid)}"/><path fill="none" stroke="{INK}" stroke-width="{n(2)}" stroke-linejoin="round" d="{"".join(line)}"/><path fill="none" stroke="{INK}" stroke-width="{n(2.6)}" d="{ring}"/>'
if __name__ == "__main__":
    at = [(x, y) for y in range(0, 1201, 200) for x in range(-50, 751, 200)] + [(x, y) for y in range(100, 1200, 200) for x in range(50, 651, 200)]
    uses = "".join(f'<use href="#d" x="{x * S}" y="{y * S}"/>' for x, y in at)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 1200"><title>Card Back</title><defs><clipPath id="c"><rect width="1400" height="2400" rx="56"/></clipPath><g id="d">{motif()}</g></defs>'
           f'<g transform="scale(.5)" clip-path="url(#c)"><rect width="1400" height="2400" fill="{PAPER}"/>{uses}</g></svg>\n')
    os.makedirs("out", exist_ok=True); open("out/card-back.svg", "w", encoding="utf-8", newline="\n").write(svg); print(len(svg), "bytes,", len(at), "diamonds")
