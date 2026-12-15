"""General technical drawing of the brace (A3, PDF + PNG).

Front, top and side views in the table frame (tools/table_frame.py), an
isometric view, a strip cross-section, a rivet-joint detail and a table of key
dimensions. Every number is measured from the model; the strips are free-form,
so the dimensions are reference dimensions (about +/-1 mm), and the STL and the
centreline file are the actual definition of the shape.

usage: python drawing.py <curves.npz> <brace_local.stl> <out.pdf> [--width 5.5] [--thick 1.6]
"""
import sys
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import FancyBboxPatch, Rectangle
from scipy.spatial import cKDTree
from curve_fit import curves
from table_frame import table_transform

GREY = (0.82, 0.84, 0.88)
DIM = "#1a4f9c"


def arg(name, default):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def view(ax, V, F, N, i, j, light, title):
    """Orthographic view: axis i horizontal, axis j vertical. Filled, shaded triangles."""
    k = 3 - i - j
    sgn = 1 if (i, j) in ((0, 2), (1, 2)) else -1                # draw far faces first
    depth = V[F].mean(1)[:, k]
    order = np.argsort(depth * (-1 if (i, j) == (0, 2) else 1))
    s = 0.35 + 0.65 * np.abs(N @ light)
    cols = np.clip(np.outer(s, GREY), 0, 1)
    pc = PolyCollection(V[F[order]][:, :, [i, j]], facecolors=cols[order], edgecolors="none")
    ax.add_collection(pc)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=11, fontweight="bold", loc="left")
    ax.axis("off")


def dim(ax, p, q, off, text, horizontal=True, fs=9):
    """Dimension line between p and q (2D), offset perpendicular by off."""
    p, q = np.array(p, float), np.array(q, float)
    if horizontal:
        a, b = np.array([p[0], p[1] + off]), np.array([q[0], p[1] + off])
        for src, dst in ((p, a), (q, b)):
            ax.plot([src[0], dst[0]], [src[1], dst[1] + np.sign(off) * 1.5], color=DIM, lw=0.5)
        mid, rot = (a + b) / 2 + [0, 1.2 * np.sign(off) or 1.2], 0
    else:
        a, b = np.array([p[0] + off, p[1]]), np.array([p[0] + off, q[1]])
        for src, dst in ((p, a), (q, b)):
            ax.plot([src[0], dst[0] + np.sign(off) * 1.5], [src[1], dst[1]], color=DIM, lw=0.5)
        mid, rot = (a + b) / 2 + [1.4 * np.sign(off) or 1.4, 0], 90
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="<|-|>", color=DIM, lw=0.7,
                                                     shrinkA=0, shrinkB=0, mutation_scale=7))
    ax.text(*mid, text, color=DIM, fontsize=fs, rotation=rot, ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=0.6))


def centre_mark(ax, x, y, r=3.5):
    ax.plot([x - r, x + r], [y, y], color="k", lw=0.5)
    ax.plot([x, x], [y - r, y + r], color="k", lw=0.5)


