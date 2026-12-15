"""Strip width and thickness from brightness profiles (full width at half maximum).

At points where the band is seen almost face-on, the bright strip's width across
its projected direction is WIDTH (times a known projection factor); where it is
seen almost edge-on, it is THICK. Measuring the width at half the peak
brightness (FWHM) is insensitive to blur and needs no threshold.

usage: python measure_strip_fwhm.py <video_dir> <a:b> <mm_per_unit> <curves.npz>
"""
import sys
import numpy as np, cv2
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
import carve as Cv
import freeform_brace as FB
from curve_fit import curves
from overlay import local_frame


def fwhm(gray, uv, q, half=22, step=0.25):
    s = np.arange(-half, half + step, step)
    pts = uv[None, :] + s[:, None] * q[None, :]
    prof = map_coordinates(gray, [pts[:, 1], pts[:, 0]], order=1, mode="nearest")
    bg = np.median(np.r_[prof[:16], prof[-16:]])
    c = len(s) // 2
    win = slice(c - 16, c + 17)                      # peak must be within +/-4 px of the centreline
    pk_i = c - 16 + int(np.argmax(prof[win]))
    pk = prof[pk_i]
    if pk - bg < 40:
        return None                                  # low contrast: skip
    h = (pk + bg) / 2
    l = pk_i
    while l > 0 and prof[l] > h:
        l -= 1
    r = pk_i
    while r < len(s) - 1 and prof[r] > h:
        r += 1
    if l == 0 or r == len(s) - 1:
        return None
    # sub-sample crossing positions
    xl = s[l] + (h - prof[l]) / (prof[l + 1] - prof[l]) * step
    xr = s[r - 1] + (prof[r - 1] - h) / (prof[r - 1] - prof[r]) * step
    return xr - xl


def main():
    d, fr, mm, npz = sys.argv[1:5]
    a, b = map(int, fr.split(":"))
    mm = float(mm)
    z = np.load(npz)
    R, C = z["R"], z["C"]
    cams, imgs, c, e1, e2, n = local_frame(d, a, b, mm)
    to_world = lambda P: c + (P[:, :1] * e1 + P[:, 1:2] * e2 + P[:, 2:3] * n) / mm
    cs = curves(R, C)
    nA = FB.plane_normal(np.vstack([cs[2], cs[1]]))
    nB = FB.plane_normal(np.vstack([cs[0], cs[1]]))
    arcs = []
    for arc, ref in ((cs[0], nB), (cs[1], nA), (cs[2], nA)):
        t = np.gradient(arc, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
        B = FB.twist_free_band(arc, ref)
        keep = (np.linalg.norm(arc - R[0], axis=1) > 9) & (np.linalg.norm(arc - R[1], axis=1) > 9)
        arcs.append((arc[keep], t[keep], B[keep], np.cross(t, B)[keep]))
    W_obs, T_obs = [], []
    for im in imgs:
        cam = cams[im["cam"]]
        gray = cv2.cvtColor(cv2.imread(f"{d}/images/{im['name']}"), cv2.COLOR_BGR2GRAY).astype(float)
        proj = lambda P: Cv.project(cam, im, to_world(P))[0]
        allUV = np.vstack([proj(A[0]) for A in arcs])
        owner = np.concatenate([np.full(len(A[0]), k) * 1000 + np.arange(len(A[0])) for k, A in enumerate(arcs)])
        tree = cKDTree(allUV)
        for k, (P, t, B, Th) in enumerate(arcs):
            uv = proj(P)
            d1 = (proj(P + 0.5 * t) - uv) / 0.5
            db = (proj(P + 0.5 * B) - uv) / 0.5
            dt = (proj(P + 0.5 * Th) - uv) / 0.5
            for i in range(len(P)):
                L = np.linalg.norm(d1[i])
                if L < 1.0:
                    continue
                q = np.array([-d1[i][1], d1[i][0]]) / L
                if any(abs(owner[j] - (k * 1000 + i)) > 12 for j in tree.query_ball_point(uv[i], 26)):
                    continue                          # another strip nearby on screen
                a_w, a_t = abs(db[i] @ q), abs(dt[i] @ q)     # px per mm of width / thickness, across
                face_on = a_t * 1.5 < 0.08 * a_w * 6.0
                edge_on = a_w * 6.0 < 0.15 * a_t * 1.5
                if not (face_on or edge_on):
                    continue
                w = fwhm(gray, uv[i], q)
                if w is None:
                    continue
                if face_on:
                    W_obs.append(w / a_w)
                else:
                    T_obs.append(w / a_t)
    W_obs, T_obs = np.array(W_obs), np.array(T_obs)
    for name, v in (("width", W_obs), ("thickness", T_obs)):
        if len(v) == 0:
            print(f"{name}: no usable views"); continue
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        print(f"{name}: median {med:.2f} mm (middle half {q1:.2f}-{q3:.2f}), from {len(v)} profiles")


if __name__ == "__main__":
    main()
