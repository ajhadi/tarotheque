"""Number cards of Coins (Pentacles)."""
from pips import *
import ribbons as rb
def coins(c, R, *at):
    for i, (x, y) in enumerate(at): sg.coin(c.o, 5, x, y, R, f"{c.slug}{i}"); c.clear(ellipse(x, y, R * 1.23, R * 1.06))
SETS = {"two": (103, [(358, 273), (352, 916)]), "three": (96, [(350, 230), (355, 620), (352, 997)]), "four": (99, [(193, 276), (510, 274), (199, 928), (520, 928)]), "five": (97, [(189, 228), (503, 226), (355, 575), (181, 960), (503, 966)]), "six": (102, [(195, 228), (506, 230), (197, 600), (506, 603), (196, 966), (504, 967)]),
 "seven": (100, [(349, 164), (185, 421), (503, 415), (188, 711), (506, 713), (184, 1012), (499, 1016)]), "eight": (98, [(213, 162), (505, 165), (186, 453), (507, 447), (193, 743), (509, 742), (194, 1037), (506, 1037)]), "nine": (94, [(353, 152), (208, 345), (515, 337), (212, 591), (520, 580), (203, 817), (517, 812), (203, 1047), (514, 1045)]),
 "ten": (93, [(181, 144), (501, 143), (186, 373), (504, 374), (180, 604), (504, 602), (182, 823), (501, 822), (183, 1041), (501, 1040)])}
def make(rank):
    @pip(f"{rank}-of-pentacles")
    def f():
        c = Pip(f"{rank}-of-pentacles", .55 if rank == "three" else 1); c.flowers(petals=4 if rank == "three" else 6); coins(c, SETS[rank][0], *SETS[rank][1])
        if rank == "two": rb.ribbon(c, rb.B, rb.B["keys"])
        if rank == "four": rb.ribbon(c, rb.B, [(137, 650), (360, 612), (606, 568), (392, 427), (324, 778)])
        if rank == "five": rb.ribbon(c, rb.C, rb.C["keys"], seed=1); rb.ribbon(c, rb.C, [(125, 760), (540, 690), (112, 610), (605, 835)], seed=2)
        if rank == "three": rb.ribbon(c, rb.C, [(166, 505), (585, 434), (115, 378), (586, 580), (95, 445), (338, 450), (618, 515)], seed=1, ink="#b03a44"); rb.ribbon(c, rb.C, [(125, 776), (557, 716), None, None, (100, 697), (335, 778), (592, 797)], seed=2, ink="#b03a44")
        if rank == "three": c.cut((136, 642, 24))
        if rank == "five": c.cut((75, 770, 26), (635, 690, 22))
        return c
for r_ in SETS: make(r_)
if __name__ == "__main__": main(sys.argv[1:] or list(PIPS))
