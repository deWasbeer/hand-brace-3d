"""Fit the parametric brace (brace_model.py) to a carved scan.

usage: python fit_model.py <scan_vox.npy> [out_prefix]

The carved scan is a fattened version of the strip, so we reduce it to its
skeleton (the strip's centreline) and fit the model's centreline to it:
rivet distance, the bulge of each arc, loop B's height and tilt, plus the
brace's position/rotation in the scan. Prints the fitted parameters.
"""
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from skimage.morphology import skeletonize
import brace_model as B

VOX = 0.6
NAMES = ["RIVET_DISTANCE", "ARC1_BULGE", "ARC2_BULGE", "LOOP_B_HEIGHT", "LOOP_B_ANGLE", "ARC3_H2", "LOOP_B_ROUNDNESS"]
NS = len(NAMES)


def skeleton_points(vox):
    lo = vox.min(0)
    ijk = np.round((vox - lo) / VOX).astype(int)
    vol = np.zeros(ijk.max(0) + 3, bool)
    vol[tuple((ijk + 1).T)] = True
    sk = skeletonize(vol)
    return (np.argwhere(sk) - 1) * VOX + lo


def model_centerline(shape, n=120):
    L, b1, b2, h, ang, h2, rb = shape
    a = np.radians(ang)
    up = [0, -np.cos(a), np.sin(a)]
    r = B.P["ROUNDNESS"]
    return np.vstack([
        B.arc_centerline(B.ARC1_PROFILE, b1, [0, 1, 0], L, n, r),
        B.arc_centerline(B.ARC2_PROFILE, b2, [0, -1, 0], L, n, r),
        B.arc_centerline([1.0, h2], h, up, L, n, rb),
    ])


def place(x):
    pts = model_centerline(x[:NS])
    pts = pts - [x[0] / 2, 0, 0]                       # rotate about the middle of the rivet axis
    return Rotation.from_rotvec(x[NS:NS + 3]).apply(pts) + x[NS + 3:NS + 6]


def cost(x, sk, tree):
    if min(x[:4]) < 3 or not (20 < x[4] < 160) or abs(x[5]) > 0.45 or not (0.15 < x[6] < 1.0):
        return 1e6
    m = place(x)
    d1 = tree.query(m)[0]                              # model -> scan skeleton
    d2 = cKDTree(m).query(sk)[0]                       # scan skeleton -> model
    hub = lambda d: np.where(d < 4, d * d, 8 * d - 16)  # robust to skeleton spurs
    return hub(d1).mean() + hub(d2).mean()


def main():
    vox = np.load(sys.argv[1])
    sk = skeleton_points(vox)
    tree = cKDTree(sk)
    c = sk.mean(0)
    ev = np.linalg.svd(sk - c)[2]                      # ev[0]: long axis (rivet axis)
    # start with the kidney (arc 1) as the free side of loop A and loop B over arc 2
    shape0 = [85, 28, 6, 38, 90, 0, 0.5]
    best = None
    for flip in (1, -1):
        for spin in np.radians(np.arange(0, 360, 30)):
            ax = flip * ev[0]
            # model x -> ax, then spin about it
            R0 = Rotation.align_vectors([ax], [[1, 0, 0]])[0]
            R = Rotation.from_rotvec(ax * spin) * R0
            x0 = np.r_[shape0, R.as_rotvec(), c]
            r = minimize(cost, x0, args=(sk, tree), method="Powell",
                         options=dict(maxiter=4000, xtol=1e-3, ftol=1e-4))
            if best is None or r.fun < best.fun:
                best = r
    r = minimize(cost, best.x, args=(sk, tree), method="Nelder-Mead",
                 options=dict(maxiter=8000, xatol=1e-3, fatol=1e-5))
    x = r.x
    d = cKDTree(place(x)).query(sk)[0]
    print(f"skeleton points: {len(sk)}, fit cost {r.fun:.2f}, "
          f"median skeleton-to-model distance {np.median(d):.2f} mm, 90% within {np.percentile(d, 90):.2f} mm")
    for k, v in zip(NAMES, x[:NS]):
        print(f"  {k} = {v:.1f}")
    if len(sys.argv) > 2:
        np.save(sys.argv[2] + "_skel.npy", sk)
        np.save(sys.argv[2] + "_fit.npy", x)


if __name__ == "__main__":
    main()
