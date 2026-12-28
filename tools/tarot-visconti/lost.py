"""Three of the four lost cards (the Three of Swords is in swords.py) and the back. No old picture of them exists: these are own designs, made from the forms and figures of the surviving cards."""
from common import *
from things import *
from armour import *
from courts import rider, SLATE, folds
import scene
card("knight-of-pentacles")(lambda: rider("knight-of-pentacles", True))
FIRE = ("#a62a25", "#dd632d", "#f3c65c")
def flame(c, u, v, h, w, lean=0, cols=FIRE, edge=1.5):
    """Tongue of fire on the foot (u, v); height, width and lean in card units."""
    for i, (k, col) in enumerate(zip((1, .7, .4), cols)):
        P = [(-w * .3 * k, 0), (-w * .5 * k, -h * k * .26), (-w * .26 * k + lean * .15 * k, -h * k * .52), (lean * .5 * k - w * .2 * k, -h * k * .76), (lean * k, -h * k), (lean * .66 * k + w * .06 * k, -h * k * .74), (w * .26 * k + lean * .3 * k, -h * k * .5), (w * .5 * k, -h * k * .24), (w * .3 * k, 0)]; m = fill([at(c, smooth(P), u, v)])
        if not i and edge: c.flat(c.rim(m, edge), INK)
        c.flat(m, col)
def painted(c, slug, parts, src, dst, k, rot=0, flip=False, robe=None, col=SLATE, zone=True):
    """A small figure from another card; robe: outline that gets its old colour back."""
    m = c.paste(slug, parts, src, dst, k, rot, flip, fine=zone, show=None)
    if robe: q = c.paste(slug, robe, src, dst, k, rot, flip, fine=zone, show=None); c.tint(q, col, .85)
    c.show(m, 1.3); return m
WANDS = ("200 67 238 96 256 116 270 142 264 152 264 160 262 180 250 189 230 198 227 212 166 206 140 206 102 198 92 174 99 145 131 105 150 80", "160 204 142 224 133 246 138 262 128 264 112 290 95 340 75 410 55 470 40 512 24 536 14 562 22 582 50 598 100 614 160 629 220 632 280 622 330 607 350 598 352 470 345 365 322 310 298 262 282 243 262 231 238 220 226 206",
         "158 616 165 660 152 700 152 745 155 790 148 830 140 860 126 880 135 900 148 918 170 932 195 938 199 930 181 910 166 890 169 875 185 855 200 848 235 842 258 832 225 828 196 822 190 800 198 760 210 720 226 690 241 665 250 616")
