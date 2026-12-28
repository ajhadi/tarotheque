"""The two men who fall from the Tower: heads first, away from the wall. One has the white shirt of The Hanged Man, the other is the man from Strength. Their heads are the Knight of Cups and the Page of Wands, who are painted from the side."""
from common import *
from things import *
from paint import *
from beast import ribbon, smooth as curve
class Place:
    """Turns positions of another scan into places on this card, like Card.paste does."""
    def __init__(self, c, src, dst, k, rot=0, flip=False): self.c, self.src, self.dst, self.k, self.rot, self.flip = c, np.float32(src), dst, k, rot, flip; an = math.radians(rot); self.R = np.array([[math.cos(an), -math.sin(an)], [math.sin(an), math.cos(an)]]) @ np.diag([(-1 if flip else 1) * 1.03 * KY * k, KY * k]); self.D = np.array([float(c.x(dst[0])), float(c.y(dst[1]))])
    def at(self, p): return np.float32(((np.float32(p) - self.src) @ self.R.T + self.D) * S)
    def mask(self, s): q = nums(s); return fill([self.at(curve(list(zip(q[::2], q[1::2]))))])
    def limb(self, a, s, r, tones, **o): q = nums(s); return ribbon(a, self.at(curve(list(zip(q[::2], q[1::2])), False, 9)), np.float32(r) * KY * self.k, tones, **o)
    def pen(self, w, col, *z):
        """Thin drawn lines, pointed at both ends; w is their width on the card."""
        for s in z:
            q = nums(s); p = self.at(curve(list(zip(q[::2], q[1::2])), False, 9)); d = np.gradient(p, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6)
            r = w * S / 2 * (.4 + .6 * np.sin(np.linspace(0, np.pi, len(p))))[:, None]; self.c.flat(fill([np.vstack([p + n * r, (p - n * r)[::-1]])]), col)
    def dots(self, r, col, *z):
        for q in z: x, y = self.at([q])[0]; self.c.flat(fill([np.float32([(x + r * S * math.cos(t), y + r * S * math.sin(t)) for t in np.linspace(0, 6.1, 20)])]), col)
    def paste(self, slug, s, **o): return self.c.paste(slug, s, tuple(self.src), self.dst, self.k, self.rot, self.flip, **o)
HEADS = {"knight-of-cups": ((183, 162), 139, "206 31 215 38 224 49 231 60 235 73 237 84 240 91 246.5 99 244.5 102 240 104 241.5 108 241.5 111 238 113.5* 239.8 117 239 120 236.5 123 238.5 127 237 131 231 134.5 222 139 216 143 213 151 212 166* 192 168 170 168 154 164* 154 146 157 133 159 124* 150 131 138 133 128 131 124 134.5 115 133 111 126 104 121 100.5 113 104 108 100 102 100 94 104 88 112 81 122 76 128 69 131 58 137 48 147 40 160 34 170 29 185 28 198 29", "212 70 222 58 234 74 238 92 246 100 241 112 239 122 238 130 224 139 214 146 190 146 168 146 158 142 160 126 172 118 186 104 200 92"),
    "page-of-wands": ((198, 221), 199, "200 64 214 69 226 75 234 84 240 92 247 100 252 110 256 122 259 129 265 136 269.5 142 268 146 263 148.5 265 153 265 157 262 160.5* 264 164 262 168 261.5 172 263.5 178 260 183 250 187 240 191 232 198 228 208 227 226* 200 228 180 227 169 222* 168 208 164 200* 150 204 135 208 122 207 113 201 105 197 100 191 93 190 97 183 97 178 91 172 92 166 100 163 105 161 98 154 96 148 102 145 108 143 112 137 122 132 128 126 128 112 131 102 138 90 150 78 163 72 175 69 186 64", "226 106 240 103 250 112 257 126 268 141 265 158 262 178 248 189 234 198 228 228 178 228 172 212 178 196 188 176 194 160 204 146 216 132 220 118")}
def head(P, slug, to, k, rot, cover):
    """A head painted from the side on another card. It is traced at the size of its own card and set in place as vectors, so that the small face keeps its eye and mouth. to: where the foot of the neck goes, cover: what lies in front of it."""
    foot, line, outline, warm = HEADS[slug]; b = Card(slug); D = P.at([to])[0]; a = math.radians(rot); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); o = np.array([float(b.x(foot[0])), float(b.y(foot[1]))]) * S
    b.face(warm, c="#e8cdb0", k=.7, g=.72)
    r = round(float(b.y(line)) * S)
    for im in (b.img, b.sharp): im[r:r + 100] = im[r - (np.arange(100) * .55).astype(int)]                # the neck goes on below the collar of its own card
    m = b.area(outline); front = cv2.warpAffine(u8(cover), np.float32(np.hstack([k * R, (D - k * R @ o)[:, None]])), (CW, CH), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP) > 0; m &= ~front
    b.flat(b.rim(m, 1.3 / k) & ~front, INK); b.zones |= m; b.show(m, 0); t = b.svg("", back="", kf=18, tol=1.0, turd=24); t = t[t.index('<g transform="scale(2)"></g>') + 28:]; t = t[:t.index('<g transform="scale(2)">')]
    n = f"head{len(P.c.over)}"; P.c.over.append(f'<defs><g id="{n}">{t}</g></defs><use href="#{n}" transform="translate({D[0] / S:.2f} {D[1] / S:.2f}) rotate({rot}) scale({k} {k}) translate({-o[0] / S:.2f} {-o[1] / S:.2f}) scale(.5)"/>')
