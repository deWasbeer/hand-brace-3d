"""Parametric model of the two-loop hand brace -> STL.

Shape: dimensions fitted to COLMAP + silhouette-carving scans of the videos
(tools/sfm.sh, carve.py, fit_model.py); two videos agree within ~1-5 mm.
  * Two rivets sit RIVET_DISTANCE apart along the X axis.
  * Loop A lies flat (in the XY plane) and is made of two arcs between the
    rivets: arc 1 bulges to +Y (the kidney-shaped side), arc 2 to -Y.
  * Loop B is arc 2 plus arc 3, which rises out of plane at LOOP_B_ANGLE
    (measured from arc 2's direction, 90 = straight up).
  * The strip is a flat band, like a bracelet: STRIP_WIDTH runs across the
    loop plane and STRIP_THICKNESS is the metal thickness.

Every dimension is a centreline dimension in mm. Change the numbers, re-run:
    python3 brace_model.py out.stl
or override on the command line, e.g.
    python3 brace_model.py out.stl LOOP_B_HEIGHT=45 STRIP_THICKNESS=2.4
"""
import sys
import numpy as np
import trimesh

P = dict(
    RIVET_DISTANCE=87.0,   # centre-to-centre distance between the two rivets
    ARC1_BULGE=30.5,       # how far loop A's free (kidney) side bows out from the rivet axis
    ARC2_BULGE=3.5,        # loop A's other side, under loop B: nearly straight
    LOOP_B_HEIGHT=39.0,    # how far loop B's arch rises from the rivet axis
    LOOP_B_ANGLE=91.0,     # tilt of loop B's arch, degrees (90 = vertical)
    STRIP_WIDTH=6.5,       # band width
    STRIP_THICKNESS=2.0,   # band thickness (original metal ~1.5; thicker prints stiffer)
    HUB_DIAMETER=9.0,      # solid disc printed where the rivets are
    ROUNDNESS=0.5,         # shape of loop A's ends: 0.5 = round oval ends, 1.0 = pointed
    LOOP_B_ROUNDNESS=0.35, # loop B's arch: lower = steeper sides and flatter top
    SEGMENTS=160,          # smoothness of each arc
)

# Normalised side profiles (sine series, zero at both rivets, peak = 1).
# The scans show loop A's free side as a smooth, fairly flat-topped curve; the
# small dents of the hand-bent original are not modelled.
# (Kidney profile fitted to one photo, kept for reference:
#  [1.045, -0.110, 0.148, -0.009, 0.095])
ARC1_PROFILE = [1.0, 0.0, 0.15]
ARC2_PROFILE = [1.0, 0.0, 0.12]  # this edge is hidden under loop B in the photos: kept simple
ARC3_PROFILE = [1.0]             # plain smooth oval


def profile(coefs, u, roundness):
    """Sine-series shape, re-shaped so the ends meet the rivets as a rounded oval."""
    def raw(u):
        k = np.arange(1, len(coefs) + 1)
        s1 = np.sin(np.pi * u)
        series = np.sin(np.pi * np.outer(u, k)) @ np.asarray(coefs)
        mod = np.where(s1 > 1e-9, series / np.maximum(s1, 1e-9), sum(c * k_ for c, k_ in zip(coefs, k)))
        return np.clip(s1, 0, None) ** roundness * mod
    return raw(u) / raw(np.linspace(0, 1, 801)).max()


def arc_centerline(coefs, bulge, direction, L, n, roundness):
    # cosine spacing puts more points near the rivets, where the oval turns fastest
    u = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n))
    d = np.asarray(direction, float)
    return np.outer(u * L, [1, 0, 0]) + np.outer(profile(coefs, u, roundness) * bulge, d)


def sweep_band(pts, band_dir, width, thick):
    """Closed rectangular-section solid along a polyline. band_dir: the width axis."""
    t = np.gradient(pts, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    b = np.asarray(band_dir, float)
    if b.ndim == 1:
        b = np.tile(b, (len(pts), 1))                 # one direction for the whole strip, or one per point
    b = b - np.sum(t * b, axis=1)[:, None] * t        # keep exactly perpendicular to tangent
    b /= np.linalg.norm(b, axis=1)[:, None]
    th = np.cross(t, b)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    V = np.concatenate([pts + cw * b * width / 2 + ct * th * thick / 2 for cw, ct in corners])
    n = len(pts)
    F = []
    for i in range(n - 1):
        for c in range(4):
            a, bb = c * n + i, ((c + 1) % 4) * n + i
            F += [[a, bb, bb + 1], [a, bb + 1, a + 1]]
    F += [[0, 2 * n, n], [0, 3 * n, 2 * n]]                                # start cap
    e = n - 1
    F += [[e, n + e, 2 * n + e], [e, 2 * n + e, 3 * n + e]]                 # end cap
    m = trimesh.Trimesh(V, np.array(F), process=True)
    m.fix_normals()
    return m


def build(p=P, on_bed=True):
    L, n, r = p["RIVET_DISTANCE"], int(p["SEGMENTS"]), p["ROUNDNESS"]
    a = np.radians(p["LOOP_B_ANGLE"])
    up = [0, -np.cos(a), np.sin(a)]                     # loop B's upper arc direction
    w, th = p["STRIP_WIDTH"], p["STRIP_THICKNESS"]
    parts = [
        sweep_band(arc_centerline(ARC1_PROFILE, p["ARC1_BULGE"], [0, 1, 0], L, n, r), [0, 0, 1], w, th),
        sweep_band(arc_centerline(ARC2_PROFILE, p["ARC2_BULGE"], [0, -1, 0], L, n, r), [0, 0, 1], w, th),
        sweep_band(arc_centerline(ARC3_PROFILE, p["LOOP_B_HEIGHT"], up, L, n, p["LOOP_B_ROUNDNESS"]),
                   np.cross([1, 0, 0], up), w, th),
    ]
    for x in (0.0, L):
        hub = trimesh.creation.cylinder(radius=p["HUB_DIAMETER"] / 2, height=w, sections=48)
        hub.apply_translation([x, 0, 0])
        parts.append(hub)
    m = trimesh.boolean.union(parts, engine="manifold")
    if on_bed:
        m.apply_translation(-m.bounds[0])               # sit on the build plate at the origin
    else:
        m.apply_translation([-L / 2, 0, 0])             # rivet axis centred at the origin (fitting frame)
    return m


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "brace.stl"
    p = dict(P)
    for kv in sys.argv[2:]:
        k, v = kv.split("=")
        p[k] = float(v)
    m = build(p)
    m.export(out)
    print(f"{out}: watertight={m.is_watertight} size(mm)={np.round(m.extents, 1)} "
          f"volume={m.volume / 1000:.1f} cm3")
