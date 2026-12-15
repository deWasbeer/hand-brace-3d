"""Silhouette carving ("visual hull") of the brace from a COLMAP-tracked video.

usage: python carve.py <video_dir> <mm_per_unit> <out.stl> [voxel_mm]

<video_dir> holds images/ and txt/ (COLMAP text model). mm_per_unit is the
scale found from the tape measure (see tape_scale.py). The brace is painted
white on a dark tarp, so a brightness threshold gives its silhouette in each
frame. Voxels that land on the brace in (almost) every frame are kept.
"""
import sys, glob, os
import numpy as np, cv2, trimesh
from skimage import measure


def read_model(d):
    cams = {}
    for l in open(f"{d}/txt/cameras.txt"):
        if l.startswith("#") or not l.strip():
            continue
        t = l.split()
        cams[int(t[0])] = (t[1], int(t[2]), int(t[3]), list(map(float, t[4:])))
    imgs = []
    lines = [l for l in open(f"{d}/txt/images.txt") if not l.startswith("#")]
    for i in range(0, len(lines), 2):
        t = lines[i].split()
        if len(t) < 10:
            continue
        q = np.array(list(map(float, t[1:5])))
        imgs.append(dict(R=quat2R(q), t=np.array(list(map(float, t[5:8]))), cam=int(t[8]), name=t[9]))
    pts = np.array([list(map(float, l.split()[1:4])) for l in open(f"{d}/txt/points3D.txt")
                    if not l.startswith("#") and l.strip()])
    return cams, imgs, pts


