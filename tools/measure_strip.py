"""Estimate the strip's width and thickness from the video.

The fitted centrelines fix where the strip is; its cross-section decides how
wide it looks from each camera. For a grid of (width, thickness) we build the
solid, project it into every tracked frame and compare it with the brace mask
(intersection-over-union near the brace). The best pair is the measurement.

usage: python measure_strip.py <video_dir> <a:b> <mm_per_unit> <curves.npz>
"""
import sys
import numpy as np, cv2
import carve as Cv
import freeform_brace as FB
from overlay import local_frame, rasterize


def silhouette(mesh, cam, im, to_world, shape):
    return rasterize(mesh, lambda P: Cv.project(cam, im, to_world(P)), shape, n=120000)


def main():
    d, fr, mm, npz = sys.argv[1:5]
    a, b = map(int, fr.split(":"))
    mm = float(mm)
    z = np.load(npz)
    cams, imgs, c, e1, e2, n = local_frame(d, a, b, mm)
    to_world = lambda P: c + (P[:, :1] * e1 + P[:, 1:2] * e2 + P[:, 2:3] * n) / mm
    imgs = imgs[::3]
    # region of interest: around the brace (keeps the tape and floor marks out)
    ref, _, _ = FB.build(z["R"], z["C"], z["T"])
    masks, rois = [], []
    for im in imgs:
        img = cv2.imread(f"{d}/images/{im['name']}")
        roi = cv2.dilate(silhouette(ref, cams[im["cam"]], im, to_world, img.shape[:2]),
                         np.ones((21, 21), np.uint8))
        # threshold chosen per frame from the pixels around the brace only (Otsu):
        # a fixed high threshold drops the shaded side of the band and biases thin
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        thr, _ = cv2.threshold(g[roi > 0].reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        m = (g > thr).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))   # fill dirt specks only
        masks.append(m)
        rois.append(roi)
    results = []
    for W in (4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 9.0):
        for T in (0.8, 1.2, 1.6, 2.0, 2.5, 3.0):
            FB.WIDTH, FB.THICK = W, T
            mesh, _, _ = FB.build(z["R"], z["C"], z["T"])
            inter = union = 0
            for im, m, roi in zip(imgs, masks, rois):
                s = silhouette(mesh, cams[im["cam"]], im, to_world, m.shape)
                mm_ = m & roi
                inter += int((s & mm_).sum())
                union += int((s | mm_).sum())
            results.append((inter / union, W, T))
            print(f"width {W:.1f}  thickness {T:.1f}  IoU {inter / union:.4f}", flush=True)
    results.sort(reverse=True)
    print("best:", results[:3])


if __name__ == "__main__":
    main()
