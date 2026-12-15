"""mm per COLMAP unit from two tape-measure marks picked in one tracked frame.

usage: python tape_scale.py <video_dir> <image_name> u1 v1 u2 v2 <distance_mm>
Each pixel is cast as a ray onto the fitted ground plane (the tape lies on it).
"""
import sys
import numpy as np
from carve import read_model, ground_plane


def ray_plane(cam, img, uv, n, c0):
    model, w, h, p = cam
    f, cx, cy, k = p
    x, y = (uv[0] - cx) / f, (uv[1] - cy) / f
    for _ in range(10):  # undo SIMPLE_RADIAL distortion
        r2 = x * x + y * y
        x, y = (uv[0] - cx) / f / (1 + k * r2), (uv[1] - cy) / f / (1 + k * r2)
    d = img["R"].T @ np.array([x, y, 1.0])
    o = -img["R"].T @ img["t"]
    s = ((c0 - o) @ n) / (d @ n)
    return o + s * d


if __name__ == "__main__":
    d, name = sys.argv[1], sys.argv[2]
    u1, v1, u2, v2, mm = map(float, sys.argv[3:8])
    cams, imgs, pts = read_model(d)
    n, c0 = ground_plane(pts)
    img = next(i for i in imgs if i["name"] == name)
    a = ray_plane(cams[img["cam"]], img, (u1, v1), n, c0)
    b = ray_plane(cams[img["cam"]], img, (u2, v2), n, c0)
    print(f"{name}: global plane {mm / np.linalg.norm(a - b):.3f} mm per unit")
    # the tarp is draped, so refit the plane to the tarp right around the tape
    for _ in range(3):
        mid = (a + b) / 2
        r = 1.5 * np.linalg.norm(a - b)
        near = pts[np.linalg.norm(pts - mid, axis=1) < r]
        n, c0 = ground_plane(near)
        a = ray_plane(cams[img["cam"]], img, (u1, v1), n, c0)
        b = ray_plane(cams[img["cam"]], img, (u2, v2), n, c0)
    print(f"{name}: local plane ({len(near)} pts) {mm / np.linalg.norm(a - b):.3f} mm per unit")
