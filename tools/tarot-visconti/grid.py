"""Straightened picture of a painted card with a grid in picture coordinates and the edge of its automatic mask: python grid.py out.png zoom slug[,u0,v0,u1,v1] ..."""
import cv2, numpy as np, sys, os; GAM = float(os.environ.get("GAM", .72))
z = float(sys.argv[2]); out = []; mask = "-m" not in sys.argv
for a in [t for t in sys.argv[3:] if t != "-m"]:
    n, *b = a.split(","); u0, v0, u1, v1 = map(int, b) if b else (0, 0, 446, 946); im = cv2.imread(f"big/{n}.png"); k = (im.shape[1] / (446 + 24)); im = im[int((v0 + 12) * k):int((v1 + 12) * k), int((u0 + 12) * k):int((u1 + 12) * k)]; w, h = int((u1 - u0) * z), int((v1 - v0) * z); im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA if k > z else cv2.INTER_CUBIC); im = np.clip(255 * (im / 255.) ** GAM, 0, 255).astype(np.uint8)
    m = cv2.imread(f"mask/{n}.png", 0)
    if m is not None and mask: q = m.shape[1] / 470; m = cv2.resize(m[int((v0 + 12) * q):int((v1 + 12) * q), int((u0 + 12) * q):int((u1 + 12) * q)], (w, h)); cs, _ = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); cv2.drawContours(im, cs, -1, (255, 255, 0), 1)
    st = 50 if z < 2.6 else 25
    for u in range(-(-u0 // st) * st, u1, st): x = int((u - u0) * z); cv2.line(im, (x, 0), (x, h), (255, 0, 255) if u % 100 == 0 else (200, 200, 90), 1); cv2.putText(im, str(u), (x + 2, 10), 0, .36, (255, 255, 255), 1, cv2.LINE_AA)
    for v in range(-(-v0 // st) * st, v1, st): y = int((v - v0) * z); cv2.line(im, (0, y), (w, y), (255, 0, 255) if v % 100 == 0 else (200, 200, 90), 1); cv2.putText(im, str(v), (1, y - 2), 0, .36, (255, 255, 255), 1, cv2.LINE_AA)
    out.append(im)
h = max(o.shape[0] for o in out); cv2.imwrite(sys.argv[1], np.hstack([cv2.copyMakeBorder(o, 0, h - o.shape[0], 0, 8, cv2.BORDER_CONSTANT) for o in out]))