def main():
    npz, stl, out = sys.argv[1:4]
    W, T = arg("--width", 5.5), arg("--thick", 1.6)
    z = np.load(npz)
    R, C, Tl = z["R"], z["C"], z["T"]
    mesh = trimesh.load(stl)
    M = table_transform(mesh, R)
    mesh.apply_transform(M)
    Rt = trimesh.transform_points(R, M)
    cs = [trimesh.transform_points(c, M) for c in curves(R, C, Tl)]
    small = mesh.simplify_quadric_decimation(face_count=30000)
    V, F, N = small.vertices, small.faces, small.face_normals

    # ---- measurements -------------------------------------------------------
    lo, hi = mesh.bounds
    L, Wd, H = hi - lo
    owner = cKDTree(np.vstack(cs)).query(mesh.vertices)[1]
    sizes = np.cumsum([0] + [len(c) for c in cs])
    arc_of = np.searchsorted(sizes, owner, side="right") - 1
    lower = mesh.vertices[np.isin(arc_of, [1, 2, 3, 4])]           # front + middle strips + tails
    upper = mesh.vertices[np.isin(arc_of, [0, 1])]                 # top + middle strips
    rivet_d3 = np.linalg.norm(Rt[1] - Rt[0])
    tails = [np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in cs[3:]]
    lowL, lowW = np.ptp(lower[:, 0]), np.ptp(lower[:, 1])
    upL, upTop = np.ptp(upper[:, 0]), upper[:, 2].max()
    overhang_R = upper[:, 0].max() - Rt[1, 0]
    overhang_L = Rt[0, 0] - upper[:, 0].min()
    lengths = [np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in cs[:3]]

    # ---- sheet ----------------------------------------------------------------
    fig = plt.figure(figsize=(16.54, 11.69))                       # A3 landscape
    fig.patch.set_facecolor("white")
    fig.add_artist(Rectangle((0.01, 0.01), 0.98, 0.98, transform=fig.transFigure, fill=False, lw=1.2))
    light = np.array([0.3, -0.5, 0.8]); light /= np.linalg.norm(light)

    pad = 14
    # FRONT (x right, z up), looking along +y
    axF = fig.add_axes([0.04, 0.50, 0.44, 0.40])
    view(axF, V, F, N, 0, 2, np.array([0.2, -0.9, 0.4]), "FRONT VIEW")
    axF.set_xlim(lo[0] - pad, hi[0] + pad); axF.set_ylim(lo[2] - pad, hi[2] + pad)
    axF.plot([lo[0] - 6, hi[0] + 6], [0, 0], color="k", lw=0.8)
    axF.text(hi[0] + 6, -1.5, "table", fontsize=7, ha="right", va="top")
    for r in Rt:
        centre_mark(axF, r[0], r[2])
    dim(axF, (lo[0], lo[2]), (hi[0], lo[2]), -8, f"{L:.0f}")
    dim(axF, (Rt[0, 0], Rt[0, 2]), (Rt[1, 0], Rt[1, 2]), -(Rt[0, 2] - lo[2]) - 4.5,
        f"{Rt[1, 0] - Rt[0, 0]:.1f} (rivet ⇿ rivet, in X)", fs=8)
    dim(axF, (hi[0], 0), (hi[0], hi[2]), 7, f"{H:.0f}", horizontal=False)
    for r, side in zip(Rt, (-1, 1)):
        x = lo[0] if side < 0 else hi[0]
        dim(axF, (r[0], 0), (r[0], r[2]), (x - r[0]) + side * (3 if side < 0 else 14), f"{r[2]:.0f}",
            horizontal=False, fs=8)

    # TOP (x right, y up), looking down
    axT = fig.add_axes([0.04, 0.08, 0.44, 0.40])
    view(axT, V, F, N, 0, 1, np.array([0.2, 0.2, 0.95]), "TOP VIEW")
    axT.set_xlim(lo[0] - pad, hi[0] + pad); axT.set_ylim(lo[1] - pad, hi[1] + pad)
    for r in Rt:
        centre_mark(axT, r[0], r[1])
    dim(axT, (lo[0], lo[1]), (hi[0], lo[1]), -8, f"{L:.0f}")
    dim(axT, (hi[0], lo[1]), (hi[0], hi[1]), 7, f"{Wd:.0f}", horizontal=False)
    dim(axT, (lower[:, 0].min(), hi[1]), (lower[:, 0].max(), hi[1]), 6,
        f"lower loop {lowL:.0f}", fs=8)
    dim(axT, (lo[0], lower[:, 1].min()), (lo[0], lower[:, 1].max()), -7,
        f"lower loop {lowW:.0f}", horizontal=False, fs=8)

    # SIDE (y right, z up), looking along -x (from the right)
    axS = fig.add_axes([0.50, 0.50, 0.22, 0.40])
    view(axS, V, F, N, 1, 2, np.array([0.9, 0.2, 0.4]), "SIDE VIEW (from right)")
    axS.set_xlim(lo[1] - pad, hi[1] + pad); axS.set_ylim(lo[2] - pad, hi[2] + pad)
    axS.plot([lo[1] - 6, hi[1] + 6], [0, 0], color="k", lw=0.8)
    dim(axS, (lo[1], lo[2]), (hi[1], lo[2]), -8, f"{Wd:.0f}")
    dim(axS, (hi[1], 0), (hi[1], hi[2]), 7, f"{H:.0f}", horizontal=False)

    # ISOMETRIC
    axI = fig.add_axes([0.73, 0.58, 0.25, 0.33], projection="3d")
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    s = 0.3 + 0.7 * np.abs(N @ light)
    axI.add_collection3d(Poly3DCollection(V[F], facecolors=np.clip(np.outer(s, GREY), 0, 1), edgecolor="none"))
    c = (lo + hi) / 2; r = (hi - lo).max() / 2
    axI.set_xlim(c[0] - r, c[0] + r); axI.set_ylim(c[1] - r, c[1] + r); axI.set_zlim(c[2] - r, c[2] + r)
    axI.set_box_aspect((1, 1, 1), zoom=1.3); axI.view_init(24, -58); axI.axis("off")
    axI.set_title("ISOMETRIC", fontsize=11, fontweight="bold", loc="left")

    # SECTION A-A (strip) and JOINT detail
    axA = fig.add_axes([0.50, 0.30, 0.10, 0.17])
    axA.add_patch(FancyBboxPatch((-W / 2 + 0.45, -T / 2 + 0.45), W - 0.9, T - 0.9,
                                 boxstyle="round,pad=0.45", fc=GREY, ec="k", lw=0.8, hatch="////"))
    dim(axA, (-W / 2, -T / 2), (W / 2, -T / 2), -1.6, f"{W:.1f}", fs=8)
    dim(axA, (W / 2, -T / 2), (W / 2, T / 2), 1.4, f"{T:.1f}", horizontal=False, fs=8)
    axA.set_xlim(-W / 2 - 1.5, W / 2 + 3.5); axA.set_ylim(-T / 2 - 3.5, T / 2 + 2.5)
    axA.set_aspect("equal"); axA.axis("off")
    axA.set_title("SECTION A-A (5:1)", fontsize=9, fontweight="bold", loc="left")
    axA.text(-W / 2 - 1.4, T / 2 + 1.4, "strip, edges R0.45", fontsize=7)

    axJ = fig.add_axes([0.615, 0.30, 0.11, 0.17])
    for k, y0 in enumerate((-T, 0)):
        axJ.add_patch(Rectangle((-7, y0), 14, T, fc=GREY, ec="k", lw=0.8, hatch="////" if k else "\\\\\\\\"))
    from matplotlib.patches import Ellipse
    for sgn in (-1, 1):
        axJ.add_patch(Ellipse((0, sgn * T), 4.0, 1.0, fc="#b9bec8", ec="k", lw=0.8))
    axJ.add_patch(Rectangle((-1, -T), 2, 2 * T, fc="#b9bec8", ec="k", lw=0.6))
    dim(axJ, (-2, T + 0.5), (2, T + 0.5), 1.2, "Ø4.0 head", fs=7)
    dim(axJ, (7, -T - 0.5), (7, T + 0.5), 1.6, f"{2 * T + 1.0:.1f}", horizontal=False, fs=7)
    axJ.set_xlim(-8, 11); axJ.set_ylim(-T - 4, T + 4.5)
    axJ.set_aspect("equal"); axJ.axis("off")
    axJ.set_title("RIVET JOINT (3:1)", fontsize=9, fontweight="bold", loc="left")
    axJ.text(-8, -T - 3.8, "2 strip layers, heads 0.5 proud", fontsize=7)

    # ---- dimension table ----------------------------------------------------------
    rows = [
        ("Overall size L × W × H", f"{L:.0f} × {Wd:.0f} × {H:.0f} mm"),
        ("Rivet centre to rivet centre (3D)", f"{rivet_d3:.1f} mm"),
        ("Rivet heights above table (left / right)", f"{Rt[0, 2]:.0f} / {Rt[1, 2]:.0f} mm"),
        ("Lower loop, outside (plan) L × W", f"{lowL:.0f} × {lowW:.0f} mm"),
        ("Upper loop: length / top above table", f"{upL:.0f} / {upTop:.0f} mm"),
        ("Upper loop past rivets (left / right)", f"{overhang_L:.0f} / {overhang_R:.0f} mm"),
        ("Strip lengths: top / middle / front", " / ".join(f"{x:.0f}" for x in lengths) + " mm"),
        ("Tails past rivets (left / right)", f"{tails[0]:.0f} / {tails[1]:.0f} mm"),
        ("Strip section W × T", f"{W:.1f} × {T:.1f} mm (T estimated)"),
        ("Rivet joint (over Ø4 heads)", f"{2 * T + 1.0:.1f} nominal, 4.4–4.8 with blend"),
    ]
    axD = fig.add_axes([0.50, 0.075, 0.475, 0.20]); axD.axis("off")
    axD.set_title("KEY DIMENSIONS (reference, ±1 mm)", fontsize=11, fontweight="bold", loc="left")
    tb = axD.table(cellText=[[a, b] for a, b in rows], colWidths=[0.52, 0.48], loc="upper left",
                   cellLoc="left")
    tb.auto_set_font_size(False); tb.set_fontsize(9); tb.scale(1, 1.35)

    # ---- notes and title block -------------------------------------------------------
    import textwrap
    items = ["All dimensions in mm. The strips are hand-bent free-form curves, so dimensions are "
             "reference values (±1 mm). The shape itself is defined by output/brace.stl and the "
             "centrelines in output/brace_v3_curves.npz.",
             "Table frame: the brace standing as filmed; X runs from the left rivet towards the right rivet.",
             "Measured from video (camera tracking + curve fitting); scale from the tape measure (±1 %).",
             "Strip thickness 1.6 is estimated (below video resolution): check with calipers."]
    notes = "NOTES\n" + "\n".join(textwrap.fill(t, 58, initial_indent=f"{k + 1}. ", subsequent_indent="   ")
                                   for k, t in enumerate(items))
    fig.text(0.735, 0.545, notes, fontsize=7.0, va="top", family="monospace")
    tbx = fig.add_axes([0.735, 0.295, 0.245, 0.09]); tbx.axis("off")
    tbx.add_patch(Rectangle((0, 0), 1, 1, fill=False, lw=1, transform=tbx.transAxes))
    tbx.text(0.03, 0.78, "HAND BRACE: two riveted silver loops", fontsize=10, fontweight="bold", transform=tbx.transAxes)
    tbx.text(0.03, 0.52, "General arrangement, key dimensions", fontsize=8.5, transform=tbx.transAxes)
    tbx.text(0.03, 0.27, "Units: mm   Sheet: A3   Views: not to a common scale", fontsize=8, transform=tbx.transAxes)
    tbx.text(0.03, 0.06, "Source: hand-brace-3d (v4.1)", fontsize=8, transform=tbx.transAxes)

    fig.savefig(out, dpi=150)
    fig.savefig(out.replace(".pdf", ".png"), dpi=110)
    for a, b in rows:
        print(f"{a:45s} {b}")


if __name__ == "__main__":
    main()