WROBE = "228 222 250 228 272 240 286 258 297 300 303 340 309 380 306 420 297 460 291 490 302 505 330 510 338 525 330 545 300 560 260 572 200 578 150 570 110 560 78 545 60 525 42 510 55 470 75 410 95 340 112 290 130 262 150 272 172 270 200 240"
HANGED = "264 72 250 84 236 98 228 112 222 122 220 150 218 190 222 215 222 240 236 248 262 262 284 272 298 286 304 298 304 330 302 360 300 380 296 400 294 430 288 444 286 470 282 490 280 506 300 512 312 522 322 534 327 552 328 566 334 572 334 590 328 604 322 622 312 644 298 664 278 672 252 680 241 688 238 700 240 716 244 740 252 748 264 756 272 770 270 786 262 798 250 806 236 810 216 812 196 812 180 806 172 792 167 776 172 764 180 752 178 734 180 718 188 702 195 690 188 680 170 672 152 666 140 644 128 620 118 598 112 574 113 562 120 552 120 538 130 522 146 510 172 500 168 470 166 430 168 380 170 350 180 320 183 290 182 268 160 250 134 242 126 232 128 222 138 208 142 190 148 165 160 148 173 135 174 150 168 170 165 195 170 215 176 221 182 213 186 195 192 178 196 150 197 135 194 120 198 90 204 76 218 64 236 58 256 58 268 62"
MOON = ("194 74 192 56 196 40 206 26 222 18 240 15 256 19 268 29 275 44 275 60 271 74 275 92 283 108 293 122 303 140 315 156 329 164 336 180 342 204 353 226 369 246 381 268 389 290 389 320 385 350 381 380 379 392 376 410 366 432 352 450 342 462 334 474 326 474 325 463 318 457 308 453 316 444 326 434 326 420 330 408 344 396 354 386 351 360 344 330 337 312 329 290 321 268 312 252 306 240 299 262 303 290 305 312 297 330 289 342 287 372 285 400 283 430 287 470 293 520 299 560 303 600 307 640 311 652 307 720 307 752 299 762 276 765 262 767 230 763 200 765 176 769 140 769 120 757 111 740 109 668 101 666 103 640 103 560 103 480 105 420 109 390 115 366 123 350 129 330 137 313 135 306 146 298 160 280 172 262 168 240 169 226 176 200 172 160 172 153 180 144 190 130 200 118 206 108 200 92",
        "42 146 70 142 80 160 84 196 110 190 140 174 168 158 178 160 174 222 140 246 110 264 78 276 56 276 46 262 42 230 38 190", "44 144 48 118 62 98 76 84 90 74 104 72 112 82 104 96 96 110 84 124 72 144", "158 760 180 760 189 780 191 800 181 816 168 832 156 848 140 853 130 846 130 830 140 812 156 802 164 790", "266 758 290 760 298 780 308 798 326 812 337 826 335 842 318 853 304 853 296 838 284 820 276 800 270 782")
def landscape(c, seed=0):
    y = lambda v: float(c.y(v)); r = random.Random(c.slug + str(seed)); P = [(x, y(700) + 26 * math.sin(x / 71 + r.random()) - 34 * math.exp(-((x - 120) / 60) ** 2) - 46 * math.exp(-((x - 590) / 66) ** 2)) for x in range(20, 690, 28)]; scene.hills(c, [P], y(790), scene.DARKHILL); scene.rocks(c, [(x, y(758) + 5 * math.sin(x / 50)) for x in range(20, 690, 40)], y(826)); scene.meadow(c, y(806)); scene.cliff(c, y(908))
