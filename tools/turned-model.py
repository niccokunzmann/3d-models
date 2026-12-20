# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Rebuild a scanned turned object as a clean model from its measurements (scan-revolve.py --fit):
the body turned from the measured profile, the handle as a bent tube and the spout as a tapered tube along
their measured centre lines, joined into one closed mesh.

    blender --background --python tools/turned-model.py -- FIT.json OUT.stl [HEIGHT_MM]
"""

import json
import math
import sys

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1 :]
fit = json.load(open(argv[0]))
out = argv[1]
height_mm = float(argv[2]) if len(argv) > 2 else 0.0
bpy.ops.wm.read_factory_settings(use_empty=True)
u = Vector((fit["u"][0], fit["u"][1], 0)).normalized()


def smooth(pts, n=2):
    for _ in range(n):
        pts = [pts[0]] + [[(a + b + c) / 3 for a, b, c in zip(*pts[i - 1 : i + 2])] for i in range(1, len(pts) - 1)] + [pts[-1]]
    return pts


# body: the profile turned around Z
prof = [(r, z) for z, r in fit["profile"]]
prof = [(0.0, 0.0)] + prof + [(0.0, prof[-1][1])]
bm = bmesh.new()
verts = [bm.verts.new((r, 0, z)) for r, z in prof]
edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
bmesh.ops.spin(bm, geom=verts + edges, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=96, use_merge=True)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
me = bpy.data.meshes.new("body")
bm.to_mesh(me)
body = bpy.data.objects.new("body", me)
bpy.context.scene.collection.objects.link(body)


def r_at(z):
    zs = [p[0] for p in fit["profile"]]
    rs = [p[1] for p in fit["profile"]]
    if z <= zs[0]:
        return rs[0]
    for i in range(1, len(zs)):
        if z <= zs[i]:
            t = (z - zs[i - 1]) / (zs[i] - zs[i - 1])
            return rs[i - 1] + t * (rs[i] - rs[i - 1])
    return rs[-1]


def tube(name, pts, side):
    """pts: [s, z, radius] along the centre line; s = distance from the axis towards the part."""
    d = u * side
    # reach into the body at both ends that touch it, so the parts join
    def inward(p, q):
        s, z, r = p
        return [min(s, r_at(z)) - 0.6 * r, z + (p[1] - q[1]) * 0.2, r]

    pts = [inward(pts[0], pts[1])] + pts
    if pts[-1][0] < r_at(pts[-1][1]) + 2 * pts[-1][2]:  # handle: the far end is on the body too
        pts = pts + [inward(pts[-1], pts[-2])]
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 10
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, (s, z, r) in zip(sp.points, pts):
        p.co = (d.x * s, d.y * s, z, 1.0)
        p.radius = r
    sp.order_u = 4
    sp.use_endpoint_u = True
    sp.resolution_u = 24
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    return ob


parts = []
h = fit.get("handle")
if h:
    line = [p for p in h["line"] if p[3] < 0.35]
    # the arc away from the body: from the lower joint round the outside to the upper joint
    line.sort(key=lambda p: p[0])
    best, cur = [], []
    for p in line:  # longest run of neighbouring angles
        if cur and p[0] - cur[-1][0] > 0.4:
            best, cur = max(best, cur, key=len), []
        cur.append(p)
    best = max(best, cur, key=len)
    rad = sorted(p[3] for p in best)[len(best) // 2]
    pts = smooth([[p[1], p[2], rad] for p in best], 8)
    parts.append(tube("handle", pts, h["side"]))
s_ = fit.get("spout")
if s_:
    # a spout is a smooth curve: fit height and radius as polynomials of the distance from the axis
    import numpy as np

    raw = np.array(s_["line"])
    sv = raw[:, 0]
    zc = np.polyfit(sv, raw[:, 1], 2)
    rc = np.polyfit(sv, np.maximum(raw[:, 2], 0.12), 1)
    ss = np.linspace(sv.min(), sv.max(), 12)
    pts = [[float(s), float(np.polyval(zc, s)), float(max(np.polyval(rc, s), 0.1))] for s in ss]
    parts.append(tube("spout", pts, s_["side"]))

# join: one closed surface from all parts, rebuilt on a fine voxel grid (robust where tubes cross themselves)
for ob in parts:
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob.select_set(False)
for ob in parts + [body]:
    ob.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
rm = body.modifiers.new("remesh", "REMESH")
rm.mode = "VOXEL"
rm.voxel_size = fit["H"] / 320
rm.use_smooth_shade = True
bpy.ops.object.modifier_apply(modifier=rm.name)
sm = body.modifiers.new("smooth", "CORRECTIVE_SMOOTH")
sm.iterations = 6
bpy.ops.object.modifier_apply(modifier=sm.name)
if height_mm > 0:
    f = height_mm / max(v.co.z for v in body.data.vertices)
    body.scale = (f, f, f)
    bpy.ops.object.transform_apply(scale=True)
body.select_set(True)
bpy.ops.wm.stl_export(filepath=out, export_selected_objects=True)
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
print("TURNED %s: %.2f x %.2f x %.2f, %d faces" % (out, *(max(v[i] for v in bb) - min(v[i] for v in bb) for i in range(3)), len(body.data.polygons)))
