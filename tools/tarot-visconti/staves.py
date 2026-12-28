"""Number cards of Staves. Every staff is given by its two tips: a runs from top left to bottom right, b from top right to bottom left, v upright."""
from pips import *
import ribbons as rb
CREAM, BRICK = "#ecc08a", "#c4694a"
SETS = {"ace": dict(v=((350, 47), (350, 1145)), keys=rb.A["keys"]), "two": dict(a=[((70, 97), (635, 1101))], b=[((651, 97), (75, 1085))], keys=[(95, 650), (348, 608), (580, 565), (388, 452), (327, 743)]),
 "three": dict(a=[((61, 92), (623, 1090))], b=[((607, 105), (62, 1090))], v=((371, 54), (345, 1137)), keys=[(131, 652), (363, 591), (611, 547), (379, 459), (304, 742)]),
 "four": dict(a=[((67, 77), (649, 1016)), ((34, 175), (588, 1093))], b=[((612, 94), (36, 1050)), ((651, 191), (73, 1124))], keys=[(116, 636), (353, 609), (580, 601), (379, 457), (324, 783)]),
 "five": dict(a=[((89, 57), (660, 993)), ((61, 186), (630, 1097))], b=[((602, 67), (40, 1010)), ((666, 141), (87, 1111))], v=((351, 34), (351, 1156)), keys=[(111, 623), (353, 601), (612, 571), (384, 436), (322, 772)]),
 "six": dict(a=[((116, 83), (661, 949)), ((63, 164), (625, 1026)), ((40, 273), (594, 1124))], b=[((588, 74), (39, 915)), ((639, 151), (63, 1034)), ((665, 252), (89, 1144))], loz=CREAM),
 "seven": dict(a=[((122, 94), (664, 942)), ((78, 195), (643, 1053)), ((44, 303), (580, 1127))], b=[((607, 61), (31, 929)), ((639, 148), (54, 1040)), ((664, 266), (101, 1144))], v=((358, 36), (346, 1163)), loz=CREAM),
 "eight": dict(a=[((127, 65), (676, 899)), ((83, 139), (653, 1007)), ((54, 236), (625, 1097)), ((32, 323), (572, 1155))], b=[((608, 34), (32, 855)), ((646, 121), (46, 949)), ((665, 222), (63, 1057)), ((669, 337), (97, 1141))], loz=BRICK),
 "nine": dict(a=[((118, 77), (670, 882)), ((74, 157), (662, 953)), ((38, 262), (606, 1054)), ((30, 401), (572, 1124))], b=[((588, 44), (34, 852)), ((622, 137), (54, 962)), ((643, 245), (83, 1043)), ((664, 353), (121, 1128))], v=((346, 40), (336, 1160)), loz=BRICK),
 "ten": dict(a=[((149, 63), (674, 808)), ((86, 135), (665, 935)), ((55, 229), (643, 1023)), ((30, 320), (604, 1090)), ((27, 428), (565, 1168))], b=[((571, 47), (34, 785)), ((608, 128), (40, 895)), ((645, 215), (62, 1012)), ((658, 312), (92, 1077)), ((668, 424), (137, 1128))], loz=BRICK)}
def make(rank, S):
    @pip(f"{rank}-of-wands")
    def f():
        c = Pip(f"{rank}-of-wands", .55 if rank == "three" else 1.0); c.signs(); o = c.o; a, b, v = S.get("a", []), S.get("b", []), S.get("v"); tip = 62 if rank != "ace" else 41
        for i, (l, z) in enumerate([(v, 5.0)] * bool(v) + [(l, 5.1 + .02 * i) for i, l in enumerate(a)] + [(l, 5.3 + .02 * i) for i, l in enumerate(b)]):
            up = l is v; k = {"ace": .88, "eight": .9, "nine": .8, "ten": .76}.get(rank, .92 if up else .97); L = math.dist(*l); u = np.subtract(l[1], l[0]) / L; s0, s1 = (max(0, *[(lo - q[j]) / w if w > 0 else (hi - q[j]) / w for j, lo, hi in ((0, 43, 657), (1, 36, 1164)) for w in [u_[j] or 1e-9]]) if True else 0 for q, u_ in ((l[0], u), (l[1], -u))); sg.stave(o, 5.6 + .001 * i, tuple(l[0] + u * s0), tuple(l[1] - u * s1), 18, (tip - s0, tip - s1), k, f"{rank}{i}", rodz=z); c.clear(band(l, 32))
            for s in (tip, L - tip - 208 * k): p = np.add(l[0], u * s); q = p + u * 208 * k; c.clear(band([p + u * 12, q - u * 12], 52), ellipse(*(p + u * 104 * k), 48, 48))
        c.flowers()
        if "loz" in S:
            c.cells(a, b, 16.5, 21)
            for i, p in enumerate(a):
                for j, q in enumerate(b):
                    x, y, s, t = cross(p, q); m = tip + 200
                    if m < s < math.dist(*p) - m and m < t < math.dist(*q) - m: sg.lozenge(o, 5.55, x, y, 9, 14.5, f"{i}{j}", S["loz"])
        if "keys" in S: rb.ribbon(c, rb.A, S["keys"], text=(168, 302, 384, 552))
        if rank == "three": c.cut((305, 345, 26), (298, 420, 22), (396, 326, 24), (232, 700, 26), (248, 850, 28), (400, 800, 22), (640, 640, 20), (92, 520, 22), (98, 575, 20))
        return c
for r_, S_ in SETS.items(): make(r_, S_)
if __name__ == "__main__": main(sys.argv[1:] or list(PIPS))
