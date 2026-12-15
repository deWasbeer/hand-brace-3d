"""Find good print orientations for FDM (PLA/PETG) and resin (SLA/MSLA).

Tries ~600 build directions spread evenly over a sphere and scores each one:

FDM
  * support area: down-facing surface steeper than 45 deg from vertical (needs support)
  * vertical strip: share of the strip centreline running within 45 deg of vertical;
    there the layer lines go across the strip, the weak direction for a flexed part
  * contact: area touching the bed (more = better adhesion)
Resin
  * support area: down-facing surface past 30 deg (resin is less forgiving)
  * peak layer area: the largest cross-section in any one layer (suction / peel force)
  * height: number of layers (time)

Writes the best orientation for each as an STL standing on z = 0, plus preview
images with the faces that need support in red.

usage: python print_orientation.py <brace.stl> <curves.npz> <out_dir> [name_suffix]
"""
import sys, os
import numpy as np
import trimesh
from curve_fit import curves
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def fib_sphere(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5 ** 0.5) * i
    return np.c_[np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)]


def rot_to_z(u):
    return trimesh.geometry.align_vectors(u, [0, 0, 1])


def evaluate(mesh, vox_pts, centre_t, centre_len, u, pitch):
    M = rot_to_z(u)[:3, :3]
    N = mesh.face_normals @ M.T
    C = mesh.triangles_center @ M.T
    A = mesh.area_faces
    zmin = (mesh.vertices @ M.T)[:, 2].min()
    above = C[:, 2] > zmin + 0.4
    fdm_sup = A[(N[:, 2] < -np.cos(np.radians(45))) & above].sum()
    res_sup = A[(N[:, 2] < -np.cos(np.radians(60))) & above].sum()
    contact = A[(~above) & (N[:, 2] < -0.9)].sum()
    t = centre_t @ M.T
    vert = (centre_len * (np.abs(t[:, 2]) > np.cos(np.radians(45)))).sum() / centre_len.sum()
    z = (vox_pts @ M.T)[:, 2]
    counts = np.bincount(((z - z.min()) / pitch).astype(int))
    peak = counts.max() * pitch * pitch
    height = z.max() - z.min()
    return dict(fdm_support=fdm_sup, resin_support=res_sup, contact=contact,
                vertical=vert, peak_layer=peak, height=height)


def preview(mesh, u, title, out, overhang_deg):
    M = rot_to_z(u)
    m = mesh.copy(); m.apply_transform(M); m.apply_translation(-m.bounds[0])
    V, F, N = m.vertices, m.faces, m.face_normals
    need = (N[:, 2] < -np.cos(np.radians(overhang_deg))) & (m.triangles_center[:, 2] > 0.4)
    light = np.array([0.3, -0.5, 0.8]); light /= np.linalg.norm(light)
    s = 0.3 + 0.7 * np.abs(N @ light)
    col = np.clip(np.outer(s, [0.80, 0.83, 0.88]), 0, 1)
    col[need] = [0.86, 0.16, 0.12]
    fig = plt.figure(figsize=(12, 5.2), facecolor="white")
    for k, (el, az) in enumerate(((18, -60), (18, 30))):
        ax = fig.add_subplot(1, 2, k + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(V[F], facecolors=col, edgecolor="none"))
        lo, hi = m.bounds; c = (lo + hi) / 2; r = (hi - lo).max() / 2 + 4
        xx, yy = np.meshgrid([c[0] - r, c[0] + r], [c[1] - r, c[1] + r])
        ax.plot_surface(xx, yy, np.zeros_like(xx), color="#9fb6d6", alpha=0.35)
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(0, 2 * r)
        ax.set_box_aspect((1, 1, 1), zoom=1.25); ax.view_init(el, az); ax.axis("off")
    fig.suptitle(title + "   (red: needs support; blue: build plate)", fontsize=12)
    plt.subplots_adjust(left=0, right=1, bottom=0, top=0.92, wspace=0)
    fig.savefig(out, dpi=85)
    plt.close(fig)
    return m


def main():
    stl, npz, outd = sys.argv[1:4]
    sfx = sys.argv[4] if len(sys.argv) > 4 else ""
    os.makedirs(outd, exist_ok=True)
    full = trimesh.load(stl)
    mesh = full.simplify_quadric_decimation(face_count=40000)
    pitch = 0.4
    vox_pts = full.voxelized(pitch).fill().points
    # strip centrelines, moved into the STL's frame by matching point clouds
    z = np.load(npz)
    cs = curves(z["R"], z["C"])
    P = np.vstack(cs)
    reg, _, _ = trimesh.registration.icp(P, full.sample(20000), max_iterations=60,
                                         reflection=False, scale=False)
    cs = [trimesh.transform_points(c, reg) for c in cs]
    t = np.vstack([np.gradient(c, axis=0) for c in cs])
    seg = np.linalg.norm(t, axis=1); t = t / seg[:, None]

    U = fib_sphere(600)
    rows = [evaluate(mesh, vox_pts, t, seg, u, pitch) for u in U]
    F = np.array([[r[k] for k in ("fdm_support", "resin_support", "contact", "vertical", "peak_layer", "height")]
                  for r in rows])
    norm = lambda x: (x - x.min()) / (np.ptp(x) + 1e-9)
    # FDM: least support, least vertical strip, a little credit for bed contact
    s_fdm = norm(F[:, 0]) + 0.8 * norm(F[:, 3]) - 0.2 * norm(F[:, 2])
    # resin: least support, small peak layer area, mildly shorter
    s_res = norm(F[:, 1]) + 0.7 * norm(F[:, 4]) + 0.2 * norm(F[:, 5])
    ref = evaluate(mesh, vox_pts, t, seg, np.array([0, 0, 1.0]), pitch)   # as delivered (lower loop on bed)
    report = []
    for name, sc, deg in (("fdm", s_fdm, 45), ("resin", s_res, 30)):
        i = int(np.argmin(sc))
        u = U[i]
        r = rows[i]
        m = preview(full, u, f"{name.upper()}: best orientation", os.path.join(outd, f"orientation_{name}{sfx}.png"), deg)
        m.export(os.path.join(outd, f"brace{sfx}_oriented_{name}.stl"))
        report.append((name, u, r))
    if not sfx:
        preview(full, np.array([0, 0, 1.0]), "As delivered in brace.stl",
                os.path.join(outd, "orientation_as_delivered.png"), 45)
    fmt = lambda r: (f"FDM support {r['fdm_support']:.0f} mm2, resin support {r['resin_support']:.0f} mm2, "
                     f"bed contact {r['contact']:.0f} mm2, vertical strip {100 * r['vertical']:.0f}%, "
                     f"peak layer {r['peak_layer']:.0f} mm2, height {r['height']:.0f} mm")
    print("as delivered :", fmt(ref))
    for name, u, r in report:
        tilt = np.degrees(np.arccos(np.clip(u @ [0, 0, 1], -1, 1)))
        print(f"best {name:5s}: up={np.round(u, 2)} (tilted {tilt:.0f} deg from as-delivered) ->", fmt(r))


if __name__ == "__main__":
    main()
