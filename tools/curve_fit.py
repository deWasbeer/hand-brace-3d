"""Free-form multi-view fit of the brace's strip centrelines.

Topology (read off the unpainted silver video, where the rivets are visible):
two rivets R1, R2, joined by three strips (arcs). Each arc is a Catmull-Rom
spline R1 -> c1..cK -> R2 with free 3D control points, so the shape can be as
wavy/twisted as the real hand-bent strip.

The curves are fitted to the brace silhouettes in every tracked frame:
  * every sampled curve point must project onto the brace mask
  * every brace pixel (mask skeleton) must be near some projected curve
  * a mild bending penalty keeps the splines from zig-zagging

usage: python curve_fit.py <video_dir> <a:b> <mm_per_unit> <init.npz> <out.npz> [frame_step]
Optional tails T (2xMx3): free strip ends that continue past each rivet
(tail i starts at rivet i). Without them the arcs fold back on themselves to
cover the real tails, which leaves fins at the joints.

init/out .npz hold R (2x3), C (3xKx3) and optionally T (2xMx3), in the
carve.py local mm frame.
"""
import sys
import numpy as np, cv2
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize
import carve as Cv
from overlay import local_frame

NS = 40  # samples per arc


def catmull(P, n=NS):
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        t = np.linspace(0, 1, n // (len(P) - 3) + 1, endpoint=(i == len(P) - 3))[:, None]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return np.vstack(out)


def curves(R, C, T=None):
    cs = [catmull(np.vstack([R[0], c, R[1]])) for c in C]
    if T is not None:
        cs += [catmull(np.vstack([R[i], T[i]]), n=12) for i in range(len(T))]
    return cs


def unpack(x, K, M=0):
    R = x[:6].reshape(2, 3)
    C = x[6:6 + 9 * K].reshape(3, K, 3)
    T = x[6 + 9 * K:].reshape(2, M, 3) if M else None
    return R, C, T


class Problem:
    def __init__(self, d, a, b, mm, step):
        cams, imgs, centre, e1, e2, n = local_frame(d, a, b, mm)
        self.cams, self.mm = cams, mm
        self.frame = (centre, e1, e2, n)
        self.imgs = imgs[::step]
        self.dt, self.skel = [], []
        for im in self.imgs:
            m = Cv.brace_mask(f"{d}/images/{im['name']}")
            self.dt.append(cv2.distanceTransform((1 - m).astype(np.uint8), cv2.DIST_L2, 5))
            self.skel.append(skeletonize(m > 0))

    def to_world(self, P):
        c, e1, e2, n = self.frame
        return c + (P[:, :1] * e1 + P[:, 1:2] * e2 + P[:, 2:3] * n) / self.mm

    def restrict(self, R, C, T=None, margin=25):
        """Keep only skeleton pixels near the current model (drops the tape, floor marks)."""
        pts = self.to_world(np.vstack(curves(R, C, T)))
        self.cov = []
        for k, im in enumerate(self.imgs):
            uv, z = Cv.project(self.cams[im["cam"]], im, pts)
            near = np.zeros_like(self.skel[k], np.uint8)
            for u, v in uv.astype(int):
                cv2.circle(near, (u, v), margin, 1, -1)
            ys, xs = np.nonzero(self.skel[k] & (near > 0))
            sel = np.arange(len(xs))[::3]
            self.cov.append(np.c_[xs[sel], ys[sel]].astype(float))

    def residuals(self, x, K, M=0, lam=0.6, lam_end=3.0, clip=20.0):
        R, C, T = unpack(x, K, M)
        cs = curves(R, C, T)
        P = self.to_world(np.vstack(cs))
        res = []
        for k, im in enumerate(self.imgs):
            uv, z = Cv.project(self.cams[im["cam"]], im, P)
            H, W = self.dt[k].shape
            u = np.clip(uv[:, 0], 0, W - 1).astype(int)
            v = np.clip(uv[:, 1], 0, H - 1).astype(int)
            inside = (uv[:, 0] >= 0) & (uv[:, 0] < W) & (uv[:, 1] >= 0) & (uv[:, 1] < H)
            on = np.where(inside, np.minimum(self.dt[k][v, u], clip), 0.0)
            res.append(on)
            if len(self.cov[k]):
                dcov = cKDTree(uv).query(self.cov[k])[0]
                res.append(0.7 * np.minimum(dcov, clip))
        for c in C:  # bending: second differences of the full control polygon (mm)
            Q = np.vstack([R[0], c, R[1]])
            dd = Q[:-2] - 2 * Q[1:-1] + Q[2:]
            w = np.full(len(dd), lam)
            w[0] = w[-1] = lam_end            # stiff next to the rivets: no folding back
            res.append((w[:, None] * dd).ravel())
        if M:
            for i in range(2):                # tails: smooth, and tangent to the strip they continue
                Q = np.vstack([R[i], T[i]])
                res.append(lam_end * (Q[:-2] - 2 * Q[1:-1] + Q[2:]).ravel())
        return np.concatenate(res)


def main():
    d, fr, mm, init, out = sys.argv[1:6]
    step = int(sys.argv[6]) if len(sys.argv) > 6 else 2
    a, b = map(int, fr.split(":"))
    z = np.load(init)
    R, C = z["R"], z["C"]
    T = z["T"] if "T" in z else None
    K = C.shape[1]
    M = T.shape[1] if T is not None else 0
    pr = Problem(d, a, b, float(mm), step)
    x = np.r_[R.ravel(), C.ravel()] if T is None else np.r_[R.ravel(), C.ravel(), T.ravel()]
    for it, margin in enumerate([35, 25, 18]):
        pr.restrict(*unpack(x, K, M), margin=margin)
        r = least_squares(pr.residuals, x, args=(K, M), loss="soft_l1", f_scale=3.0,
                          diff_step=1e-3, max_nfev=60, x_scale=1.0)
        x = r.x
        res = pr.residuals(x, K, M)
        print(f"round {it}: cost {r.cost:.0f}, median residual {np.median(np.abs(res)):.2f} px")
    R, C, T = unpack(x, K, M)
    if T is None:
        np.savez(out, R=R, C=C)
    else:
        np.savez(out, R=R, C=C, T=T)
        for i in range(2):
            L = np.linalg.norm(np.diff(np.vstack([R[i], T[i]]), axis=0), axis=1).sum()
            print(f"tail at rivet {i + 1}: {L:.1f} mm long")
    print("rivets (mm):", np.round(R, 1).tolist(), " distance", round(float(np.linalg.norm(R[0] - R[1])), 1))


if __name__ == "__main__":
    main()