@card("the-tower")
def _():
    c = Card("the-hanged-man", None, 8); c.slug = "the-tower"; c.rng = random.Random(5); landscape(c); r = random.Random(8); y = lambda v: float(c.y(v))
    # fire from the sun in the corner
    for col, s in (("#a62a25", "14 58 66 96 90 150 128 178 140 232 176 262 206 330* 170 304 144 288 118 262 104 212 66 186 50 132 6 96"), ("#dd632d", "20 66 62 104 82 154 120 186 134 238 168 270 194 314* 162 294 138 270 114 218 76 184 58 132 16 90"), ("#f3c65c", "28 76 60 114 78 158 114 192 128 242 158 274 178 298* 146 270 124 222 86 180 66 136 26 90")):
        m = c.area(s)
        if col == "#a62a25": c.flat(c.rim(m, 1.6), INK)
        c.flat(m, col)
    rays = [];
    for i in range(26): a = math.radians(-8 + i * 4.6); L = (164, 128)[i % 2] + r.uniform(-8, 8); rays.append(np.float32([(52 + 80 * math.cos(a - .045), 48 + 80 * math.sin(a - .045)), (52 + L * math.cos(a), 48 + L * math.sin(a)), (52 + 80 * math.cos(a + .045), 48 + 80 * math.sin(a + .045))]) * S)
    m = fill(rays); c.flat(c.rim(m, 1.3), INK); c.flat(m, "#c23f2f"); c.flat(fill([np.float32([q[0], q[1], (q[0] + q[2]) / 2]) for q in rays]) & m, "#dc6a4c"); disc(c, float(c.u(52)), (48 - Y0) / KY, 92, 8)
    # tower: a light and a dark side
    A, B, C_, D, E, F_ = (146, 392), (232, 414), (232, 850), (138, 816), (312, 390), (320, 812); q = lambda P, Q, R_, T, s, t: ((P[0] * (1 - s) + Q[0] * s) * (1 - t) + (T[0] * (1 - s) + R_[0] * s) * t, (P[1] * (1 - s) + Q[1] * s) * (1 - t) + (T[1] * (1 - s) + R_[1] * s) * t); L_ = lambda s, t: q(A, B, C_, D, s, t); R2 = lambda s, t: q(B, E, F_, C_, s, t); st = lambda p: " ".join(f"{a:.1f} {b:.1f}" for a, b in p)
    jag = lambda f, n, seed: [f(i / n, (random.Random(seed + i).uniform(-.1, -.03) if i % 2 else random.Random(seed + i).uniform(0, .07))) for i in range(n + 1)]
    for u, h, w, l in ((168, 150, 62, -20), (206, 190, 74, -6), (250, 176, 72, 16), (288, 140, 58, 26), (228, 130, 60, 4)): flame(c, u, 420, h, w, l)
    sides = [c.poly("#cd8d7e", st(jag(L_, 6, 3) + [C_, D]), False, w=1.8), c.poly("#a9665b", st(jag(R2, 6, 40) + [F_, C_]), False, w=1.8)]
    for f, m, dk, lt in ((L_, sides[0], "#9a5a50", "#e2ab9c"), (R2, sides[1], "#77423c", "#c07c70")):
        a, b = [], []
        for i in range(1, 22):
            t = i / 22
            for s0 in np.arange(0, 1, .2):
                if r.random() < .62: a.append(np.float32(c.pts(st([f(s0, t), f(min(s0 + .2, 1), t)]), False, False)))
                if r.random() < .5: s1 = s0 + (.1 if i % 2 else 0); a.append(c.pts(st([f(s1, t), f(s1, t + 1 / 22)]), False, False))
            if r.random() < .6: s1 = r.random() * .8; b.append(c.pts(st([f(s1, t + .012), f(s1 + .18, t + .012)]), False, False))
        c.flat(lines(a, 1.2) & m, dk); c.flat(lines(b, 2.2) & m, lt)
        for t in (.3, .62): k = c.area(st([f(-.04, t), f(1, t), f(1, t + .03), f(-.04, t + .03)] if f is L_ else [f(0, t), f(1.05, t), f(1.05, t + .03), f(0, t + .03)]), False); c.flat(c.rim(k, 1.4), INK); c.flat(k, "#dba394" if f is L_ else "#b8776b")
    c.flat(c.stroke("226 420 214 452 224 474 206 506 212 530", 3, .8) & sides[0], "#3a1a1c"); arch = lambda w, h: [(-w, 0), (-w, -h * .6), (-w * .8, -h * .85), (0, -h * 1.05), (w * .8, -h * .85), (w, -h * .6), (w, 0)]
    for u, v, w, h, sk in ((186, 512, 15, 52, .2), (270, 508, 14, 50, -.24), (188, 652, 15, 52, .24), (274, 646, 14, 50, -.28)):
        p = [(x, z + x * sk) for x, z in arch(w, h)]; m = fill([at(c, [(a * 1.35, b * 1.12 + 4) for a, b in p], u, v)]); c.flat(c.rim(m, 1.4), INK); c.flat(m, "#e2ab9c" if u < 232 else "#b8776b"); m = fill([at(c, p, u, v)]); c.flat(m, "#2a1720")
        if v < 600: flame(c, u, v, 74, 26, 10 if u > 232 else -10, edge=0)
    p = [(x, z + x * .34) for x, z in arch(25, 92)]; m = fill([at(c, [(a * 1.25, b * 1.08 + 2) for a, b in p], 184, 832)]); c.flat(c.rim(m, 1.5), INK); c.flat(m, "#e2ab9c"); m = fill([at(c, p, 184, 832)]); c.flat(m, "#6b3f22"); c.flat(lines([at(c, [(x, -100), (x, 20)], 184, 832) for x in (-12, 0, 12)], 1.6) & m, "#3c2110"); c.flat(lines([at(c, [(-26, z - 9), (26, z + 9)], 184, 832) for z in (-20, -62)], 3) & m, "#c99c47")
    # the top breaks off, with its battlements and its roof
    U, V, K, W_ = 318, 292, .98, 27; g = lambda p: fill([at(c, p, U, V, K, W_)]); under_ = g([(-84, 6), (-66, 26), (-48, 10), (-26, 34), (-4, 14), (20, 38), (44, 12), (64, 28), (84, 6)]); c.flat(c.rim(under_, 1.6), INK); c.flat(under_, "#5d2f2e")
    roof = g([(-58, -84), (58, -84), (4, -206), (-4, -206)]); c.flat(c.rim(roof, 1.7), INK); c.flat(roof, "#2f4088"); c.flat(g([(6, -84), (58, -84), (4, -206), (0, -206)]) & roof, "#1f2c60"); c.flat(lines([at(c, [(x, -84), (0, -206)], U, V, K, W_) for x in (-40, -20, 0, 20, 40)], 1.3) & roof, "#5a72b4"); disc(c, float(c.u(float(c.x(U)) + K * (212 * math.sin(math.radians(W_))))), V - K * 212 * math.cos(math.radians(W_)) / KY, 8, 0)
    wall = g([(-78, -10), (78, -10), (78, -66), (-78, -66)]); mer = fill([at(c, [(x, -64), (x + 22, -64), (x + 22, -92), (x + 11, -84), (x, -92)], U, V, K, W_) for x in (-84, -47, -11, 25, 62)]); c.flat(c.rim(wall | mer, 1.7), INK); c.flat(wall | mer, "#cd8d7e"); c.flat(g([(20, -10), (90, -10), (90, -96), (20, -96)]) & (wall | mer), "#b27267"); c.flat(lines([at(c, [(x0, z), (x0 + 24, z)], U, V, K, W_) for z, xs in ((-24, (-70, -30, 12, 46)), (-38, (-56, -10, 30)), (-52, (-72, -36, 4, 48))) for x0 in xs], 1.3) & wall, "#8a4d45"); ring_ = g([(-90, -12), (90, -12), (84, 8), (-84, 8)]); c.flat(c.rim(ring_, 1.6), INK); c.flat(ring_, "#dba394"); c.flat(lines([at(c, [(x, -12), (x * .96, 8)], U, V, K, W_) for x in range(-75, 90, 15)], 1.4) & ring_, "#8a4d45")
    for u, v, k, a in ((122, 380, 11, 20), (108, 452, 8, 50), (352, 420, 12, 35), (392, 392, 9, 10), (416, 470, 10, 60), (338, 500, 8, 15), (76, 520, 9, 30), (404, 560, 7, 45), (120, 596, 7, 5)): m = fill([at(c, [(-k, -k * .7), (k * .6, -k), (k, k * .5), (-k * .4, k * .9)], u, v, 1.1, a)]); c.flat(c.rim(m, 1.5), INK); c.flat(m, "#c07c70")
    for u, v, h in ((96, 316, 24), (112, 520, 22), (60, 420, 26), (362, 520, 24), (426, 414, 22), (28, 452, 20), (30, 560, 22), (432, 580, 22)): flame(c, u, v, h, h * .5, 0, edge=1.2)
    painted(c, "the-hanged-man", HANGED, (226, 520), (58, 610), .33, -28); painted(c, "page-of-wands", WANDS, (180, 420), (392, 640), .31, 152, robe=WROBE); return c, dict(bottom=y(720))