def quat2R(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def project(cam, img, X):
    model, w, h, p = cam
    Xc = X @ img["R"].T + img["t"]
    z = Xc[:, 2]
    x, y = Xc[:, 0] / z, Xc[:, 1] / z
    if model == "SIMPLE_RADIAL":
        f, cx, cy, k = p
        r2 = x * x + y * y
        x, y = x * (1 + k * r2), y * (1 + k * r2)
        return np.c_[f * x + cx, f * y + cy], z
    if model == "PINHOLE":
        fx, fy, cx, cy = p
        return np.c_[fx * x + cx, fy * y + cy], z
    raise ValueError(model)


def ground_plane(pts, iters=2000, seed=0):
    rng = np.random.default_rng(seed)
    best = (0, None)
    scale = np.median(np.linalg.norm(pts - np.median(pts, 0), axis=1))
    for _ in range(iters):
        a, b, c = pts[rng.choice(len(pts), 3, replace=False)]
        n = np.cross(b - a, c - a)
        if np.linalg.norm(n) < 1e-12:
            continue
        n /= np.linalg.norm(n)
        inl = np.abs((pts - a) @ n) < 0.01 * scale
        if inl.sum() > best[0]:
            best = (inl.sum(), inl)
    P = pts[best[1]]
    c = P.mean(0)
    n = np.linalg.svd(P - c)[2][2]
    return n, c


def brace_mask(path, thr=None):
    im = cv2.imread(path)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    v, s = hsv[..., 2].astype(int), hsv[..., 1].astype(int)
    if thr is None:
        thr = max(135, np.percentile(v, 97) - 35)
    m = ((v > thr) & (s < 70)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    # dirty paint leaves holes in the strip: close them so carving doesn't eat the brace
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    return m


def main():
    d, mm_per_unit, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    vox_mm = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
    cams, imgs, pts = read_model(d)
    n, c0 = ground_plane(pts)
    # FRAMES=a:b limits carving to frames where the brace did not move
    imgs = sorted(imgs, key=lambda i: i["name"])
    if os.environ.get("FRAMES"):
        a, b = map(int, os.environ["FRAMES"].split(":"))
        imgs = imgs[a:b]
    # orient normal towards the cameras
    cc = np.array([-im["R"].T @ im["t"] for im in imgs])
    if ((cc - c0) @ n).mean() < 0:
        n = -n
    masks = {im["name"]: brace_mask(f"{d}/images/{im['name']}") for im in imgs}

    # brace centre: least-squares intersection of rays through each mask's
    # largest blob that does not touch the image border (the tape usually does)
    A, b = np.zeros((3, 3)), np.zeros(3)
    for im in imgs:
        m = masks[im["name"]]
        k, lab, st, cen = cv2.connectedComponentsWithStats(m)
        H, W = m.shape
        cand = [i for i in range(1, k) if st[i, 0] > 2 and st[i, 1] > 2 and
                st[i, 0] + st[i, 2] < W - 2 and st[i, 1] + st[i, 3] < H - 2 and st[i, 4] > 300]
        if not cand:
            continue
        i = max(cand, key=lambda i: st[i, 4])
        cam = cams[im["cam"]]
        f, cx, cy = cam[3][0], cam[3][1], cam[3][2]
        ray_c = np.array([(cen[i][0] - cx) / f, (cen[i][1] - cy) / f, 1.0])
        dirw = im["R"].T @ ray_c
        dirw /= np.linalg.norm(dirw)
        o = -im["R"].T @ im["t"]
        Pp = np.eye(3) - np.outer(dirw, dirw)
        A += Pp
        b += Pp @ o
    centre = np.linalg.solve(A, b)
    centre = centre - ((centre - c0) @ n) * n          # drop onto the ground plane
    print("brace centre", centre, "->", [np.round(project(cams[imgs[k]["cam"]], imgs[k], centre[None])[0][0]).tolist()
                                         for k in (0, len(imgs) // 2)])

    # local frame: z = ground normal
    e1 = np.cross(n, [1, 0, 0]); e1 /= np.linalg.norm(e1)
    e2 = np.cross(n, e1)
    half = 70.0 / mm_per_unit                         # search box +/-70 mm, 0..80 mm high
    step = vox_mm / mm_per_unit
    gx = np.arange(-half, half, step)
    zlo = float(os.environ.get("ZLO", "0.6"))
    gz = np.arange(zlo / mm_per_unit, 80.0 / mm_per_unit, step)
    X, Y, Z = np.meshgrid(gx, gx, gz, indexing="ij")
    P = centre + X[..., None] * e1 + Y[..., None] * e2 + Z[..., None] * n
    P = P.reshape(-1, 3)
    votes = np.zeros(len(P), np.int32)
    seen = np.zeros(len(P), np.int32)
    for im in imgs:
        m = cv2.dilate(masks[im["name"]], np.ones((int(os.environ.get("DIL", "3")),) * 2, np.uint8))
        uv, z = project(cams[im["cam"]], im, P)
        H, W = m.shape
        u, v = np.round(uv[:, 0]).astype(int), np.round(uv[:, 1]).astype(int)
        ok = (z > 0) & (u >= 0) & (v >= 0) & (u < W) & (v < H)
        seen += ok
        votes[ok] += m[v[ok], u[ok]]
    frac_miss = float(os.environ.get("MISS", "0.12"))
    keep = (seen >= 10) & (votes >= seen - np.ceil(frac_miss * seen))
    vol = keep.reshape(X.shape)
    print(f"{len(imgs)} views, {keep.sum()} voxels kept")
    # keep the largest connected blob (drops floor scratches and tape remnants)
    lab = measure.label(vol, connectivity=3)
    if lab.max() == 0:
        sys.exit("nothing survived carving")
    sizes = np.bincount(lab.ravel()); sizes[0] = 0
    # The tape measure runs right through the box (longer than 110 mm); the brace
    # is the biggest piece that is shorter than that. Specks are dropped.
    best, best_size = None, 0
    for i in np.nonzero(sizes)[0]:
        idx = np.nonzero(lab == i)
        ext = [(a.max() - a.min()) * vox_mm for a in idx]
        if max(ext[0], ext[1]) < 110 and sizes[i] > best_size:
            best, best_size = i, sizes[i]
    if best is None:
        sys.exit("no brace-sized piece survived")
    vol = lab == best
    origin = np.array([-70.0, -70.0, zlo])
    idx = np.argwhere(vol)
    np.save(out.replace(".stl", "_vox.npy"), idx * vox_mm + origin)   # voxel centres, mm
    verts, faces, _, _ = measure.marching_cubes(np.pad(vol, 1).astype(np.float32), 0.5)
    verts = (verts - 1) * vox_mm + origin
    mesh = trimesh.Trimesh(verts, faces)
    trimesh.smoothing.filter_taubin(mesh, iterations=10)
    mesh.apply_translation(-mesh.bounds[0])
    mesh.export(out)
    print(f"{out}: size(mm)={np.round(mesh.extents, 1)} watertight={mesh.is_watertight}")


if __name__ == "__main__":
    main()
