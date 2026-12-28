"""The Devil after the Lucifer of Giovanni da Modena in San Petronio, Bologna (about 1410): blue-black hair, yellow eyes, horny plates on the belly. He sits like the kings of this deck; the two souls in the fire are the risen dead of this deck's Judgement."""
from beast import *
import scene
SOUL_L = "60 684 72 684.5 82 688.5 90 696 99 699.5 103 705 103.5 712 108.5 718 108 725 104 733 97 742 92 748 89 757 88.5 764 95 772 104 780 112 789 116 797 120 795 125 780 127 765 128.5 750 129.5 744 133 743 136 745 139 743 142 742.5 146 744 149 748 152.5 756 152 763 149 775 146 787 142 798 138 806 130 809 118 811 100 812 80 812 60 812 50 808 43 798 40 785 41 774 36 772 28 768 20 756 18 745 16 730 15.5 712 19 700 25 692 35 686 47 683"
SOUL_R = "362 664.5 376 665 388 670 397 681 401 695 400 708 395 718 389 723 390 731 391 740 392 748 395.5 755 395 763 391 769 385 778 380 789 374 806 350 812 320 812 303 810 298 803 292 790 286 778 283.5 768 284 758 288 753.5 293 752 298 753.5 303 760 307 770 309 780 311 785 313 775 318 765 327 757 334 750 339 743 338 735 333 728 324 724 318 717 314.5 708 316 702 319 699 318 694 322 689 330 684 337 675 347 667"
ED = "#120c0c"
def stages(c):
    """Layers from the back to the front."""
    y = lambda v: float(c.y(v)); X = lambda u: float(c.x(u)); mir = lambda g, s_: " ".join(f"{223 + g * (t - 223) if i % 2 == 0 else t}" for i, t in enumerate(nums(s_)))
    def back(a):
        pt = lambda p: [(X(u), y(v)) for u, v in p]; scene.hills(c, [pt([(-60, 706), (-10, 688), (44, 700), (100, 716), (200, 720), (330, 712), (380, 694), (436, 690), (480, 702), (520, 712)])], y(840)); scene.meadow(c, y(812))
        for i, (s, w) in enumerate((("-18 900 -38 800 -8 716 -30 640 -14 584", 40), ("12 900 34 800 4 724 26 658 12 612", 42), ("52 900 34 800 62 730 42 676 54 636", 34), ("464 900 484 800 452 716 476 640 460 588", 40), ("434 900 412 800 444 724 422 660 438 616", 42), ("394 900 414 800 386 736 406 680", 34))): fire(a, s, w, i, -.22)
        a.done(fine=True, edge=1.0, ec=FIRE[0])
        for g in (-1, 1): q = lambda u, v: (223 + g * (u - 223), v); wing(a, q(372, 128), (q(446, 138), q(474, 262), q(470, 402), q(410, 520)), q(312, 506), q(298, 322), 3 + g, .17)
        a.done(fine=False, edge=1.7, ec=ED)
    def seat(a):
        m = c.area("40 930 34 884 44 850 40 806 56 762 60 724 82 690 92 640 140 622 223 612 306 622 356 634 366 690 388 724 392 762 408 806 404 850 414 884 408 930", False); crag(a, m, 11, 104, lift=-.16); s = a.box(m); yy = np.mgrid[s][0] / S; w = np.clip((yy - y(770)) / (y(930) - y(770)), 0, 1)[..., None] * m[s][..., None] * .34; a.a[s] += (np.float32([a.a[s][..., 0].mean() * 1.05, 34, 34]) - a.a[s]) * w; a.done(m, fine=False, edge=1.7, ec=ED)
    def trunk(a):
        T = mound(a, "150 288 122 304 108 336 118 392 134 450 128 510 122 560 140 604 180 626 223 634 266 626 306 604 324 560 318 510 312 450 328 392 338 336 324 304 296 288 223 280", ((184, 372, 54, 46, 15), (262, 372, 54, 46, 15), (223, 500, 70, 84, 16)), depth=40); coat(a, T, NAVY, lambda x, y_: 90 + float(np.clip((223 - float(c.u(x))) / 100, -1, 1)) * 34, L=92, w=18, lo=.14, hi=.74); a.done(fine=False, edge=1.5, ec=ED); plates(a, [(223, 392 + 25.5 * i, w, 27) for i, w in enumerate((26, 31, 35, 38, 39, 37, 33, 27))]); a.done(fine=True, edge=0)
    def legs(a):
        for g in (-1, 1):
            li = 0 if g < 0 else -.08; sg = lambda u: 223 + g * (u - 223)
            paw(a, sg(331), 822, 1.1, g < 0, lit=.42 + li); a.done(fine=True, edge=1.7, ec=ED); m = mound(a, mir(g, "384 600 392 654 380 712 362 762 356 806 304 806 300 760 304 706 308 652 322 610"), ((sg(346), 668, 30, 74, 10),), depth=30, lift=li); coat(a, m, NAVY, lambda x, y_: 90 + 8 * g, L=76, w=16, lo=.12, hi=.72 + li); a.done(fine=False, edge=1.5, ec=ED)
            m = mound(a, mir(g, "236 548 262 524 304 516 346 530 380 560 398 602 392 646 362 668 318 662 272 644 240 612"), ((sg(350), 596, 46, 46, 22), (sg(290), 576, 54, 40, 8, 12 * g)), depth=36, lift=li); coat(a, m, NAVY, lambda x, y_: 90 - g * 40 * float(np.clip(1 - (y_ - y(530)) / (y(620) - y(530)), 0, 1)) - 6 * g, L=74, w=17, lo=.14, hi=.80 + li); a.done(fine=False, edge=1.5, ec=ED)
    def arms(a):
        P = lambda t: np.float32([X(t[0]) * S, y(t[1]) * S]); ribbon(a, np.linspace(P((46, 118)), P((26, 850)), 30), 5.6, ("#3a2210", "#7a4c1c", "#b9802f", "#e3b04c", "#f0cc78")); a.done(fine=True, edge=1.5, ec=ED); q = lambda s_: [(X(46 + u) * S, y(118 + v) * S) for u, v in zip(nums(s_)[::2], nums(s_)[1::2])]
        for s_, r_ in (("-2 6 -20 0 -31 -20 -30 -44 -26 -66 -28 -84", (4.4, 5.4, 5.6, 5, 4.6, .4)), ("2 6 20 0 31 -20 30 -44 26 -66 28 -84", (4.4, 5.4, 5.6, 5, 4.6, .4)), ("0 14 0 -20 0 -50 0 -74 0 -98", (6, 5.2, 5, 5, .4))): ribbon(a, np.float32(smooth(q(s_), False, 9)), r_, IRON, lift=.06)
        for u in (-28, 0, 28): v = {-28: -58, 0: -72, 28: -58}[u]; [ribbon(a, np.float32(q(f"{u + g * 2} {v + 2} {u + g * 7} {v + 8} {u + g * 10} {v + 16}")), (3, 2.4, .4), IRON, lift=.06) for g in (-1, 1)]
        ribbon(a, np.float32(q("0 4 0 12 0 26")), (8, 9, 7), IRON, rings=2, lift=.05); a.done(fine=True, edge=1.6, ec=ED)
        for g, li in ((-1, 0), (1, -.08)):
            sg = lambda u: 223 + g * (u - 223); m = mound(a, mir(g, "296 296 328 300 354 328 376 372 402 414 412 446 400 470 370 472 344 446 318 412 296 380 280 340"), ((sg(334), 346, 34, 48, 12, -30 * g), (sg(384), 440, 26, 26, 8)), depth=26, lift=li); coat(a, m, NAVY, lambda x, y_: 90 - 28 * g, L=72, w=15, lo=.15, hi=.82 + li); a.done(fine=False, edge=1.5, ec=ED)
        m = mound(a, "36 452 28 424 30 392 32 362 36 344 66 344 72 366 78 398 84 430 80 460 58 474", ((54, 420, 24, 40, 9),), depth=20); coat(a, m, NAVY, lambda x, y_: 84, L=54, w=13, lo=.18, hi=.84); a.done(fine=False, edge=1.5, ec=ED); grip(a, 47, 322, 1.12, 2, lit=.44); a.done(fine=True, edge=1.7, ec=ED)
        m = mound(a, "410 440 412 470 402 506 390 536 384 556 346 552 348 526 354 492 362 458 384 440", ((386, 480, 24, 46, 9, 12),), depth=20, lift=-.06); coat(a, m, NAVY, lambda x, y_: 102, L=54, w=13, lo=.14, hi=.74); a.done(fine=False, edge=1.5, ec=ED)
    def crown(a): head(a, 223, 212, .98); a.done(fine=True, edge=1.6, ec=ED)
    def front(a):
        for o, src, dst, k in ((SOUL_L, (80, 812), (18, 850), .94), (SOUL_R, (345, 812), (424, 850), .94)): c.paste("judgement", o, src, dst, k, fine=True, show=1.8)
        chain(a, "364 540 366 620 372 690 392 750 420 788", 12); chain(a, "366 560 352 650 306 742 236 800 150 824 76 812 26 792", 12)
        for s_ in ("-8 783 4 791 18 794 30 790", "415 783 424 791 434 795 446 794"): ribbon(a, c.pts(s_, True, False), 5.2, IRON, lift=.06)
        a.done(fine=True, edge=0); grip(a, 366, 566, 1.08, -6, True, lit=.38); a.done(fine=True, edge=1.7, ec=ED); r = random.Random(4)
        for i, (u, H_, w) in enumerate(((-30, 124, 34), (-6, 88, 38), (20, 108, 36), (46, 74, 38), (72, 104, 30), (98, 52, 30), (124, 70, 24), (322, 64, 24), (348, 84, 28), (372, 60, 32), (396, 106, 34), (420, 78, 38), (446, 116, 36), (474, 92, 38))): b = r.choice((-1, 1)) * r.uniform(9, 16); fire(a, f"{u} 930 {u + b * .8} {916 - H_ * .3} {u - b} {906 - H_ * .64} {u + b * .7} {902 - H_}", w, i, -.10)
        a.done(fine=True, edge=1.0, ec=FIRE[0]); lawn(a, y(904))
    return [back, seat, trunk, legs, arms, crown, front]
@card("the-devil")
def _():
    c = Card("the-hermit"); c.slug = "the-devil"; c.rng = random.Random(9); a = Canvas(c, 1)
    for f in stages(c): a.r = random.Random(f.__name__); f(a)
    return c, dict(bottom=float(c.y(700)), k=40)
