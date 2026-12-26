# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# SPDX-License-Identifier: GPL-3.0-or-later
"""Safety eyes for crochet toys: the eye shapes of generate.py, domed in front, flat at the back,
on a barbed peg (12 mm long, 4 mm at the widest place) for a click-on washer.

Printed with the peg lying on the bed and the eye standing up at its end. x: across, y: along the
peg (eye front at -y), z: up from the bed; mm.

    blender --background --python-exit-code 1 --python pegs.py -- [--stl] [--plate 5,8,10] [--render DIR [VIEW ...]]
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import generate as flat  # noqa: E402

VERSION = 1
NAMES = ["round", "lashes", "half", "slant", "closed", "cross"]
LABELS = {"round": "round", "lashes": "lashes", "half": "half closed", "slant": "slanted",
          "closed": "closed", "cross": "cross"}
BASE = 0.6        # straight rim of the eye before the dome starts
DOME = 0.85       # 1 = half a ball for the round eye
MIN_BAR = 1.6     # closed eye and cross: at least this thick (four lines)
MIN_LASH = 0.9    # lashes: two lines
PEG_Z = 1.35      # middle of the peg above the bed; what is below the bed is cut off (flat side)
SHANK = 1.5       # radius
# (distance from the eye, radius): shank, three rings, arrow tip; steep towards the eye so the washer stays on
PEG = ([(-0.02, SHANK), (4.0, SHANK)]
       + [p for y in (4.0, 5.45, 6.9) for p in ((y + 0.25, 1.85), (y + 1.2, SHANK))]
       + [(8.4, SHANK), (8.7, 2.0), (9.3, 2.0), (12.0, 0.35)])


def flatten(segs, n=16):
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
                  for a, b, c, d in zip(*s)) for s in segs for t in (i / n for i in range(n))]


def outline(name, size):
    """The eye standing on the bed: points (x, z), the peg at x = 0; and the turn (rad) from the face to the bed.
    A lid is cut here, any other foot (what is below z = 0) later in 3D, so that the dome stays round."""
    segs = {n: s for n, _, s in flat.SHAPES}[name]
    x0, y0, x1, y1 = flat.bounds(segs)
    k = size / (2 * flat.BODY[1] if name == "lashes" else max(x1 - x0, y1 - y0))
    bar = max(MIN_BAR / k, 46 if name == "cross" else 24)
    down, cut, mid = (0, -1), 0.02, None
    if name == "round":
        cut, mid = 0.065 * size, (200, 200)
    elif name == "lashes":
        (cx, cy), r = flat.BODY
        segs = flat.lashes((cx, cy), r, [(264, 54), (308, 104), (331, 170)], max(24, MIN_LASH / k))
        down, cut, mid = (-132, -126), 0.065 * size, (cx, cy)
    elif name == "half":
        down, mid = (24, 357), (195, 124)
    elif name == "slant":
        down, mid = (135, 165), (202, 172)
    elif name == "closed":
        segs = flat.bar((108 + bar / 2 - 12, 211), (290 - bar / 2 + 12, 192), bar)
        down, cut, mid = (19, -182), 0.15 * bar * k, (199, 201)
    elif name == "cross":
        segs = flat.cross((108, 90), (290, 318), (302, 108), (93, 302), bar)
        cut, mid = 0.35 * bar * k, (199, 204)
    pts = np.array(flatten(segs)) - mid
    pts = pts * (k, -k)

    def turned(a):
        c, s = math.cos(a), math.sin(a)
        return pts @ np.array([[c, s], [-s, c]])

    angle = -math.pi / 2 - math.atan2(down[1], down[0])
    if name == "cross":  # turn it until both feet are on the bed
        def tilt(a):
            q = turned(a)
            return abs(q[q[:, 0] < 0][:, 1].min() - q[q[:, 0] > 0][:, 1].min())
        angle = min(np.radians(np.arange(-15, 15, 0.05)), key=tilt)
    pts = turned(angle)
    pts[:, 1] -= pts[:, 1].min() + cut
    lid = name in ("half", "slant")
    out = []
    for p, q in zip(pts, np.roll(pts, -1, axis=0)):  # cut the foot flat, and split long edges
        if p[1] >= 0 or not lid:
            out.append(tuple(p))
        if lid and (p[1] >= 0) != (q[1] >= 0):
            t = p[1] / (p[1] - q[1])
            out.append((p[0] + t * (q[0] - p[0]), 0.0))
    fine = []
    for p, q in zip(out, out[1:] + out[:1]):
        n = max(1, math.ceil(math.dist(p, q) / 0.2))
        if math.dist(p, q) > 1e-5:
            fine += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n)]
    return np.array(fine), angle


def inside(p, poly):
    a, b = poly, np.roll(poly, -1, axis=0)
    c = (a[:, 1] > p[1]) != (b[:, 1] > p[1])
    return np.count_nonzero(p[0] < (b[c, 0] - a[c, 0]) * (p[1] - a[c, 1]) / (b[c, 1] - a[c, 1]) + a[c, 0]) % 2


def distance(p, poly):
    a, d = poly, np.roll(poly, -1, axis=0) - poly
    t = np.clip(((p - a) * d).sum(1) / (d * d).sum(1), 0, 1)
    return np.sqrt((((a + t[:, None] * d) - p) ** 2).sum(1)).min()


def dome(poly):
    """Triangles over the outline and a height per point: a skin blown up over the outline (Poisson
    equation, whose root is exactly half a ball for a circle). Along a lid (z = 0) the skin ends open,
    so the lid is a flat face as if a whole eye had been cut there."""
    step = 0.28
    lo, hi = poly.min(0), poly.max(0)
    cand = [(p, 0.45 * step) for p in ((x + (j % 2) * step / 2, z)
            for j, z in enumerate(np.arange(lo[1], hi[1], step * 0.87)) for x in np.arange(lo[0], hi[0], step))]
    edge = np.roll(poly, -1, axis=0) - np.roll(poly, 1, axis=0)
    normal = np.stack([-edge[:, 1], edge[:, 0]], 1) / np.linalg.norm(edge, axis=1)[:, None]
    for d in (0.04, 0.12):
        cand += [(tuple(p + s * d * n), 0.8 * d) for p, n in zip(poly, normal) for s in (1, -1)]
    # points on a ring are 0.04 and 0.12 in; the grid stays clear of them
    extra = [p for p, clear in cand if inside(p, poly) and distance(np.array(p), poly) >= clear]
    v, _, tris, *_ = delaunay_2d_cdt([Vector(p) for p in [*map(tuple, poly), *extra]], [],
                                     [list(range(len(poly)))], 1, 1e-6)
    v, tris = np.array([tuple(p) for p in v]), np.array([tuple(t) for t in tris])
    d1, d2 = v[tris[:, 1]] - v[tris[:, 0]], v[tris[:, 2]] - v[tris[:, 0]]
    area2 = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    tris[area2 < 0] = tris[area2 < 0][:, ::-1]
    tris = tris[abs(area2) > 1e-9]
    used = {}
    for t in tris:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            used[a, b] = 1
    rim = [(a, b) for a, b in used if (b, a) not in used]
    fixed = {i for e in rim if max(abs(v[e[0]][1]), abs(v[e[1]][1])) > 1e-6 for i in e}
    n = len(v)
    K, load = np.zeros((n, n)), np.zeros(n)
    for t in tris:
        p = v[t]
        g = np.array([p[(i + 2) % 3] - p[(i + 1) % 3] for i in range(3)])
        area = abs(g[0][0] * g[1][1] - g[0][1] * g[1][0]) / 2
        K[np.ix_(t, t)] += g @ g.T / (4 * area)
        load[t] += area / 3
    free = np.array([i for i in range(n) if i not in fixed and K[i, i] > 0])
    u = np.zeros(n)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], load[free])
    return v, tris, rim, BASE + DOME * 2 * np.sqrt(np.maximum(u, 0))


def mesh_object(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, p)) for p in verts], [], [tuple(map(int, f)) for f in faces])
    bm = bmesh.new()
    bm.from_mesh(me)
    loose = [w for w in bm.verts if not w.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def cut_foot(ob):
    """Cut off what is below the bed and close the foot."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                                 plane_co=(0, 0, 0), plane_no=(0, 0, -1), clear_outer=True)
    edges = [e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and len(e.link_faces) == 1]
    bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def peg():
    n = 64
    verts = [(r * math.cos(a), y, max(0.0, PEG_Z + r * math.sin(a)))
             for y, r in PEG for a in (2 * math.pi * i / n for i in range(n))]
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
             for j in range(len(PEG) - 1) for i in range(n)]
    last = (len(PEG) - 1) * n
    return mesh_object("peg", verts, faces + [tuple(range(n)), tuple(range(last, last + n))])


