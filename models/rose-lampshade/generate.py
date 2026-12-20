# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Rose lamp shade: a tall rose bloom, printed upside down without supports.

blender --background --python-exit-code 1 --python generate.py -- [options]

The bloom is one wall (one printed line) whose outside is made of petals. All petals are the same
shape. Like the organs of a flower they start one after the other, each turned by the golden angle
(137.5 deg) from the one before, a little further inside and a little higher up, so they overlap
in the spiral of a rose. Every petal reaches the rim; printed upside down, the rim lies on the bed
(z = 0) and the lampholder mount (a cone with the hole) is the top of the print.
Five sepals hug the hip, one after the other in a 2/5 spiral.

The surface is a radius field r(height, angle); every column is limited to MAX_SLOPE_DEG from
vertical (no supports). The wall is offset sideways in each layer (what the slicer sees), so it is
one line wide however steep the surface is. Two lines along the petal edges show them as dark
outlines with the light on; two lines also at the foot on the bed and around the mount.
Outputs: export/NAME.stl (mm, print orientation), NAME.blend, renders/*.jpg (lamp orientation).
"""

import argparse
import json
import math
import os
import sys
import time

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import treelib  # noqa: E402

VERSION = 1   # bump for a new version: outputs get a new name, older versions stay (VERSIONS.md)
NAME = f"rose-lampshade-v{VERSION}"

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--height", type=float, default=150.0, help="length of the corolla = print height, mm")
ap.add_argument("--hole", type=float, default=29.5, help="mounting hole, mm: 29.5 = UK B22 lampholder shade ring; 42 = E27")
ap.add_argument("--body", type=float, default=108.0, help="outer diameter of the bloom where the cup ends, mm (grows if the bulb needs it)")
ap.add_argument("--rim-widen", type=float, default=10.0, help="the bloom widens by this (diameter) from the cup to the rim, mm")
ap.add_argument("--waist", type=float, default=6.0, help="the bloom draws in by this (diameter) between the cup and the rim, like a rose bud, mm")
ap.add_argument("--cup", type=float, default=58.0, help="height of the cup from the hole to the full width, mm")
ap.add_argument("--petals", type=int, default=13, help="number of petals")
ap.add_argument("--divergence", type=float, default=137.508, help="angle between one petal and the next (golden angle), degrees")
ap.add_argument("--petal-width", type=float, default=38.0, help="half angle of a petal where it is widest, degrees")
ap.add_argument("--petal-step", type=float, default=1.4, help="each petal lies this far inside the one before, mm")
ap.add_argument("--petal-start", type=float, default=12.0, help="height above the mount where the outermost petal starts, mm")
ap.add_argument("--petal-emerge", type=float, default=0.035, help="part of a petal's length in which it rises out of the mount")
ap.add_argument("--petal-claw", type=float, default=0.55, help="width of a petal at its base, part of its widest width")
ap.add_argument("--petal-rise", type=float, default=1.0, help="each inner petal starts this much higher, mm")
ap.add_argument("--cupping", type=float, default=3.0, help="how much a petal bulges out across its width, mm")
ap.add_argument("--flare", type=float, default=6.0, help="petal tips roll outward at the rim (edges more than the middle), mm")
ap.add_argument("--edge-curl", type=float, default=7.0, help="petal margins roll outward (more toward the tip), mm")
ap.add_argument("--veins", type=float, default=0.12, help="depth of the fine grooves fanning out on each petal, mm")
ap.add_argument("--sepals", type=int, default=0, help="sepals on the outside of the bloom (0: the bottom is petals only)")
ap.add_argument("--sepal-length", type=float, default=64.0, help="mm along the bloom from the mount")
ap.add_argument("--sepal-width", type=float, default=11.0, help="half angle of a sepal at its widest, degrees")
ap.add_argument("--wall", type=float, default=0.5, help="one printed line (0.4 mm nozzle), mm")
ap.add_argument("--wall-thick", type=float, default=1.0, help="two printed lines, mm")
ap.add_argument("--edge-band", type=float, default=0.9, help="two-line band along every petal edge, mm (0 = none)")
ap.add_argument("--mount", type=float, default=12.0, help="two-line wall from the hole up to this height, mm")
ap.add_argument("--foot", type=float, default=1.5, help="two-line wall at the rim on the bed, mm")
ap.add_argument("--edge-soft", type=float, default=0.8, help="petal edges are rounded over this width, mm: a sharp step makes the slicer draw thin tongues")
ap.add_argument("--max-slope-deg", type=float, default=58.0, help="max overhang from vertical (70 deg printed fine)")
ap.add_argument("--bulb", type=float, default=80.0, help="bulb diameter, mm (G80 globe)")
ap.add_argument("--bulb-center", type=float, default=78.0, help="bulb centre above the mount, mm")
ap.add_argument("--bulb-clearance", type=float, default=8.0, help="min gap from the bulb to the wall, mm")
ap.add_argument("--light", type=float, default=40.0, help="diameter of the glowing part of the bulb (a sphere), mm")
ap.add_argument("--light-center", type=float, default=62.0, help="height of its centre above the mount, mm (small globe bulb on a B22 holder)")
ap.add_argument("--light-from", type=float, default=14.0, help="the light must reach every point of the inside wall above this height, mm")
ap.add_argument("--rim-opening", type=float, default=86.0, help="min inner diameter of the open top (the bulb goes in there), mm")
ap.add_argument("--n-theta", type=int, default=900)
ap.add_argument("--dz", type=float, default=0.5)
ap.add_argument("--render", default="day,night,detail", help="comma list or 'none'")
ap.add_argument("--samples", type=int, default=96)
ap.add_argument("--res", default="1000x1333")
ap.add_argument("--no-save", action="store_true")
a = ap.parse_args(argv)
t0 = time.time()
report = {"version": VERSION}

# ---------------------------------------------------------------- grid (print orientation)
H = a.height
NT = a.n_theta
NZ = int(round(H / a.dz))
dz = H / NZ
z = np.linspace(0.0, H, NZ + 1)          # print height: 0 = rim on the bed
u = H - z                                # height in the lamp: 0 = mount
th = np.arange(NT) * 2 * np.pi / NT
U, TH = np.meshgrid(u, th, indexing="ij")
rh = a.hole / 2
wrap, sst = treelib.wrap, treelib.sstep


def body(uu, Rb):
    """Outline of the bloom: a cup from the mount (hole + two lines) to Rb, then a slow widening."""
    r0 = rh + a.wall_thick
    cup = np.clip(uu / a.cup, 0, 1)
    over = np.clip((uu - a.cup) / (H - a.cup), 0, 1)
    return (r0 + (Rb - r0) * np.sin(np.pi / 2 * cup) - a.waist / 2 * np.sin(np.pi * over ** 0.8)
            + a.rim_widen / 2 * over ** 3)


def petals(Rb):
    """Radius field and, per cell, which petal (or -1 hip, -2 sepal) makes the outside."""
    R = body(U, Rb)
    # under the petals: the innermost layer, so every petal shows down to the mount
    hip = R - (3 * a.petal_step + 0.8) * sst((U - a.mount) / 12.0)
    r = hip.copy()
    owner = np.full(U.shape, -1)
    for k in range(a.petals):                 # outermost first
        phi = math.radians(k * a.divergence)
        u0 = a.petal_start + k * a.petal_rise
        s = (U - u0) / (H - u0)                # 0 where the petal starts, 1 at the rim
        sc = np.clip(s, 0, 1)
        # obovate: a narrow claw at the base, widest at about 3/4, a little narrower at the tip
        half = math.radians(a.petal_width) * (a.petal_claw + (1 - a.petal_claw) * np.sin(np.pi / 2 * np.clip(sc / 0.74, 0, 1)) ** 0.8)
        half = half * (1 - 0.2 * sst((sc - 0.82) / 0.18))
        q = wrap(TH - phi) / half
        inside = (s >= 0) & (np.abs(q) < 1)
        tip = sst((sc - 0.6) / 0.4)
        p = (R - k * a.petal_step
             + a.cupping * (1 - q ** 2) * np.minimum(1, sc * 12)
             + a.flare * tip * (0.3 + 0.7 * q ** 4)
             + a.edge_curl * np.abs(q) ** 4 * sst((sc - 0.5) / 0.5) ** 1.5
             - a.veins * (0.5 + 0.5 * np.cos(q * np.pi * 9)) * (1 - q ** 2) * np.minimum(1, sc * 3))
        p = hip + (p - hip) * sst(s / a.petal_emerge)   # each petal grows out of the mount
        win = inside & (p > r)
        r = np.where(win, p, r)
        owner = np.where(win, k, owner)
    for m in range(a.sepals):                 # sepals lie on the outside of the bloom, 2/5 spiral
        psi = math.radians(m * 144.0 + 17.0)
        s = (U - 2.0) / a.sepal_length
        sc = np.clip(s, 0, 1)
        half = math.radians(a.sepal_width) * np.sin(np.pi * np.clip(sc, 0, 1) ** 0.7) * (1 - sc) ** 0.35
        q = wrap(TH - psi) / np.maximum(half, 1e-6)
        inside = (s > 0) & (s < 1) & (np.abs(q) < 1)
        lift = (1.6 + 0.5 * (1 - np.abs(q)) ** 3) * np.minimum(1, sc * 6) * np.minimum(1, (1 - sc) * 8 + 0.3)
        r = np.where(inside, r + lift, r)
        owner = np.where(inside, -2, owner)
    return r, owner


smax = math.tan(math.radians(a.max_slope_deg))


def build(Rb):
    raw, owner = petals(Rb)
    mm_col = Rb * 2 * np.pi / NT
    r = treelib.blur_grid(raw, a.edge_soft, mm_col, dz)      # crisp edges, but no knife edges
    r = treelib.limit_slope(r, smax, int(math.ceil(float(np.ptp(r)) / (smax * dz))) + 1, dz)
    return raw, r, owner


def thickness(r, owner, Rb):
    mm_col = Rb * 2 * np.pi / NT
    tk = np.full(r.shape, a.wall)
    if a.edge_band > 0:                       # where one petal ends on another
        e = np.zeros(r.shape, bool)
        # only real steps (one petal ending on another), not where two petals meet at the same height
        ch = (owner != np.roll(owner, -1, 1)) & (np.abs(np.roll(r, -1, 1) - r) > 0.5)
        e |= ch | np.roll(ch, 1, 1)
        cv = (owner[1:] != owner[:-1]) & (np.abs(r[1:] - r[:-1]) > 0.5)
        e[1:] |= cv
        e[:-1] |= cv
        e &= (owner != -1) | np.roll(owner != -1, 1, 1)
        band = treelib.blur_grid(e.astype(float), a.edge_band / 2.5, mm_col, dz) > 0.12
        tk = np.where(band, a.wall_thick, tk)
    tk = np.where(z[:, None] < a.foot, a.wall_thick, tk)
    tk = np.where(U < a.mount, a.wall_thick, tk)
    # grow only as fast as the inner surface may lean (never a ledge under a thicker part)
    return treelib.limit_thickness_growth(tk, r, dz, a.max_slope_deg - 3, a.wall)


def slope_deg(r):
    rz = np.diff(r, axis=0) / dz
    rth = (np.roll(r, -1, axis=1) - r)[:-1] / (r[:-1] * (2 * np.pi / NT))
    return np.degrees(np.arcsin(np.abs(rz) / np.sqrt(1 + rth ** 2 + rz ** 2)))


def offset_inward(r, tk, Rb):
    """Inner outline of each layer: the outer one moved inward by tk, square to a slightly smoothed
    outline (so the offset cannot fold over itself in the corners where one petal meets the next)."""
    X, Y = r * np.cos(TH), r * np.sin(TH)
    rs = treelib.blur_grid(r, 1.2, Rb * 2 * np.pi / NT, dz)
    Xs, Ys = rs * np.cos(TH), rs * np.sin(TH)
    tx = np.roll(Xs, -1, 1) - np.roll(Xs, 1, 1)
    ty = np.roll(Ys, -1, 1) - np.roll(Ys, 1, 1)
    n = np.hypot(tx, ty) + 1e-12
    nx, ny = ty / n, -tx / n                  # outward normal of a counter-clockwise outline
    return X, Y, X - tk * nx, Y - tk * ny


bulb_r = a.bulb / 2
bulb_rows = np.abs(U - a.bulb_center) < bulb_r
need = np.where(bulb_rows, np.sqrt(np.clip(bulb_r ** 2 - (U - a.bulb_center) ** 2, 0, None)) + a.bulb_clearance, 0)[:, 0]
Rb = a.body / 2
for _ in range(12):                           # widen the bloom until the bulb fits with its clearance
    raw, r, owner = build(Rb)
    tk = thickness(r, owner, Rb)
    X, Y, Xi, Yi = offset_inward(r, tk, Rb)
    inner = np.hypot(Xi, Yi).min(1)
    gap = float((inner - need)[bulb_rows[:, 0]].min())
    rim = 2 * float(inner[0])
    if gap >= 0 and rim >= a.rim_opening:
        break
    Rb += max(-gap, (a.rim_opening - rim) / 2, 0) + 0.5
report["body_diameter_mm"] = round(2 * Rb, 1)
report["bulb_gap_mm"] = round(gap + a.bulb_clearance, 2)
report["rim_opening_mm"] = round(rim, 1)
report["hole_mm"] = round(2 * float(np.hypot(Xi[-1], Yi[-1]).min()), 2)
ang = slope_deg(r)
report["overhang_before_deg"] = round(float(slope_deg(raw).max()), 1)
report["overhang_max_deg"] = round(float(ang.max()), 1)
report["max_diameter_mm"] = round(2 * float(r.max()), 1)
report["rim_outer_diameter_mm"] = round(2 * float(r[0].mean()), 1)
wgt = r / r.mean()                                # cells are wider where the bloom is wider
report["two_line_area_pct"] = round(float(((tk > (a.wall + a.wall_thick) / 2) * wgt).mean() * 100), 1)
report["filament_extra_pct"] = round(float(((tk - a.wall) * wgt).sum() / (a.wall * wgt.sum()) * 100), 1)
# inner outline folding over itself (would confuse the slicer)
dxo, dyo = np.roll(X, -1, 1) - X, np.roll(Y, -1, 1) - Y
dxi, dyi = np.roll(Xi, -1, 1) - Xi, np.roll(Yi, -1, 1) - Yi
report["inner_folds"] = int(((dxo * dxi + dyo * dyi) < 0).sum())
report["petals"], report["sepals"] = a.petals, a.sepals


def lit_by_sphere(rin):
    """Which cells of the inside wall see the glowing sphere directly (some point of it, not only its
    centre). Per column the wall is a profile r(u) in the plane through the axis; from a point S of the
    sphere a wall point P is visible when no wall point between them comes closer to the axis than the
    straight line S-P, i.e. the slope (r - xs) / |u - us| never drops below P's on the way from S to P."""
    lit = np.zeros(rin.shape, bool)
    order_up = np.argsort(u)                  # rows by height in the lamp
    for phi in np.linspace(0, 2 * np.pi, 24, endpoint=False):
        xs, us = a.light / 2 * math.sin(phi), a.light_center + a.light / 2 * math.cos(phi)
        for side in (1, -1):                  # wall above and below the point of the sphere
            rows = [i for i in order_up[::side] if side * (u[i] - us) > 0.01]
            if not rows:
                continue
            g = (rin[rows] - xs) / (side * (u[rows][:, None] - us))
            run = np.minimum.accumulate(g, axis=0)
            prev = np.vstack([np.full((1, g.shape[1]), np.inf), run[:-1]])
            lit[rows] |= g <= prev + 1e-3
    return lit


rin = np.hypot(Xi, Yi)
lit = lit_by_sphere(rin)
need_lit = (U >= a.light_from)
dark = need_lit & ~lit
report["light_reaches_pct"] = round(float(100 - dark.sum() / need_lit.sum() * 100), 2)
if dark.any():
    report["dark_heights_mm"] = [round(float(u[i]), 1) for i in sorted(set(np.nonzero(dark)[0].tolist()))][:40]
    raise SystemExit("the light does not reach the whole wall: " + json.dumps(report))

# ---------------------------------------------------------------- mesh: outer + inner wall, rims
MM = 0.001
Zg = np.repeat(z[:, None], NT, 1)
O = np.stack([X, Y, Zg], -1).reshape(-1, 3)
I_ = np.stack([Xi, Yi, Zg], -1).reshape(-1, 3)
verts = np.concatenate([O, I_])
NO = O.shape[0]
ii, jj = np.meshgrid(np.arange(NZ), np.arange(NT), indexing="ij")
ii, jj = ii.ravel(), jj.ravel()
j1 = (jj + 1) % NT
o = lambda i, j: i * NT + j                    # noqa: E731
quads = [np.stack([o(ii, jj), o(ii, j1), o(ii + 1, j1), o(ii + 1, jj)], -1),            # outside
         NO + np.stack([o(ii, jj), o(ii + 1, jj), o(ii + 1, j1), o(ii, j1)], -1)]        # inside
jr = np.arange(NT)
jr1 = (jr + 1) % NT
quads.append(np.stack([o(0, jr), NO + o(0, jr), NO + o(0, jr1), o(0, jr1)], -1))       # rim on the bed
quads.append(np.stack([o(NZ, jr), o(NZ, jr1), NO + o(NZ, jr1), NO + o(NZ, jr)], -1))   # edge of the hole
quads = np.concatenate(quads)
tris = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])

os.makedirs(os.path.join(HERE, "export"), exist_ok=True)
stl = os.path.join(HERE, "export", NAME + ".stl")
p0, p1, p2 = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
nrm = np.cross(p1 - p0, p2 - p0)
nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
rec = np.zeros(len(tris), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
rec["n"], rec["v"] = nrm, np.stack([p0, p1, p2], 1)
with open(stl, "wb") as f:
    f.write(NAME.encode().ljust(80, b" "))
    f.write(np.uint32(len(tris)).tobytes())
    f.write(rec.tobytes())
report["triangles"] = int(len(tris))
report["stl_mb"] = round(os.path.getsize(stl) / 1e6, 1)
down = (nrm[:, 2] < 0) & (np.minimum(np.minimum(p0[:, 2], p1[:, 2]), p2[:, 2]) > 0.05)
tilt = np.degrees(np.arcsin(np.clip(-nrm[:, 2], 0, 1)))
area = np.linalg.norm(np.cross(p1 - p0, p2 - p0), axis=1) / 2
report["mesh_overhang_area_over_60deg_pct"] = round(float(area[down & (tilt > 60)].sum() / area.sum() * 100), 3)
report["filament_g_estimate"] = round(float(area[: len(area) // 2].sum() / 2 * 0 + (tk.mean() * (2 * np.pi * r.mean()) * H) / 1000 * 1.2), 1)

# ---------------------------------------------------------------- scene (lamp orientation: mount at the bottom)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"
rv = verts.copy()
rv[:, 1] *= -1                                  # turned over: 180 deg about X
rv[:, 2] = H - rv[:, 2]
me = bpy.data.meshes.new("Lampshade")
me.vertices.add(len(rv))
me.vertices.foreach_set("co", (rv * MM).ravel())
me.loops.add(len(quads) * 4)
me.loops.foreach_set("vertex_index", quads.ravel())
me.polygons.add(len(quads))
me.polygons.foreach_set("loop_start", np.arange(0, len(quads) * 4, 4))
me.update(calc_edges=True)
me.validate()
me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
thick = np.concatenate([tk.ravel(), tk.ravel()])
at = me.attributes.new("thick", "FLOAT", "POINT")
at.data.foreach_set("value", np.clip((thick - a.wall) / max(a.wall_thick - a.wall, 1e-6), 0, 1))
shell = bpy.data.objects.new("Lampshade", me)
sc.collection.objects.link(shell)


def mat(name, base, rough=0.5, metal=0.0, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    bsdf.inputs["Base Color"].default_value = (*base, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*emit[0], 1)
        bsdf.inputs["Emission Strength"].default_value = emit[1]
    return m, nt, bsdf, out


def silk_red_black():
    """Silk PLA, dual colour (black and red side by side in the filament): the colours swirl along
    the layer lines and change slowly around the print; glossy; only the red half lets light through."""
    m, nt, bsdf, out = mat("Silk PLA black-red", (0.5, 0.03, 0.04), rough=0.32)
    n, link = nt.nodes, nt.links
    bsdf.inputs["Coat Weight"].default_value = 0.25
    bsdf.inputs["Coat Roughness"].default_value = 0.2
    bsdf.inputs["Anisotropic"].default_value = 0.6      # silk sheen along the layer lines
    tc = n.new("ShaderNodeTexCoord")
    sq = n.new("ShaderNodeMapping")                      # streaks: long around, short up the print
    sq.inputs["Scale"].default_value = (28, 28, 220)
    link.new(tc.outputs["Object"], sq.inputs["Vector"])
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 3
    nz.inputs["Distortion"].default_value = 0.6
    link.new(sq.outputs["Vector"], nz.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.40, 0.62
    ramp.color_ramp.elements[0].color = (0.012, 0.01, 0.012, 1)
    ramp.color_ramp.elements[1].color = (0.55, 0.025, 0.035, 1)
    link.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    link.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    wave = n.new("ShaderNodeTexWave")          # layer lines every 0.1 mm
    wave.wave_type, wave.bands_direction = "BANDS", "Z"
    wave.inputs["Scale"].default_value = 2 * math.pi / (10 * 0.0001)
    wave.inputs["Distortion"].default_value = 0
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.00003
    link.new(tc.outputs["Object"], wave.inputs["Vector"])
    link.new(wave.outputs["Fac"], bump.inputs["Height"])
    link.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    tr = n.new("ShaderNodeBsdfTranslucent")    # light through the red half only
    tr.inputs["Color"].default_value = (1.0, 0.08, 0.05, 1)
    ms = n.new("ShaderNodeMixShader")
    att = n.new("ShaderNodeAttribute")
    att.attribute_name = "thick"
    mr = n.new("ShaderNodeMapRange")           # two lines let through much less light
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.35, 0.06
    red = n.new("ShaderNodeSeparateColor")
    link.new(ramp.outputs["Color"], red.inputs["Color"])
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    link.new(att.outputs["Fac"], mr.inputs["Value"])
    link.new(mr.outputs["Result"], mul.inputs[0])
    red_k = n.new("ShaderNodeMath")
    red_k.operation = "MULTIPLY"
    red_k.inputs[1].default_value = 1.8                  # 0 where black, about 1 where red
    link.new(red.outputs["Red"], red_k.inputs[0])
    link.new(red_k.outputs["Value"], mul.inputs[1])
    link.new(mul.outputs["Value"], ms.inputs["Fac"])
    link.new(bsdf.outputs["BSDF"], ms.inputs[1])
    link.new(tr.outputs["BSDF"], ms.inputs[2])
    link.new(ms.outputs["Shader"], out.inputs["Surface"])
    return m


shell.data.materials.append(silk_red_black())
brass, *_ = mat("Brass", (0.78, 0.58, 0.32), rough=0.28, metal=1.0)
black, *_ = mat("Bakelite", (0.015, 0.015, 0.015), rough=0.35)
glass, _, glass_bsdf, _ = mat("Bulb", (0.95, 0.95, 0.93), rough=0.4, emit=((1.0, 0.72, 0.42), 0.0))


def cyl(name, r_mm, z0, z1, m, verts=96):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r_mm * MM, depth=(z1 - z0) * MM, location=(0, 0, (z0 + z1) / 2 * MM))
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return ob


cyl("Pole", 8, -900, -28, brass)
cyl("Lampholder body", 17, -30, -2, black)               # UK B22 bayonet lampholder under the cone
cyl("Lampholder skirt", 14.2, -2, 22, black)
cyl("Shade ring", 19.5, 4, 7, black)
cyl("Bulb cap B22", 11, 22, 34, brass)
cyl("Bulb neck", 12, 34, a.light_center - a.light / 2 * 0.85, glass)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=a.light / 2 * MM, location=(0, 0, a.light_center * MM))
bulb = bpy.context.object
bulb.name = "Light (glowing sphere)"
bulb.data.materials.append(glass)
bpy.ops.object.shade_smooth()

world = bpy.data.worlds.new("World")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
target = bpy.data.objects.new("Target", None)
sc.collection.objects.link(target)


def area_light(name, loc, size, energy, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.size, ld.energy, ld.color = size, energy, color
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    ob.location = loc
    c = ob.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
    return ld


key = area_light("Key", (-0.55, -0.4, 0.32), 0.35, 40)
rim_l = area_light("Rim", (0.45, 0.55, 0.35), 0.4, 30, (1.0, 0.97, 0.92))
fill = area_light("Fill", (0.6, -0.5, 0.05), 0.6, 8)
pd = bpy.data.lights.new("Bulb light", "POINT")
pd.color = (1.0, 0.8, 0.6)
pob = bpy.data.objects.new("Bulb light", pd)
sc.collection.objects.link(pob)
pob.location = (0, 0, a.light_center * MM)
pd.shadow_soft_size = a.light / 2 * MM                 # the light is a sphere, not a point
cam_d = bpy.data.cameras.new("Camera")
cam_d.lens = 85
cam = bpy.data.objects.new("Camera", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
cc = cam.constraints.new("TRACK_TO")
cc.target, cc.track_axis, cc.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"


def place_cam(dist, az, el, tz):
    target.location = (0, 0, tz * MM)
    cam.location = (dist * math.cos(math.radians(el)) * math.cos(math.radians(az)),
                    dist * math.cos(math.radians(el)) * math.sin(math.radians(az)),
                    tz * MM + dist * math.sin(math.radians(el)))


def setup(mode):
    if mode in ("day", "detail", "side"):
        bg.inputs["Color"].default_value = (0.62, 0.63, 0.65, 1)
        bg.inputs["Strength"].default_value = 0.42
        key.energy, rim_l.energy, fill.energy, pd.energy = 30, 24, 6, 0
        sc.view_settings.exposure = -0.1
        glass_bsdf.inputs["Emission Strength"].default_value = 0
    else:
        bg.inputs["Color"].default_value = (0.05, 0.055, 0.07, 1)
        bg.inputs["Strength"].default_value = 0.25
        key.energy, rim_l.energy, fill.energy, pd.energy = 0, 1.2, 0, 8.0
        sc.view_settings.exposure = 1.0
        glass_bsdf.inputs["Emission Strength"].default_value = 30
    if mode == "detail":
        place_cam(0.34, -70, 22, 110)
    elif mode == "top":
        place_cam(0.6, -80, 70, 90)
    elif mode == "side":
        place_cam(0.75, 20, 8, 75)
    else:
        place_cam(0.75, -55, 24, 70)


w, h = (int(v) for v in a.res.split("x"))
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Punchy"
except TypeError:
    pass
os.makedirs(os.path.join(HERE, "renders"), exist_ok=True)


def web_jpg(src, dst, max_side, quality=82):
    im = bpy.data.images.load(src)
    w0, h0 = im.size
    s = min(1.0, max_side / max(w0, h0))
    im.scale(max(1, round(w0 * s)), max(1, round(h0 * s)))
    im.file_format = "JPEG"
    im.save(filepath=dst, quality=quality)
    bpy.data.images.remove(im)


for mode in ([] if a.render == "none" else a.render.split(",")):
    setup(mode)
    t1 = time.time()
    tmp = os.path.join(HERE, "renders", f"{mode}.tmp.png")
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    web_jpg(tmp, os.path.join(HERE, "renders", f"{mode}.jpg"), 800)
    if mode == "day":
        web_jpg(tmp, os.path.join(HERE, "renders", "preview.jpg"), 480, 80)
    os.remove(tmp)
    report[f"render_{mode}_s"] = round(time.time() - t1)
setup("day")
if not a.no_save:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, NAME + ".blend"), compress=True)
report["total_s"] = round(time.time() - t0)
print("REPORT " + json.dumps(report))
