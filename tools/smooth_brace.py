"""Build the brace as one smooth solid with filleted joints (signed distance fields).

Every strip is a band of rounded-rectangle cross-section (WIDTH x THICK) swept
along its fitted centreline; free tail ends get a rounded half-disc end.

Rivet joints are built like real riveted strips: over the last ~14 mm before
each rivet the strips turn so their flat faces lie in one plane and stack in
two layers (the upper loop's strip on one side, the others on the other), with
a small rivet (4 mm head, 0.5 mm proud) through the faces. So a joint is about
two strips thick, not a lump.

The pieces are joined with a smooth union (fillet ~BLEND) and the surface is
extracted with marching cubes.

usage: python smooth_brace.py <curves.npz> <out.stl> [--width 5.5] [--thick 1.6]
       [--blend 0.8] [--voxel 0.25] [--loopB-angle 0] [--local out_local.stl]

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


JOINT_LEN = 14.0     # mm over which a strip turns flat into its rivet joint
RIVET_HEAD_D = 4.0   # rivet head diameter
RIVET_PROUD = 0.5    # how far each rivet head stands off the strip face


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def strip_frames(P, ref, joints):
    """Densified centreline and band directions for one strip.
    joints: {0 or -1: (axis, offset)} for strip ends that sit in a rivet joint.
    Near such an end the band turns flat into the joint plane (faces normal to the
    rivet axis) and the strip shifts by `offset` along the axis into its layer."""
    P = densify(P)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    B = FB.twist_free_band(P, ref)
    t = unit(np.gradient(P, axis=0))
    for end, (axis, off) in joints.items():
        dist = s if end == 0 else s[-1] - s
        x = np.clip(1 - dist / JOINT_LEN, 0, 1)
        w = x * x * (3 - 2 * x)                       # smoothstep: 1 at the rivet, 0 at 8 mm
        Bj = unit(np.cross(axis, t))                  # band width in the joint plane
        Bj *= np.sign(np.sum(Bj * B, axis=1))[:, None]
        B = unit((1 - w)[:, None] * B + w[:, None] * Bj)
        P = P + (w * off)[:, None] * axis
    t = unit(np.gradient(P, axis=0))
    B = unit(B - np.sum(B * t, axis=1)[:, None] * t)
    return P, B, t


def strip_sdf(X, P, B, t, W, T, round_end=False):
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


def rivet_sdf(X, c, axis, stack, D=RIVET_HEAD_D, proud=RIVET_PROUD):
    """Rivet through a stack of strips (stack = total thickness): a shank plus a
    low dome on each outer face, `proud` mm high."""
    axis = axis / np.linalg.norm(axis)
    Y = X - c
    h = Y @ axis
    rad = np.linalg.norm(Y - np.outer(h, axis), axis=1)
    shank = np.maximum(rad - D / 4, np.abs(h) - stack / 2)
    out = shank
    for side in (-1, 1):
        hz = h - side * stack / 2
        a, cz = D / 2, proud                          # dome: ellipsoid (D/2, D/2, proud)
        k0 = np.sqrt((rad / a) ** 2 + (hz / cz) ** 2)
        out = np.minimum(out, (k0 - 1) * min(a, cz))
    return out


def joint_axes(R, cs):
    """Rivet axis at each rivet: normal of the plane that best holds the directions
    in which the strips leave that rivet (real riveted strips lie face to face)."""
    axes = []
    for i, r in enumerate(R):
        dirs = []
        for k, c in enumerate(cs):
            if k < 3:
                d = (c[3] - c[0]) if i == 0 else (c[-4] - c[-1])
            elif k - 3 == i:
                d = c[3] - c[0]                        # tail i starts at rivet i
            else:
                continue
            dirs.append(d / np.linalg.norm(d))
        axes.append(np.linalg.svd(np.array(dirs))[2][2])
    return axes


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
    axes = joint_axes(R, cs)
    # two layers per joint: upper loop's strip (arc 0) on one side, the rest on the other
    layer = lambda k: +T / 2 if k == 0 else -T / 2
    parts = []
    for k, (arc, ref) in enumerate(((cs[0], nB), (cs[1], nA), (cs[2], nA))):
        P, B, t = strip_frames(arc, ref, {0: (axes[0], layer(k)), -1: (axes[1], layer(k))})
        parts.append(strip_sdf(Xn, P, B, t, W, T))
    if Tl is not None:
        for i, tail in enumerate(cs[3:]):
            P, B, t = strip_frames(tail, nA, {0: (axes[i], layer(1))})
            parts.append(strip_sdf(Xn, P, B, t, W, T, round_end=True))
    for i, r in enumerate(R):
        parts.append(rivet_sdf(Xn, r, axes[i], 2 * T))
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
    m, nA, cs = build(z, W, T, arg("--blend", 0.8), arg("--voxel", 0.25), arg("--loopB-angle", 0.0))
    if "--local" in sys.argv:
        m.export(sys.argv[sys.argv.index("--local") + 1])
    b = FB.to_bed(m, nA, cs)
    b.export(sys.argv[2])
    print(f"{sys.argv[2]}: watertight={b.is_watertight} faces={len(b.faces)} "
          f"size(mm)={np.round(b.extents, 1)} strip {W}x{T} mm")