SHIRT = ("#8f7d60", "#cdbd9a", "#ece1c6", "#f7f1e0"); HOSE = ("#2a3317", "#465922", "#637a32", "#8a9f50"); SKIN = ("#7c4c34", "#b98462", "#dcae8b", "#f0d2b5"); BOOT = ("#58141f", "#8f2836", "#b8434f", "#d6757a")
HIPS = "178 548 172 524 178 504 200 492 232 487 262 492 278 506 278 526 270 548 224 554"
TORSO = "184 532 196 525 214 521 232 520 250 522 263 530 263 545 268 558 274 574 284 600 298 628 302 648 290 664 268 675 250 684 241 675 229 669 215 667 202 671 191 682 170 674 148 662 138 646 152 628 170 612 181 592 181 570 182 550"
MAN = "119 126 120 117 126 111 138 108 152 107 158 110 162 114 170 107 180 102 190 101 196 106 196 118 190 127 181 136 172 146 166 157 163 172 161 190 157 208 154 222 157 234 163 244 171 249 179 251 183 262 187 271 200 277 225 280 240 274 252 265 261 261 262 269 267 275 274 284 279 294 281 306 281 322 280 336 276 348 270 360 264 372 258 386 253 400 249 412 246 422 250 434 255 444 260 456 267 468 273 480 280 496 286 514 290 530 290 538 285 546 287 562 290 580 294 600 297 614 303 628 312 642 322 654 330 668 338 682 342 694 341 722 341 745 330 750 315 744 300 738 292 724 284 712 276 700 276 688 273 675 268 662 258 648 248 634 240 618 234 604 228 590 222 575 217 566 200 565 185 565 175 563 172 570 164 582 154 594 147 606 143 618 143 630 148 642 156 656 164 672 170 686 172 698 150 698 130 702 114 708 112 696 110 684 106 668 102 652 96 636 92 620 90 604 92 588 98 570 104 552 111 537 115 522 122 505 128 490 130 470 128 455 126 440 128 420 128 400 127 385 126 370 128 350 130 330 133 312 138 300 133 294 124 286 116 276 111 262 109 248 107 232 106 215 105 198 105 182 108 170 112 158 115 145 117 134"
TUNIC = "160 290 200 272 262 274 284 300 284 330 262 390 248 420 268 466 292 530 290 560 236 580 190 572 140 556 92 560 116 512 128 440 128 370 134 316"
def hand(a, P, wrist, an, k=1.0, spread=1.0):
    """Open hand: wrist and direction in positions of the scan."""
    d = lambda t, l: (wrist[0] + l * k * math.cos(math.radians(an + t)), wrist[1] + l * k * math.sin(math.radians(an + t))); f = lambda p: " ".join(f"{x:.1f} {y:.1f}" for x, y in p)
    for t, l in ((34, 46), (13, 56), (-7, 57), (-27, 50)): P.limb(a, f([d(t * .6, 14), d(t * spread, 34), d(t * 1.12 * spread, l)]), (5.6 * k, 5.2 * k, 4.6 * k, 2.2 * k), SKIN)
    P.limb(a, f([d(60, 8), d(66, 24), d(56, 38)]), (6 * k, 5.4 * k, 2.4 * k), SKIN); P.limb(a, f([d(0, -8), d(0, 12), d(0, 27)]), (9 * k, 14 * k, 12 * k), SKIN)