@card("the-devil")
def _():
    c = Card("the-hanged-man", None, 8); c.slug = "the-devil"; c.rng = random.Random(9); landscape(c, 1); y = lambda v: float(c.y(v)); r = random.Random(4)
    mir = lambda s: " ".join(f"{446 - float(t.rstrip('*')):g}" + ("" if i % 2 == 0 else "") if i % 2 == 0 else t for i, t in enumerate(s.split())); two = lambda f, s, *a, **k: (f(c, mir(s), *a, **k), f(c, s, *a, **k)); GREEN = ("#26352a", "#3c5139", "#55704b", "#728a5f"); RED = ("#4f1b20", "#74292c", "#8c3a38", "#a04c45"); FUR = ("#2f1c12", "#4d2f1c", "#684327", "#7d5634"); STONE = ("#8a4f46", "#b06f63", "#c98a7c", "#dba394")
    def fur(c, s, n=90, a=90, L=20):
        m = steel(c, s, 6, tones=FUR); ys, xs = np.nonzero(m); k = [r.randrange(len(ys)) for _ in range(n)]
        for col, j in (("#2a1810", 0), ("#96693f", 1), ("#c09058", 2)): scene.put(c, [scene.blade(xs[i] / S, ys[i] / S, a + r.uniform(-20, 20), L * r.uniform(.7, 1.3), (3.4, 2.6, 1.6)[j], r.uniform(-3, 3)) for i in k[j::3]], col, m)
        return m
    for u, h, w, l in ((40, 120, 50, 12), (96, 84, 44, -8), (350, 90, 46, 10), (406, 126, 52, -12), (140, 60, 34, 6), (306, 64, 36, -6)): flame(c, u, 806, h, w, l)
    # wings
    two(steel, "240 300 262 230 292 176 330 128 372 94 396 70* 404 100 424 116 442 160 452 214 460 280* 436 284 416 304 406 340* 384 336 362 350 350 386* 330 380 308 396 296 430* 276 396 256 350", 12, tones=RED)
    for s in ("392 92 420 160 440 220 460 280", "390 94 404 180 408 260 406 340", "386 98 376 200 362 300 350 386", "382 102 340 210 316 320 296 430"):
        for q in (s, mir(s)): m = c.stroke(q, 6, 1.6); c.flat(c.rim(m, 1), "#2a0f12"); c.flat(m, "#b9655a")
    for q in ("246 290 266 226 298 172 336 128 370 98 396 74", mir("246 290 266 226 298 172 336 128 370 98 396 74")): m = c.stroke(q, 17, 6); c.flat(c.rim(m, 1.6), INK); c.flat(m, "#74292c"); c.flat(c.stroke(q, 7, 2) & m, "#a04c45")
    # pedestal
    top = c.area("116 672 160 652 286 652 330 672 292 696 154 696", False); fr = steel(c, c.area("116 672 154 696 292 696 330 672 330 728 292 756 154 756 116 728", False), 6, tones=STONE); c.flat(c.stroke("154 696 154 756", 1.6, None, False) & fr, "#6e3530"); c.flat(c.stroke("292 696 292 756", 1.6, None, False) & fr, "#6e3530"); c.flat(c.rim(top, 1.6), INK); c.flat(top, "#e0b0a2"); [c.flat(c.stroke(q, 1.4) & fr, "#8a4f46") for q in ("120 712 154 738 292 738 326 712",)]
    # goat legs with claws
    two(fur, "224 470 246 452 282 448 294 490 296 530 290 570 274 592 256 574 240 544 232 510", 120, 95); two(steel, "258 566 288 574 298 596 296 622 300 644 278 648 276 624 262 600", 7, tones=GREEN); two(steel, "274 636 302 634 312 654 330 672* 310 668 306 688* 294 670 282 690* 276 668 256 678* 266 654", 5, tones=GREEN)
    # body with a second face on the belly
    body = steel(c, "223 250 256 244 278 252 290 270 288 304 276 340 270 376 274 410 266 440 223 452 180 440 172 410 176 376 170 340 158 304 156 270 168 252 190 244", 13, tones=GREEN); [c.flat(c.stroke(q, 2, .8) & body, "#22301f") for q in ("168 306 190 322 216 316 223 300", mir("168 306 190 322 216 316 223 300"), "223 262 223 300", "186 262 204 272 223 270", mir("186 262 204 272 223 270"))]
    for q in ("184 356 200 346 216 356", mir("184 356 200 346 216 356")): c.flat(c.stroke(q, 5, 2) & body, "#22301f")
    for u in (200, 246): e = c.poly("#ecd27a", f"{u - 11} 366 {u} 359 {u + 11} 366 {u} 373", w=1.3); c.flat(fill([at(c, [(3.4 * math.cos(t), 3.4 * math.sin(t)) for t in np.linspace(0, 6.2, 16)], u, 366)]) & e, "#7b1f1f")
    c.flat(c.stroke("218 362 214 382 223 388 232 382 228 362", 2) & body, "#22301f"); mo = c.poly("#5c1518", "182 396 204 402 223 404 242 402 264 396 254 418 236 428 223 430 210 428 192 418", w=1.6); c.flat(fill([np.float32([(float(c.x(a)), y(b)), (float(c.x(a + 11)), y(b)), (float(c.x(a + 5.5)), y(b + 13))]) * S for a, b in ((186, 398), (199, 401), (212, 403), (225, 403), (238, 401), (250, 398))]) & mo, "#f1e8d0")
    fur(c, "168 432 196 440 223 444 250 440 278 432 290 458 294 488 282 510* 268 494 258 520* 246 500 236 528* 223 504 210 528* 200 500 188 520* 178 494 164 510* 152 488 156 458", 150, 92, 24)
    # head
    two(steel, "258 176 282 158 316 144* 304 176 284 202 262 206", 5, tones=GREEN); two(steel, "266 184 284 168 302 158 294 178 278 194 266 198", 4, 1.0, RED); two(steel, "240 128 256 112 268 90 270 66 260 40* 284 60 294 90 288 122 268 146 248 152", 6, tones=("#7a4d17", "#b98a38", "#d9b25c", "#f0d793"))
    for s in ("252 122 262 134 272 140", "262 108 274 118 286 122", "268 92 280 98 292 100", "270 74 280 78 290 80", "266 56 272 58 280 58"):
        for q in (s, mir(s)): c.flat(c.stroke(q, 1.8), "#7a4d17")
    fur(c, "206 246 190 226 186 206 223 200 260 206 256 226 240 246 232 270 223 296* 214 270", 60, 92, 24); face = steel(c, "223 110 248 116 266 134 272 160 268 188 256 212 238 228 223 232 208 228 190 212 178 188 174 160 180 134 198 116", 11, tones=GREEN); fur(c, "184 140 188 112 200 124 206 92* 214 116 223 84* 232 116 240 92* 246 124 258 112 262 140 244 128 223 124 202 128", 46, 270, 18)
    for q in ("180 158 196 142 216 158", mir("180 158 196 142 216 158")): c.flat(c.stroke(q, 7, 2.6) & face, "#1f2b1d")
    for u in (200, 246): e = c.poly("#f0d87c", f"{u - 14} 170 {u - 2} 161 {u + 13} 168 {u + 2} 178", w=1.7); c.flat(fill([at(c, [(5 * math.cos(t), 5 * math.sin(t)) for t in np.linspace(0, 6.2, 18)], u, 169)]) & e, "#a3271f"); c.flat(fill([at(c, [(2 * math.cos(t), 2 * math.sin(t)) for t in np.linspace(0, 6.2, 12)], u, 169)]) & e, "#170d0b")
    n = c.poly("#6f885d", "216 160 212 180 204 192 212 198 223 200 234 198 242 192 234 180 230 160", w=1.4, ec="#22301f"); c.flat(c.stroke("212 193 216 190", 3) | c.stroke("230 190 234 193", 3), "#1c1512"); mo = c.poly("#5c1518", "188 200 206 207 223 209 240 207 258 200 250 217 236 225 223 227 210 225 196 217", w=1.7); c.flat(fill([np.float32([(float(c.x(a)), y(b)), (float(c.x(a + 9)), y(b)), (float(c.x(a + 4.5)), y(b + e))]) * S for a, b, e in ((192, 201, 9), (203, 205, 14), (213, 207, 8), (224, 207, 8), (234, 205, 14), (245, 202, 9))]) & mo, "#f1e8d0")
    # arms: a fork in one hand, the other over the prisoner
    steel(c, "170 250 150 264 128 292 110 322 98 350 112 366 130 354 148 328 168 306 176 280", 8, tones=GREEN); staff_ = rod(c, 74, 92, 74, 690, 8, ("#4a2a16", "#7a4a28", "#a06a3c")); steel(c, "112 366 98 352 88 326 80 300 74 280 90 270 104 288 118 312 126 340 124 358", 7, tones=GREEN)
    tr = fill([at(c, smooth([(-4, 0), (-20, -6), (-34, -22), (-38, -48), (-36, -84), (-28, -56), (-24, -30), (-6, -18), (-5, -60), (0, -104), (5, -60), (6, -18), (24, -30), (28, -56), (36, -84), (38, -48), (34, -22), (20, -6), (4, 0)], True, 6), 74, 118)]); steel(c, tr, 4); steel(c, "60 262 72 256 86 258 94 268 92 284 80 292 66 288 58 276", 5, tones=GREEN); [c.flat(c.stroke(q, 1.6, .8), "#22301f") for q in ("62 270 76 268 90 272", "62 280 76 278 90 282")]
    steel(c, "276 250 296 264 318 292 336 322 348 350 334 366 316 354 298 328 278 306 270 280", 8, tones=GREEN); steel(c, "334 366 348 350 360 384 364 416 362 440 346 444 340 420 332 392", 7, tones=GREEN); steel(c, "342 436 364 434 374 452 388 474* 370 466 374 496* 360 470 354 502* 348 470 334 490* 336 460", 5, tones=GREEN)
    painted(c, "page-of-wands", WANDS, (180, 930), (62, 878), .3, robe=WROBE); painted(c, "the-moon", MOON, (230, 850), (386, 880), .31)
    cord(c, ["64 742 86 750 110 742 150 734 190 740 223 738", "386 740 360 752 330 744 290 734 254 740 223 738", "46 732 62 742 82 738", "368 738 386 744 404 738"], 5, ("#c9b48c", "#6b4e2c", "#efe2c0")); m = fill([at(c, [(13 * math.cos(t), 13 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 40)], 223, 730)]) & ~fill([at(c, [(7 * math.cos(t), 7 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 40)], 223, 730)]); c.gold(m, [], 3, 1.4); return c, dict(bottom=y(720))
