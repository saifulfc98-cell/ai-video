"""Buang kilauan emas pada kad penutup, kekalkan teks."""
import cv2, numpy as np, sys
img = cv2.imread(sys.argv[1])
v = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[..., 2]
th = cv2.morphologyEx(v, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
cand = (th > 18).astype(np.uint8)
prot = np.zeros_like(cand)
for x0, y0, x1, y1 in [(230,600,850,800),(10,790,1070,990),(370,1015,710,1055),
                       (100,1110,980,1195),(250,1200,830,1290),(140,1400,940,1560)]:
    prot[y0:y1, x0:x1] = 1
n, lab, st, _ = cv2.connectedComponentsWithStats(cand, 8)
pl = np.zeros(n, bool); np.logical_or.at(pl, lab[prot > 0], True)
keep = (st[:, 4] < 800) & ~pl; keep[0] = False
m = cv2.dilate(keep[lab].astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
cv2.imwrite(sys.argv[2], cv2.inpaint(img, m, 6, cv2.INPAINT_TELEA))