def fin(top):
    """A rib from the bed up the back of a cross, whose middle is too high for the peg alone."""
    side = [(-0.02, 0), (2.6, 0), (2.6, 2.4), (0.5, top), (-0.02, top)]
    n = len(side)
    verts = [(x, *p) for x in (-0.8, 0.8) for p in side]
    return mesh_object("fin", verts, [tuple(range(n)), tuple(range(n, 2 * n))]
                       + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def join(ob, other):
    m = ob.modifiers.new("join", "BOOLEAN")
    m.operation, m.solver, m.object = "UNION", "MANIFOLD", other
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob.modifiers.clear()
    ob.data = me
    bpy.data.objects.remove(other)


def check(ob, size):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    open_edges = sum(len(e.link_faces) != 2 for e in bm.edges)
    seen, todo = set(), [bm.verts[:][0]]
    while todo:
        w = todo.pop()
        if w not in seen:
            seen.add(w)
            todo += [e.other_vert(w) for e in w.link_edges]
    parts_ok, volume = len(seen) == len(bm.verts), bm.calc_volume(signed=True)
    bm.free()
    c = np.array([tuple(w.co) for w in ob.data.vertices])
    lo, hi = c.min(0), c.max(0)
    print(f"{ob.name}: {hi[0]-lo[0]:.1f} x {hi[2]-lo[2]:.1f} mm, eye {-lo[1]:.1f} deep, {volume:.0f} mm3")
    if open_edges or not parts_ok or volume <= 0 or abs(lo[2]) > 1e-4 or abs(hi[1] - 12) > 1e-3:
        sys.exit(f"{ob.name}: open edges {open_edges}, one part {parts_ok}, volume {volume}, z {lo[2]}, peg {hi[1]}")


def build():
    eyes = {}
    for name in NAMES:
        for size in flat.SIZES:
            poly, angle = outline(name, size)
            v, tris, rim, h = dome(poly)
            n = len(v)
            verts = [(x, 0, z) for x, z in v] + [(x, -d, z) for (x, z), d in zip(v, h)]
            faces = [tuple(t) for t in tris] + [tuple(t[::-1] + n) for t in tris]
            faces += [(b, a, a + n, b + n) for a, b in rim]
            ob = mesh_object(f"{name}-{size}mm-right", verts, faces)
            if poly[:, 1].min() < -1e-6:
                cut_foot(ob)
            join(ob, peg())
            if name == "cross" and poly[:, 1].max() / 2 > 2.4:
                join(ob, fin(poly[:, 1].max() / 2 + 0.2))
            check(ob, size)
            me = ob.data.copy()
            me.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
            me.flip_normals()
            twin = bpy.data.objects.new(f"{name}-{size}mm-left", me)
            bpy.context.collection.objects.link(twin)
            eyes[name, size] = (twin, ob, angle)
    return eyes


def save_stl(path, placed):
    """placed: (object, x, y) on the bed."""
    bpy.ops.object.select_all(action="DESELECT")
    for ob, x, y in placed:
        ob.matrix_world = Matrix.Translation((x, y, 0))
        ob.select_set(True)
    bpy.context.view_layer.update()
    bpy.ops.wm.stl_export(filepath=str(path), export_selected_objects=True, global_scale=1,
                          forward_axis="Y", up_axis="Z")


def export(eyes):
    plate, y = [], 0
    for name in NAMES:
        x = 0
        for size in flat.SIZES:
            left, right, _ = eyes[name, size]
            w = max(right.dimensions.x, 4) * 1.15 + 3
            save_stl(HERE / f"export/eye-shapes-v{VERSION}-{name}-{size}mm.stl", [(left, -w / 2, 0), (right, w / 2, 0)])
            plate += [(left, x + w / 2, y), (right, x + 1.5 * w, y)]
            x += 2 * w + 1
        y += 22
    save_stl(HERE / f"export/eye-shapes-v{VERSION}-all.stl", plate)


def export_plate(eyes, sizes, gap=6):
    """One pair of every shape in these sizes on one bed, with room for a brim around each eye."""
    placed, y = [], 0
    for name in NAMES:
        x = 0
        for size in sizes:
            for ob in eyes[name, size][:2]:
                xs = [v.co.x for v in ob.data.vertices]
                placed.append((ob, x - min(xs), y))
                x += max(xs) - min(xs) + gap
        y += 17 + gap
    path = HERE / f"export/eye-shapes-v{VERSION}-plate-{'-'.join(map(str, sizes))}mm.stl"
    save_stl(path, placed)
    print(path)


def material(name, color, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    return m


VIEWS = {"pegs-front": (-22, 12), "pegs-print": (142, 28)}  # yaw, pitch


def render(eyes, folder, views):
    """Two tables: from the front as worn on the toy, and from behind as they lie on the printer."""
    sc = bpy.context.scene
    sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising = "CYCLES", 24, True
    sc.render.threads_mode, sc.render.threads = "FIXED", 6  # the computer may be feeding the printer
    sc.view_settings.view_transform = "Standard"
    sc.world = sc.world or bpy.data.worlds.new("World")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    black, ink = material("black PLA", (0.035, 0.035, 0.04), 0.3), material("ink", (0.05, 0.05, 0.05), 1)
    paper = material("paper", (0.8, 0.8, 0.8), 1)
    for left, right, _ in eyes.values():
        for ob in (left, right):
            ob.data.materials.clear()
            ob.data.materials.append(black)
            ob.data.shade_smooth()
            ob.data.set_sharp_from_angle(angle=math.radians(35))
    label, row, top = 34, 16, 10
    widths = [2.2 * s + 16 for s in flat.SIZES]
    W, H = label + sum(widths) + 4, top + row * len(NAMES) + 4
    bpy.ops.mesh.primitive_plane_add(size=1, location=(W / 2, 60, -H / 2), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.scale = (W * 2, H * 2, 1)
    bpy.context.object.data.materials.append(paper)

    def write(text, x, z, align):
        c = bpy.data.curves.new(text, "FONT")
        c.body, c.size, c.align_x, c.align_y = text, 4.6, align, "CENTER"
        c.materials.append(ink)
        o = bpy.data.objects.new(text, c)
        o.location, o.rotation_euler = (x, 30, z), (math.pi / 2, 0, 0)
        bpy.context.collection.objects.link(o)

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", W, 1000
    cam.location, cam.rotation_euler = (W / 2, -200, -H / 2), (math.pi / 2, 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    for loc, power, size in (((W * 0.2, -150, 120), 260000, 60), ((W * 1.1, -120, 20), 90000, 60)):
        light = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA"))
        light.data.energy, light.data.size, light.location = power, size, loc
        light.rotation_euler = (Vector((W / 2, 0, -H / 2)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(light)
    x = label
    for size, w in zip(flat.SIZES, widths):
        write(f"{size} mm", x + w / 2, -top / 2 - 1, "CENTER")
        x += w
    for i, name in enumerate(NAMES):
        write(LABELS[name], 3, -top - (i + 0.5) * row, "LEFT")
    sc.render.resolution_x, sc.render.resolution_y = 1600, round(1600 * H / W)
    for view in views:
        yaw, pitch = VIEWS[view]
        look = Matrix.Rotation(math.radians(pitch), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z")
        for i, name in enumerate(NAMES):
            x = label
            for size, w in zip(flat.SIZES, widths):
                left, right, angle = eyes[name, size]
                for ob, side in ((left, -1), (right, 1)):
                    m = Matrix.Translation((0, 0, -PEG_Z))
                    if view == "pegs-front":
                        m = Matrix.Rotation(side * angle, 4, "Y") @ m
                    # middle of the eye's box and the peg
                    c = [look @ m @ Vector(p) for p in ob.bound_box]
                    mx = (min(p.x for p in c) + max(p.x for p in c)) / 2
                    mz = (min(p.z for p in c) + max(p.z for p in c)) / 2
                    at = (x + w / 2 + side * w * 0.24 - mx, 0, -top - (i + 0.5) * row - mz)
                    ob.matrix_world = Matrix.Translation(at) @ look @ m
                x += w
        sc.render.filepath = str(Path(folder) / f"{view}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    eyes = build()
    if "--stl" in args:
        export(eyes)
    if "--plate" in args:
        export_plate(eyes, [int(s) for s in args[args.index("--plate") + 1].split(",")])
    if "--render" in args:
        at = args.index("--render")
        render(eyes, args[at + 1], args[at + 2:] or list(VIEWS))