def white(c, dst, k, rot):
    P = Place(c, (222, 600), dst, k, rot); a = Canvas(c, 41); ln = lambda m, w, col, al, *q: [a.stroke(P.at(curve(list(zip(nums(t)[::2], nums(t)[1::2])), False, 7)), w, w * .7, col, al, m, tip=.2) for t in q]
    legs = (("244 520 248 500 262 446 290 398 314 366 322 346 312 316 303 284 306 256 310 242 302 232 306 216 322 202 340 188 356 178 360 184 352 204 340 226 333 246 344 282 357 316 368 342 368 366 356 388 336 426 316 466 298 508 284 536 262 538", ("318 360 334 356 350 360", "312 372 326 376 338 386", "262 470 280 462 296 466", "308 250 320 254 332 250"), ("350 336 352 356 344 378 326 412", "318 262 326 290 336 314")),
            ("164 508 152 452 139 402 128 364 119 342 121 320 132 290 141 250 151 214 155 200 147 178 133 154 120 130 125 121 141 132 160 154 176 182 178 200 180 228 180 264 174 300 167 328 170 346 186 392 204 442 216 500 214 530 186 540 168 532", ("130 346 146 350 160 346", "132 362 148 364 162 372", "168 470 184 462 200 468", "154 206 166 210 178 206"), ("134 330 138 352 146 380 158 424", "156 230 152 262 144 294")))
    a.form(P.mask(HIPS), HOSE, 7, soft=1.6); a.done(fine=True, edge=1.3)
    for o, dark, light in legs: m = P.mask(o); a.form(m, HOSE, 7, soft=1.6); ln(m, 2.4, HOSE[3], .55, *light); ln(m, 1.3, HOSE[0], .8, *dark); a.done(fine=True, edge=1.3)
    arms = ((lambda: hand(a, P, (56, 776), 116), "178 646 162 622 140 634 112 654 86 684 68 714 54 744 44 772 54 782 70 782 80 758 94 732 112 706 134 694 158 684 176 674", ("92 684 104 692 112 706", "80 700 94 708 102 720", "132 640 140 656 140 676", "50 762 62 768 74 768")), (lambda: hand(a, P, (376, 754), 52), "268 646 284 620 306 632 334 652 356 682 370 708 382 734 390 748 380 760 366 764 356 744 342 722 324 704 304 692 284 684 270 676", ("350 676 340 688 330 704", "362 694 350 706 342 720", "310 636 304 654 302 678", "382 738 370 746 358 748")))
    for h, o, f in arms: h(); m = P.mask(o); a.form(m, SHIRT, 6, soft=1.6); ln(m, 1.3, "#a08a66", .85, *f); a.done(fine=True, edge=1.3)
    m = P.paste("the-hanged-man", TORSO, fine=True, show=1.3); c.calm(m & P.mask("130 515 320 515 320 700 130 700"), 14)
    P.pen(1.3, INK, "182 534 196 525 214 521 232 520 250 522 265 531"); P.dots(.75, "#8a7452", *((233 - 1.05 * i, 534 + 11.4 * i) for i in range(11))); P.pen(1.5, INK, "250 682 241 673 229 667 215 665 202 669 191 680"); head(P, "knight-of-cups", (217, 674), .40, 170, m)
def cloth(c, part, m, sash):
    """The dark blue tunic gets the blue it has on our Strength card, and a drawn edge."""
    ys, xs = np.nonzero(m); z = slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1); a = cv2.cvtColor(c.img[z].astype(np.float32) / 255, cv2.COLOR_BGR2LAB)[..., 1]; red = cv2.dilate(u8((a > 14) & sash[z]), disk(4))
    for im in (c.img, c.sharp): im[z] = cv2.inpaint(im[z], red, 5, cv2.INPAINT_TELEA)
    lab = G(cv2.cvtColor(c.img[z].astype(np.float32) / 255, cv2.COLOR_BGR2LAB), 1.5); b = u8((lab[..., 2] < 3) & (lab[..., 1] < 22) & (lab[..., 0] < 48) & part[z])
    b = cv2.morphologyEx(cv2.morphologyEx(b, cv2.MORPH_CLOSE, disk(7)), cv2.MORPH_OPEN, disk(4)); n, lb, st, _ = cv2.connectedComponentsWithStats(b); b = u8(lb == 1 + int(np.argmax(st[1:, 4]))); b = u8(G(b.astype(np.float32), 2.5) > .5); full = np.zeros(m.shape, bool); full[z] = b > 0
    c.calm(full, 5); c.tint(full, "#2f4585", .85, .6); c.flat(c.rim(full, 1.1) & m, INK)
def blue(c, dst, k, rot, flip=True):
    P = Place(c, (205, 400), dst, k, rot, flip); a = Canvas(c, 42)
    for s, f in (("113 700 172 694 169 720 166 742 156 760 140 772 122 784 104 797 88 803 77 797 82 782 96 762 110 742 116 722", ("118 716 142 712 166 712", "112 742 136 734 162 732", "100 762 124 754 150 752")), ("284 708 342 694 344 722 344 750 338 770 326 786 314 803 302 812 291 805 289 786 296 766 300 748 294 730", ("292 726 316 716 342 716", "300 748 320 738 342 738", "300 768 316 760 334 764"))):
        m = P.mask(s); a.form(m, BOOT, 5); [a.stroke(P.at(curve(list(zip(nums(t)[::2], nums(t)[1::2])), False, 6)), 1.3, 1.0, BOOT[0], .7, m, tip=.3) for t in f]
    a.done(fine=True, edge=1.3); m = P.paste("strength", MAN, fine=True, show=1.3); c.tint(P.mask("158 124 172 118 188 113 192 118 184 124 172 130 160 133 152 128") & m, scan("#b98068"), 1.0, 1)
    cloth(c, P.mask(TUNIC) & m, m, P.mask("212 312 296 306 296 380 212 380") & m); c.calm(m & P.mask("84 566 346 580 346 800 84 800"), 7); P.pen(1.5, INK, "181 263 187 273 200 279 225 282 240 276 252 267 262 263"); head(P, "page-of-wands", (224, 274), .33, 152, m); return m
