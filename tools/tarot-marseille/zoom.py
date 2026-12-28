"""Close-ups, scan above result: python zoom.py out.png height cols "slug x0 y0 x1 y1" ..."""
import sys, cv2, numpy as np
out, H, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); T = []
for a in sys.argv[4:]:
    k, *b = a.split(); x0, y0, x1, y1 = map(float, b); f = H / (y1 - y0); W = round((x1 - x0) * f); q = []
    for p, s in ((f"flat/{k}.png", 2.4), (f"out/{k}.png", 1.0)):
        im = cv2.imread(p); c = im[int(y0 * s):int(y1 * s), int(x0 * s):int(x1 * s)]; c = cv2.resize(c, (W, H), interpolation=cv2.INTER_AREA if s * (y1 - y0) > H else cv2.INTER_CUBIC)
        st = 20 if x1 - x0 <= 220 else 50
        for u in range(int(x0 // st + 1) * st, int(x1), st): X = round((u - x0) * f); cv2.line(c, (X, 0), (X, 5), (200, 0, 200), 1); cv2.putText(c, str(u), (X - 9, 15), 0, .34, (200, 0, 200), 1, cv2.LINE_AA)
        for u in range(int(y0 // st + 1) * st, int(y1), st): Y = round((u - y0) * f); cv2.line(c, (0, Y), (5, Y), (200, 0, 200), 1); cv2.putText(c, str(u), (6, Y + 4), 0, .34, (200, 0, 200), 1, cv2.LINE_AA)
        q.append(c)
    t = np.vstack(q); cv2.putText(t, k, (W // 2 - 40, 2 * H - 6), 0, .4, (0, 0, 220), 1, cv2.LINE_AA); T.append(cv2.copyMakeBorder(t, 0, 4, 0, 4, cv2.BORDER_CONSTANT, value=(255, 0, 255)))
rows = [np.hstack(T[i:i + cols]) for i in range(0, len(T), cols)]; w = max(r.shape[1] for r in rows)
cv2.imwrite(out, np.vstack([cv2.copyMakeBorder(r, 0, 0, 0, w - r.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for r in rows]))
