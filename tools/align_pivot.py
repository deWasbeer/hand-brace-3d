"""Does the upper loop pivot on the rivets? Test on another video.

Takes the brace fitted in one video and places it in another video's scene:
  1. rigid: the whole brace moved/rotated as one piece (6 numbers)
  2. pivot: the same, plus the upper loop's top strip turned about the
     rivet-to-rivet axis by an angle (7 numbers)
If (2) fits the silhouettes clearly better and the angle is large, the upper
loop sits at a different angle in that video.

usage: python align_pivot.py <video_dir> <a:b> <mm_per_unit> <curves.npz> <out_prefix>
"""
import sys
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from curve_fit import Problem, curves
import carve as Cv


def model_points(R, C, T, phi):
    C = C.copy()
    if phi:
        ax = (R[1] - R[0]) / np.linalg.norm(R[1] - R[0])
        C[0] = Rotation.from_rotvec(np.radians(phi) * ax).apply(C[0] - R[0]) + R[0]
    return curves(R, C, T)


def residuals(x, pr, R, C, T, pivot, cov=True, clip=20.0):
    phi = x[6] if pivot else 0.0
    cs = model_points(R, C, T, phi)
    P = Rotation.from_rotvec(x[:3]).apply(np.vstack(cs)) + x[3:6]
    W = pr.to_world(P)
    out = []
    for k, im in enumerate(pr.imgs):
        uv, z = Cv.project(pr.cams[im["cam"]], im, W)
        H, Wd = pr.dt[k].shape
        u = np.clip(uv[:, 0], 0, Wd - 1).astype(int)
        v = np.clip(uv[:, 1], 0, H - 1).astype(int)
        inside = (uv[:, 0] >= 0) & (uv[:, 0] < Wd) & (uv[:, 1] >= 0) & (uv[:, 1] < H)
        out.append(np.where(inside, np.minimum(pr.dt[k][v, u], clip), clip))
        if cov and len(pr.cov[k]):
            from scipy.spatial import cKDTree
            out.append(0.7 * np.minimum(cKDTree(uv).query(pr.cov[k])[0], clip))
    return np.concatenate(out)


def placed(x, R, C, T, pivot):
    phi = x[6] if pivot else 0.0
    cs = model_points(R, C, T, phi)
    return [Rotation.from_rotvec(x[:3]).apply(c) + x[3:6] for c in cs]


def main():
    d, fr, mm, npz, out = sys.argv[1:6]
    a, b = map(int, fr.split(":"))
    z = np.load(npz)
    R, C, T = z["R"], z["C"], z["T"]
    cen = np.vstack(curves(R, C, T)).mean(0) * [1, 1, 0]   # centre in x,y only: z=0 stays the floor
    R, C, T = R - cen, C - cen, T - cen
    pr = Problem(d, a, b, float(mm), 3)
    # 1) search: the lower loop rests on the floor in every video, so try every turn about
    #    the vertical, both faces down, and the upper loop's pivot over its whole range
    def start(yaw, flip, phi):
        rot = Rotation.from_euler("z", yaw, degrees=True) * Rotation.from_euler("x", 180 * flip, degrees=True)
        P = rot.apply(np.vstack(model_points(R, C, T, phi)))
        return np.r_[rot.as_rotvec(), 0.0, 0.0, -P[:, 2].min()]
    cands = []
    import os
    if os.environ.get("FULL"):
        # any orientation (the brace may rest on another side), every pivot angle
        for rot in Rotation.random(int(os.environ["FULL"]), random_state=2):
            for phi in range(-150, 151, 15):
                P = rot.apply(np.vstack(model_points(R, C, T, phi)))
                x = np.r_[rot.as_rotvec(), 0.0, 0.0, -P[:, 2].min(), phi]
                cands.append((np.mean(residuals(x, pr, R, C, T, True, cov=False)), x, phi))
    else:
        for flip in (0, 1):
            for yaw in range(0, 360, 6):
                for phi in range(-120, 121, 15):
                    x = np.r_[start(yaw, flip, phi), phi]
                    cands.append((np.mean(residuals(x, pr, R, C, T, True, cov=False)), x, phi))
    cands.sort(key=lambda t: t[0])
    print("best search candidates (cost, pivot):", [(round(c, 2), p) for c, _, p in cands[:6]])
    rigid0 = sorted([c for c in cands if c[2] == 0], key=lambda t: t[0])
    best = {False: [c[1][:6] for c in rigid0[:6]], True: [c[1] for c in cands[:8]]}
    results = {}
    for pivot in (False, True):
        fits = []
        for x0 in best[pivot]:
            x = x0.copy()
            for margin in (35, 22):
                cs = placed(x, R, C, T, pivot)
                # restrict skeleton pixels to the neighbourhood of the current placement
                pts = pr.to_world(np.vstack(cs))
                pr.cov = []
                import cv2
                for k, im in enumerate(pr.imgs):
                    uv, _ = Cv.project(pr.cams[im["cam"]], im, pts)
                    near = np.zeros_like(pr.skel[k], np.uint8)
                    for u, v in uv.astype(int):
                        cv2.circle(near, (u, v), margin, 1, -1)
                    ys, xs = np.nonzero(pr.skel[k] & (near > 0))
                    pr.cov.append(np.c_[xs[::3], ys[::3]].astype(float))
                r = least_squares(residuals, x, args=(pr, R, C, T, pivot), loss="soft_l1",
                                  f_scale=3.0, diff_step=1e-3, max_nfev=80)
                x = r.x
            res = residuals(x, pr, R, C, T, pivot)
            fits.append((np.median(np.abs(res)), r.cost, x))
        fits.sort(key=lambda t: t[1])
        med, cost, x = fits[0]
        results[pivot] = (med, cost, x)
        tag = "pivot" if pivot else "rigid"
        extra = f", upper loop turned {x[6]:+.1f} deg about the rivet axis" if pivot else ""
        print(f"{tag}: median residual {med:.2f} px, cost {cost:.0f}{extra}")
        np.save(f"{out}_{tag}.npy", x)
    np.save(f"{out}_centre.npy", cen)


if __name__ == "__main__":
    main()
