"""Build the brace as one smooth solid with filleted joints (signed distance fields).

Every strip is a band of rounded-rectangle cross-section (WIDTH x THICK) swept
along its fitted centreline; free tail ends get a rounded half-disc end; each
rivet is a shank with two domed heads. The pieces are joined with a *smooth*
union (fillet radius ~BLEND), so where strips meet at the rivets the joint flows
instead of stepping. The surface is extracted with marching cubes.

usage: python smooth_brace.py <curves.npz> <out.stl> [--width 5.5] [--thick 1.6]
       [--blend 1.5] [--voxel 0.25] [--loopB-angle 0] [--local out_local.stl]

--loopB-angle rotates the upper loop's top strip about the rivet axis (degrees),
for trying a more open or closed upper loop.
"""
import sys
import numpy as np
import trimesh
from scipy.spatial import cKDTree
from skimage import measure
from curve_fit import curves
import freeform_brace as FB


def arg(name, default):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def densify(P, step=0.2):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.arange(0, s[-1], step)
    return np.array([np.interp(t, s, P[:, i]) for i in range(3)]).T


def round_rect(u, v, hw, ht, r):
    """2D signed distance to a rectangle (half sizes hw, ht) with corner radius r."""
    qx = np.abs(u) - (hw - r)
    qy = np.abs(v) - (ht - r)
    return (np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def strip_sdf(X, P, ref, W, T, round_end=False):
    P = densify(P)
    t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    B = FB.twist_free_band(P, ref)
    Th = np.cross(t, B)
    tree = cKDTree(P)
    dist, idx = tree.query(X, distance_upper_bound=W)
    out = np.full(len(X), 10.0)
    ok = np.isfinite(dist)
    i = idx[ok]
    D = X[ok] - P[i]
    u, v, s = (D * B[i]).sum(1), (D * Th[i]).sum(1), (D * t[i]).sum(1)
    d = round_rect(u, v, W / 2, T / 2, min(0.45, T / 2 - 0.05))
    # beyond the strip ends: cut flat (ends sit inside rivets) or round them in the band plane
    for end, sgn in ((0, -1), (len(P) - 1, 1)):
        at_end = (i == end) & (sgn * s > 0)
        if not at_end.any():
            continue
        if round_end and end == len(P) - 1:
            # half-disc end: distance in the band plane to a disc of radius W/2, thickness T
            rr = np.hypot(u[at_end], s[at_end]) - W / 2
            d[at_end] = np.maximum(rr, np.abs(v[at_end]) - T / 2)
        else:
            d[at_end] = np.maximum(d[at_end], sgn * s[at_end])
    out[ok] = d
    return out


def rivet_sdf(X, c, axis, stack, D):
    axis = axis / np.linalg.norm(axis)
    Y = X - c
    h = Y @ axis
    rad = np.linalg.norm(Y - np.outer(h, axis), axis=1)
    shank = np.maximum(rad - (D / 2 - 0.6), np.abs(h) - (stack / 2 + 0.5))
    out = shank
    for side in (-1, 1):
        hz = h - side * stack / 2
        # flattened dome: ellipsoid radii (D/2, D/2, 0.45*D/2), approximate SDF
        a, cz = D / 2, 0.45 * D / 2
        k0 = np.sqrt((rad / a) ** 2 + (hz / cz) ** 2)
        out = np.minimum(out, (k0 - 1) * min(a, cz))
    return out


def build(z, W, T, blend, vox, loopB_angle=0.0):
    R, C = z["R"], z["C"].copy()
    Tl = z["T"] if "T" in z else None
    if loopB_angle:
        from scipy.spatial.transform import Rotation
        ax = (R[1] - R[0]) / np.linalg.norm(R[1] - R[0])
        C[0] = Rotation.from_rotvec(np.radians(loopB_angle) * ax).apply(C[0] - R[0]) + R[0]
    cs = curves(R, C, Tl)
    nA = FB.plane_normal(np.vstack([cs[2], cs[1]]))
    nB = FB.plane_normal(np.vstack([cs[0], cs[1]]))
    allP = np.vstack(cs)
    lo, hi = allP.min(0) - W - 4, allP.max(0) + W + 4
    g = [np.arange(lo[i], hi[i], vox) for i in range(3)]
    X = np.stack(np.meshgrid(*g, indexing="ij"), -1).reshape(-1, 3)
    near = np.isfinite(cKDTree(np.vstack([densify(c) for c in cs] + [R])).query(
        X, distance_upper_bound=W + 2.5)[0])
    Xn = X[near]
    parts = [strip_sdf(Xn, cs[0], nB, W, T), strip_sdf(Xn, cs[1], nA, W, T), strip_sdf(Xn, cs[2], nA, W, T)]
    if Tl is not None:
        parts += [strip_sdf(Xn, tail, nA, W, T, round_end=True) for tail in cs[3:]]
    for i, r in enumerate(R):
        a = cs[2]
        tt = (a[1] - a[0]) if i == 0 else (a[-1] - a[-2])
        tt = tt / np.linalg.norm(tt)
        b = nA - (nA @ tt) * tt
        parts.append(rivet_sdf(Xn, r, np.cross(tt, b / np.linalg.norm(b)), 3 * T, 5.5))
    d = parts[0]
    for p in parts[1:]:
        d = smin(d, p, blend)
    F = np.full(len(X), 10.0)
    F[near] = d
    F = F.reshape([len(a) for a in g])
    Fp = np.pad(F, 1, constant_values=10.0)
    # Where two surfaces just touch, marching cubes can leave edges shared by more than
    # two faces. Nudging the iso level by a hundredth of a mm separates them.
    for level in (0.0, -0.02, 0.02, -0.05, 0.05):
        verts, faces, _, _ = measure.marching_cubes(Fp, level)
        m = trimesh.Trimesh((verts - 1) * vox + lo, faces)
        bodies = m.split(only_watertight=False)
        big = max(bodies, key=lambda b: abs(b.volume))
        m = big                                         # drop loose specks
        if m.is_watertight:
            break
    m.fix_normals()
    return m, nA, cs


if __name__ == "__main__":
    z = np.load(sys.argv[1])
    W, T = arg("--width", 5.5), arg("--thick", 1.6)
    m, nA, cs = build(z, W, T, arg("--blend", 1.5), arg("--voxel", 0.25), arg("--loopB-angle", 0.0))
    if "--local" in sys.argv:
        m.export(sys.argv[sys.argv.index("--local") + 1])
    b = FB.to_bed(m, nA, cs)
    b.export(sys.argv[2])
    print(f"{sys.argv[2]}: watertight={b.is_watertight} faces={len(b.faces)} "
          f"size(mm)={np.round(b.extents, 1)} strip {W}x{T} mm")
