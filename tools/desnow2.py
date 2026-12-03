"""Pembuang salji agresif (untuk versi tanpa teks): kesan titik kecil & malap juga.
Huruf putih atas logo teal Shell Café dilindungi."""
import cv2, numpy as np
K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))
NEAR = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
GROW = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
LOGO = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))

def snow_mask(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    hh, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    th = cv2.morphologyEx(v, cv2.MORPH_TOPHAT, K)
    cand = ((th > 16) & (v > 110) & (s < 90)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cand, 8)
    area, w, h = st[:, 4], st[:, 2], st[:, 3]
    big = (area > 900) | (np.maximum(w, h) > 40); big[0] = False
    near_big = cv2.dilate(big[lab].astype(np.uint8), NEAR) > 0
    # kawasan logo teal (latar huruf 'Shell café')
    teal = ((hh >= 82) & (hh <= 100) & (s > 90) & (v > 50)).astype(np.uint8)
    teal = cv2.morphologyEx(teal, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    in_logo = cv2.erode(teal, LOGO) > 0
    ratio = np.maximum(w, h) / np.maximum(np.minimum(w, h), 1)
    fill = area / np.maximum(w * h, 1)
    small = (~big) & (area >= 2) & (ratio < 3.0) & (fill > 0.3); small[0] = False
    pl = np.zeros(n, bool); np.logical_or.at(pl, lab[in_logo], True)
    small &= ~pl
    m = (small[lab] & ~near_big).astype(np.uint8) * 255
    return cv2.dilate(m, GROW)

def desnow(bgr):
    return cv2.inpaint(bgr, snow_mask(bgr), 4, cv2.INPAINT_TELEA)

if __name__ == "__main__":
    import sys
    img = cv2.imread(sys.argv[1]); cv2.imwrite(sys.argv[2], np.hstack([img, desnow(img)]))
