"""Buang titik salji (overlay efek) daripada bingkai video, kekalkan teks."""
import cv2, numpy as np

K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
NEAR = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))

def snow_mask(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    v, s = hsv[..., 2], hsv[..., 1]
    th = cv2.morphologyEx(v, cv2.MORPH_TOPHAT, K)
    cand = ((th > 35) & (v > 150) & (s < 70)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cand, 8)
    area, w, h = st[:, 4], st[:, 2], st[:, 3]
    big = (area > 450) | (np.maximum(w, h) > 28)
    big[0] = False
    big_mask = big[lab].astype(np.uint8)
    # baris teks: huruf bercantum bila diregang mendatar -> lindungi
    line = cv2.dilate(cand, cv2.getStructuringElement(cv2.MORPH_RECT, (41, 7)))
    m2, lab2, st2, _ = cv2.connectedComponentsWithStats(line, 8)
    txt = (st2[:, 2] > 160) & (st2[:, 3] < 140); txt[0] = False
    big_mask |= txt[lab2].astype(np.uint8)
    near_big = cv2.dilate(big_mask, NEAR) > 0
    fill = area / np.maximum(w * h, 1)
    ratio = np.maximum(w, h) / np.maximum(np.minimum(w, h), 1)
    small = (~big) & (area >= 3) & (ratio < 2.2) & (fill > 0.45)
    small[0] = False
    m = small[lab] & ~near_big
    m = cv2.dilate(m.astype(np.uint8) * 255,
                   cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    return m

def desnow(bgr):
    m = snow_mask(bgr)
    return cv2.inpaint(bgr, m, 4, cv2.INPAINT_TELEA)

if __name__ == "__main__":
    import sys
    img = cv2.imread(sys.argv[1]); out = desnow(img)
    cv2.imwrite(sys.argv[2], np.hstack([img, out]))
