"""Turn fitted strip centrelines (curve_fit.py) into a printable solid.

usage: python freeform_brace.py <curves.npz> <out.stl> [--local out_local.stl]

Arcs: 0 = upper loop's top strip, 1 = middle (wavy) strip, 2 = lower loop's
front strip. Loop A (lower) = arcs 2 + 1, loop B (upper) = arcs 0 + 1. The band
is swept like a bracelet: its 6.5 mm width runs along the loop's normal.
The printable STL is turned so loop A lies flat on the bed.
"""
import sys
import numpy as np
import trimesh
from curve_fit import curves
from brace_model import sweep_band

WIDTH, THICK, RIVET_D = 6.5, 2.0, 5.5


def plane_normal(P):
    c = P.mean(0)
    return np.linalg.svd(P - c)[2][2]


def unit(v):
    return v / np.linalg.norm(v)


def rivet(pos, axis, stack):
    """Rivet: shank through the strip stack plus a domed head on each side."""
    axis = unit(axis)
    shank = trimesh.creation.cylinder(radius=RIVET_D / 2 - 0.6, height=stack + 1.0, sections=40)
    parts = [shank]
    for side in (-1, 1):
        head = trimesh.creation.icosphere(subdivisions=3, radius=RIVET_D / 2)
        head.apply_scale([1, 1, 0.45])                      # flattened dome
        head.apply_translation([0, 0, side * stack / 2])
        parts.append(head)
    r = trimesh.boolean.union(parts, engine="manifold")
    r.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], axis))
    r.apply_translation(pos)
    return r


def rounded_end(p, tangent, band_dir):
    """Half-disc cap so a free strip end is rounded instead of square."""
    th = unit(np.cross(tangent, band_dir))
    cap = trimesh.creation.cylinder(radius=WIDTH / 2, height=THICK, sections=40)
    cap.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], th))
    cap.apply_translation(p)
    return cap


def twist_free_band(pts, ref):
    """Band direction along a strip without sudden flips: start from the loop
    normal at the strip's middle and carry it along by parallel transport."""
    t = np.gradient(pts, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    n = len(pts)
    B = np.zeros_like(pts)
    mid = n // 2
    B[mid] = unit(ref - (ref @ t[mid]) * t[mid])
    for rng in (range(mid + 1, n), range(mid - 1, -1, -1)):
        prev = mid
        for i in rng:
            b = B[prev] - (B[prev] @ t[i]) * t[i]       # transport: drop the component along the new tangent
            B[i] = unit(b)
            prev = i
    return B


def build(R, C, T=None):
    cs = curves(R, C, T)
    nA = plane_normal(np.vstack([cs[2], cs[1]]))
    nB = plane_normal(np.vstack([cs[0], cs[1]]))
    parts = []
    for arc, ref in ((cs[0], nB), (cs[1], nA), (cs[2], nA)):
        B = twist_free_band(arc, ref)
        parts.append(sweep_band(arc, B, WIDTH, THICK))
        # round the strip ends at the rivets so no square corners stick out
        parts.append(rounded_end(arc[0], arc[1] - arc[0], B[0]))
        parts.append(rounded_end(arc[-1], arc[-1] - arc[-2], B[-1]))
    if T is not None:
        for tail in cs[3:]:
            B = twist_free_band(tail, nA)
            parts.append(sweep_band(tail, B, WIDTH, THICK))
            parts.append(rounded_end(tail[-1], tail[-1] - tail[-2], B[-1]))
    for i, r in enumerate(R):
        # rivet axis = through the face of the front strip (arc 2) at this rivet
        a = cs[2]
        t = unit(a[1] - a[0]) if i == 0 else unit(a[-1] - a[-2])
        b = nA - (nA @ t) * t
        axis = np.cross(t, unit(b))
        parts.append(rivet(r, axis, stack=3 * THICK))
    m = trimesh.boolean.union(parts, engine="manifold")
    return m, nA, cs


def to_bed(m, nA, cs):
    """Rotate so loop A's normal is +Z (A flat on the bed), longest axis along X."""
    up = nA if (np.vstack(cs[0]).mean(0) - np.vstack(cs[2]).mean(0)) @ nA > 0 else -nA
    R1 = trimesh.geometry.align_vectors(up, [0, 0, 1])
    m = m.copy()
    m.apply_transform(R1)
    xy = m.vertices[:, :2] - m.vertices[:, :2].mean(0)
    ev = np.linalg.svd(xy, full_matrices=False)[2][0]
    ang = -np.arctan2(ev[1], ev[0])
    m.apply_transform(trimesh.transformations.rotation_matrix(ang, [0, 0, 1]))
    m.apply_translation(-m.bounds[0])
    return m


if __name__ == "__main__":
    z = np.load(sys.argv[1])
    m, nA, cs = build(z["R"], z["C"], z["T"] if "T" in z else None)
    if "--local" in sys.argv:
        m.export(sys.argv[sys.argv.index("--local") + 1])
    b = to_bed(m, nA, cs)
    b.export(sys.argv[2])
    print(f"{sys.argv[2]}: watertight={b.is_watertight} size(mm)={np.round(b.extents, 1)} "
          f"rivet distance={np.linalg.norm(z['R'][0] - z['R'][1]):.1f} mm")
