# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Take an object off the table it was scanned on: find the table (the largest flat part), turn the
mesh so the table is z = 0, cut everything at and below it, keep the object, close it (Poisson
surface + filled bottom) and scale it to a real size.

    scan-ground.py IN.ply OUT.stl [--height-mm H] [--cut FRACTION]
"""

import argparse

import numpy as np
import pymeshlab

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--height-mm", type=float, default=0.0, help="real height of the object; 0 keeps scan units")
ap.add_argument("--cut", type=float, default=0.02, help="cut this fraction of the height above the table")
ap.add_argument("--depth", type=int, default=9, help="detail of the closed surface (Poisson depth)")
a = ap.parse_args()

ms = pymeshlab.MeshSet()
ms.load_new_mesh(a.src)
ms.meshing_remove_duplicate_vertices()
ms.meshing_remove_unreferenced_vertices()
v = ms.current_mesh().vertex_matrix()
diag = float(np.linalg.norm(v.max(0) - v.min(0)))
tol = 0.006 * diag

# the table: the plane with the most points near it (RANSAC), refined with a least-squares fit
rng = np.random.default_rng(1)
sample = v[rng.choice(len(v), min(len(v), 60000), replace=False)]
best, best_n = None, 0
for _ in range(600):
    p = sample[rng.choice(len(sample), 3, replace=False)]
    n = np.cross(p[1] - p[0], p[2] - p[0])
    if np.linalg.norm(n) < 1e-12:
        continue
    n /= np.linalg.norm(n)
    k = int((np.abs((sample - p[0]) @ n) < tol).sum())
    if k > best_n:
        best, best_n = (p[0], n), k
p0, n = best
inl = sample[np.abs((sample - p0) @ n) < tol]
c = inl.mean(0)
n = np.linalg.svd(inl - c)[2][2]
d = (v - c) @ n
if (d > tol).sum() < (d < -tol).sum():  # the object is on the + side
    n = -n

# rotate n to +Z with the table at z = 0
z = np.array([0.0, 0.0, 1.0])
ax = np.cross(n, z)
s, cth = np.linalg.norm(ax), float(n @ z)
if s < 1e-9:
    R = np.eye(3) if cth > 0 else np.diag([1.0, -1.0, -1.0])
else:
    ax /= s
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    R = np.eye(3) + s * K + (1 - cth) * K @ K
M = np.eye(4)
M[:3, :3] = R
M[:3, 3] = -R @ c
ms.set_matrix(transformmatrix=M)
ms.apply_matrix_freeze()

# the object: what stands on the table near its middle (the biggest part above the cut)
h = float(ms.current_mesh().vertex_matrix()[:, 2].max())
zcut = a.cut * h
ms.compute_selection_by_condition_per_vertex(condselect="z < %f" % zcut)
ms.meshing_remove_selected_vertices()
ms.meshing_remove_connected_component_by_diameter(mincomponentdiag=pymeshlab.PercentageValue(30))
ms.meshing_remove_unreferenced_vertices()

# a closed surface for printing, cut flat at the table again
ms.compute_normal_for_point_clouds()
ms.generate_surface_reconstruction_screened_poisson(depth=a.depth, preclean=True)
ms.compute_selection_by_condition_per_vertex(condselect="z < %f" % zcut)
ms.meshing_remove_selected_vertices()
ms.meshing_remove_connected_component_by_diameter(mincomponentdiag=pymeshlab.PercentageValue(30))
ms.meshing_close_holes(maxholesize=100000, newfaceselected=False)
ms.meshing_re_orient_faces_coherently()
m = ms.current_mesh()
v2 = m.vertex_matrix()
ms.set_matrix(transformmatrix=np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -v2[:, 2].min()], [0, 0, 0, 1.0]]))
ms.apply_matrix_freeze()
if a.height_mm > 0:
    f = a.height_mm / float(ms.current_mesh().vertex_matrix()[:, 2].max())
    ms.compute_matrix_from_scaling_or_normalization(axisx=f, axisy=f, axisz=f)
m = ms.current_mesh()
bb = m.bounding_box()
ms.save_current_mesh(a.out)
print(
    "table found (%d%% of the points), object %.1f x %.1f x %.1f %s, %d faces, watertight: %s"
    % (100 * best_n // len(sample), bb.dim_x(), bb.dim_y(), bb.dim_z(), "mm" if a.height_mm else "scan units",
       m.face_number(), m.is_watertight() if hasattr(m, "is_watertight") else "?")
)
