"""The brace's 'table frame', used by the drawing and the print-orientation tools.

The brace stands on the face of its convex hull that faced the floor in the
video. In the table frame that face is the plane z = 0, the X axis runs from the
left rivet towards the right rivet (projected onto the table), and the origin is
under the left rivet.
"""
import numpy as np
import trimesh


def table_transform(mesh, R):
    """4x4 matrix taking the curve/mesh frame of curve_fit.py (video local mm frame)
    to the table frame."""
    hull = mesh.convex_hull
    k = int(np.argmin(hull.facets_normal[:, 2]))            # facet facing the floor
    down = hull.facets_normal[k]
    M = trimesh.geometry.align_vectors(down, [0, 0, -1])
    Rt = trimesh.transform_points(R, M)
    d = Rt[1] - Rt[0]
    ang = -np.arctan2(d[1], d[0])
    M = trimesh.transformations.rotation_matrix(ang, [0, 0, 1]) @ M
    zmin = trimesh.transform_points(mesh.vertices, M)[:, 2].min()
    Rt = trimesh.transform_points(R, M)
    M = trimesh.transformations.translation_matrix([-Rt[0, 0], -Rt[0, 1], -zmin]) @ M
    return M
