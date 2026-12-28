"""Brings out the pressed lines of the gold, which hardly show in the scans, with positions of the straightened picture: python relief.py out.png slug u0 v0 u1 v1 zoom"""
import cv2, numpy as np, sys
from rect import corners, W, H
out, slug = sys.argv[1:3]; u0, v0, u1, v1, z = map(float, sys.argv[3:8]); w, h = int((u1 - u0) * z), int((v1 - v0) * z)
A = np.float64([[z, 0, -u0 * z], [0, z, -v0 * z], [0, 0, 1]]) @ cv2.getPerspectiveTransform(corners(slug), np.float32([(0, 0), (W, 0), (W, H), (0, H)]))
lab = cv2.cvtColor(cv2.warpPerspective(cv2.imread(f"scan/{slug}.jpg"), A, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
L = lab[..., 0]; even = cv2.GaussianBlur(L, (0, 0), 7 * z); spread = np.sqrt(cv2.GaussianBlur((L - even) ** 2, (0, 0), 9 * z)) + 2.5          # the same contrast everywhere, in dark and in light places
lab[..., 0] = np.clip(48 + 21 * (L - even) / spread, 0, 100); lab[..., 1:] *= 1.5; im = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8)
for u in range(int(-(-u0 // 20)) * 20, int(u1), 20): x = int((u - u0) * z); cv2.line(im, (x, 0), (x, 8), (255, 255, 0), 1); cv2.putText(im, str(u), (x + 2, 14), 0, .42, (255, 255, 0), 1, cv2.LINE_AA)
for v in range(int(-(-v0 // 20)) * 20, int(v1), 20): y = int((v - v0) * z); cv2.line(im, (0, y), (8, y), (255, 255, 0), 1); cv2.putText(im, str(v), (10, y + 4), 0, .42, (255, 255, 0), 1, cv2.LINE_AA)
cv2.imwrite(out, im)
