# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Clean a photogrammetry mesh for modelling: keep the largest connected part, close small holes,
fix the normals, save STL and print its size (in the scan's own units until it is scaled).

    scan-clean.py IN.ply OUT.stl [--scale FACTOR]
"""

import argparse

import pymeshlab

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--scale", type=float, default=1.0, help="multiply all sizes (e.g. to millimetres)")
a = ap.parse_args()

ms = pymeshlab.MeshSet()
ms.load_new_mesh(a.src)
faces = ms.current_mesh().face_number()
ms.meshing_remove_duplicate_vertices()
ms.meshing_remove_unreferenced_vertices()
ms.meshing_remove_connected_component_by_diameter(mincomponentdiag=pymeshlab.PercentageValue(25))
ms.meshing_close_holes(maxholesize=60)
ms.meshing_re_orient_faces_coherently()
if a.scale != 1.0:
    ms.compute_matrix_from_scaling_or_normalization(axisx=a.scale, axisy=a.scale, axisz=a.scale)
m = ms.current_mesh()
bb = m.bounding_box()
ms.save_current_mesh(a.out)
print("faces %d -> %d, size %.1f x %.1f x %.1f (scan units x %g)" % (faces, m.face_number(), bb.dim_x(), bb.dim_y(), bb.dim_z(), a.scale))