@card("card-back")
def _():
    """Turned by half a circle it looks the same: suns, rings, crowns and branches of the deck on blue."""
    c = Card("card-back"); al = np.zeros((CH, CW), bool); al[int(Y0 * S):int(Y1 * S), int(X0 * S):int(X1 * S)] = True; c.flat(al, "#24386f"); G1, G2 = "#dcb55f", "#f0d793"; cx, cy = CW / 2, CH / 2; box = lambda a: (lambda q: (q.__setitem__((slice(int((Y0 + a) * S), int((Y1 - a) * S)), slice(int((X0 + a) * S), int((X1 - a) * S))), True), q)[1])(np.zeros((CH, CW), bool)); inn = box(46); st = 92 * S; L = []
    for k in range(-14, 15):
        for d in (-3.4, 3.4): o = k * st + d * S; L += [np.float32([(cx + o - 2000, cy - 2000 * 1.09), (cx + o + 2000, cy + 2000 * 1.09)]), np.float32([(cx + o - 2000, cy + 2000 * 1.09), (cx + o + 2000, cy - 2000 * 1.09)])]
    c.flat(lines(L, 1.3) & inn, "#8f8a63"); uv = lambda x, y: (float(c.u(x / S)), (y / S - Y0) / KY); mid = fill([np.float32([(cx + 178 * S * math.cos(t), cy + 178 * S * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 90)])])
    for i in range(-9, 10):
        for j in range(-15, 16):
            if (i + j) % 2 == 0: continue
            x, z = cx + i * st / 2, cy + j * st / 2 * 1.09
            if not (inn[min(max(int(z), 0), CH - 1), min(max(int(x), 0), CW - 1)]): continue
            u, v = uv(x, z); half = -1 if (z > cy or (abs(z - cy) < 2 and x > cx)) else 1
            if (i % 2) == 0: smallsun(c, u, v, 27, inn & ~mid, 1.6, G1)
            else:
                q = [];
                for a in (-90, 30, 150): a = math.radians(a) * half; q += [np.float32([(x + 10.5 * S * math.cos(a) + rr * S * math.cos(t), z + 10.5 * S * math.sin(a) + rr * S * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 26)]) for rr in (10, 7.4)]
                c.flat(lines(q, 1.5) & inn & ~mid, G1)
    u0, v0 = uv(cx, cy); ribbonring(c, u0, v0, 176, 30, al, 8, 0, ("#a83c4c", "#4a141d", "#cf717b")); disc(c, u0, v0, 143, 8); c.pressed([at(c, [(136 * math.cos(t), 136 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 90)], u0, v0)], al, 1.5); co = fill([at(c, [(44 * math.cos(t), 44 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 60)], u0, v0)]); steel(c, co, 8, 1.7, ("#17244f", "#24386f", "#2f4688", "#3a559c"))
    for rr in (19.5,):
        for a in (0, 120, 240): a = math.radians(a - 90)
    c.flat(lines([at(c, [(r_ * math.cos(t), r_ * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 50)], u0, v0) for r_ in (36, 32)] + [at(c, [(26 * math.cos(a) * f, 26 * math.sin(a) * f) for f in (.25, 1)], u0, v0) for a in np.linspace(0, 2 * np.pi, 17)[:-1]], 1.8) & co, G2)
    for sg in (1, -1):
        X, Z = cx, cy - sg * 330 * S; u, v = uv(X, Z); m = fill([at(c, [(88 * math.cos(t), 88 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 80)], u, v)]); c.gold(m, [], 7, 1.7); c.pressed([at(c, [(81 * math.cos(t), 81 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 80)], u, v)], m, 1.4)
        old = c.pressed; q = [];  c.pressed = lambda P, clip, w=1.5, lite=True: q.extend(P); crownsprig(c, u, v, 1.6, m); c.pressed = old; q = [(p if sg > 0 else np.float32([2 * X, 2 * Z]) - p) for p in q]; q = [p + np.float32([0, sg * 20 * S]) for p in q]; c.pressed(q, m, 1.6)
    band = al & ~box(40); c.gold(band, [], 6, 1.6); m2 = box(40) & ~box(46); c.flat(m2, "#17244f")
    for a in (6, 34): q = [np.float32([(X0 + a, Y0 + a), (X1 - a, Y0 + a), (X1 - a, Y1 - a), (X0 + a, Y1 - a), (X0 + a, Y0 + a)]) * S]; c.pressed(q, band, 1.4)
    q = []
    for x in np.linspace(X0 + 20, X1 - 20, 17): q += [np.float32([(x + 9 * math.cos(t), z + 9 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 16)]) * S for z in (Y0 + 20, Y1 - 20)]
    for z in np.linspace(Y0 + 20, Y1 - 20, 31)[1:-1]: q += [np.float32([(x + 9 * math.cos(t), z + 9 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 16)]) * S for x in (X0 + 20, X1 - 20)]
    c.pressed(q, band, 1.4); return c, dict(back="")
