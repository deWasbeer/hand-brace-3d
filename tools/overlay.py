"""Project a brace model onto real video frames using the COLMAP camera poses.

usage: python overlay.py <video_dir> <frames a:b> <mm_per_unit> <model.stl> <pose.npy> <out.jpg> [frame indices...]

pose.npy: rotvec(3) + translation(3) placing the model (rivet axis centred at
the origin, as brace_model builds it before it is moved onto the bed) in the
carve.py local mm frame of that video segment. Draws the model's outline in red.
"""
import sys
import numpy as np, cv2, trimesh
from scipy.spatial.transform import Rotation
import carve as C


def local_frame(d, a, b, mm):
    """Rebuild carve.py's local frame (centre, e1, e2, n) for frames a:b."""
    cams, imgs, pts = C.read_model(d)
    n, c0 = C.ground_plane(pts)
    imgs = sorted(imgs, key=lambda i: i["name"])[a:b]
    cc = np.array([-im["R"].T @ im["t"] for im in imgs])
    if ((cc - c0) @ n).mean() < 0:
        n = -n
    A, bb = np.zeros((3, 3)), np.zeros(3)
    for im in imgs:
        m = C.brace_mask(f"{d}/images/{im['name']}")
        k, lab, st, cen = cv2.connectedComponentsWithStats(m)
        H, W = m.shape
        cand = [i for i in range(1, k) if st[i, 0] > 2 and st[i, 1] > 2 and
                st[i, 0] + st[i, 2] < W - 2 and st[i, 1] + st[i, 3] < H - 2 and st[i, 4] > 300]
        if not cand:
            continue
        i = max(cand, key=lambda i: st[i, 4])
        f, cx, cy = cams[im["cam"]][3][:3]
        dirw = im["R"].T @ np.array([(cen[i][0] - cx) / f, (cen[i][1] - cy) / f, 1.0])
        dirw /= np.linalg.norm(dirw)
        o = -im["R"].T @ im["t"]
        Pp = np.eye(3) - np.outer(dirw, dirw)
        A += Pp
        bb += Pp @ o
    centre = np.linalg.solve(A, bb)
    centre = centre - ((centre - c0) @ n) * n
    e1 = np.cross(n, [1, 0, 0]); e1 /= np.linalg.norm(e1)
    e2 = np.cross(n, e1)
    return cams, imgs, centre, e1, e2, n


def rasterize(mesh, project_fn, shape, n=250000):
    """Filled silhouette of a mesh: splat dense surface samples, close tiny gaps.
    (cv2.fillPoly on a list of overlapping triangles uses even-odd filling and
    leaves holes, so we don't use it.)"""
    pts = np.vstack([mesh.sample(n), mesh.vertices])
    uv, z = project_fn(pts)
    H, W = shape
    u, v = np.round(uv[:, 0]).astype(int), np.round(uv[:, 1]).astype(int)
    ok = (z > 0) & (u >= 0) & (v >= 0) & (u < W) & (v < H)
    sil = np.zeros(shape, np.uint8)
    sil[v[ok], u[ok]] = 1
    return cv2.morphologyEx(sil, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))


def model_to_world(P, pose, frame, mm):
    centre, e1, e2, n = frame
    q = Rotation.from_rotvec(pose[:3]).apply(P) + pose[3:6]      # local mm frame
    return centre + (q[:, :1] * e1 + q[:, 1:2] * e2 + q[:, 2:3] * n) / mm


def draw(d, a, b, mm, mesh, pose, out, picks):
    cams, imgs, centre, e1, e2, n = local_frame(d, a, b, mm)
    tiles = []
    for k in picks:
        im = imgs[k]
        img = cv2.imread(f"{d}/images/{im['name']}")
        Pw = lambda P: C.project(cams[im["cam"]], im, model_to_world(P, pose, (centre, e1, e2, n), mm))
        sil = rasterize(mesh, Pw, img.shape[:2]) * 255
        cs, _ = cv2.findContours(sil, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        ov = img.copy()
        ov[sil > 0] = (0.55 * ov[sil > 0] + 0.45 * np.array([0, 0, 255])).astype(np.uint8)
        cv2.drawContours(ov, cs, -1, (0, 0, 255), 1)
        cv2.putText(ov, im["name"][:-4], (6, 22), 0, 0.7, (0, 255, 0), 2)
        tiles.append(np.hstack([img, ov]))
    cv2.imwrite(out, np.vstack(tiles))


if __name__ == "__main__":
    d, fr, mm, stl, pose_f, out = sys.argv[1:7]
    a, b = map(int, fr.split(":"))
    picks = [int(x) for x in sys.argv[7:]] or [0, 15, 30, 45]
    mesh = trimesh.load(stl)
    draw(d, a, b, float(mm), mesh, np.load(pose_f), out, picks)
