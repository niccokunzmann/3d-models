# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Minimal test tower for thin single-line walls (the way the lamp shades print): one setting per level.

    .venv/bin/python tools/test-tower.py --values 8,9,10,11,12,13,14 --key retraction_mm \
        --out models/<m>/export/<m>-v3-8-14mm.stl --levels models/<m>/export/levels.json --title "retraction tower v3"

Used by models/retraction-tower (v3 on) and models/temperature-tower (v2 on), now git tags only (the app makes the test prints); older versions used a
bigger tube with overhang bumps (see their git tags). Two towers, nothing else:
  tube  20 mm across, one 0.5 mm line thick, the level's value in raised 7-segment digits on the
        front (two lines thick: blobs where a line starts again show there)
  pin   6 mm across, solid (two lines and air), 12 mm behind the tube: every layer the nozzle
        travels to it and back (strings across the gap)
The slicer step changes one setting per level (tools/gcode-temps.py, tools/gcode-retract.py).
Overhangs are tested on their own (models/overhang-test).
"""
import argparse, json, os, struct
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--values", required=True, help="the value of each level (whole numbers, shown on the front), bottom first")
ap.add_argument("--key", required=True, help="name of the value in levels.json, e.g. temp_C or retraction_mm")
ap.add_argument("--out", required=True, help="STL path")
ap.add_argument("--levels", required=True, help="levels.json path (heights of the levels, read by the G-code tools)")
ap.add_argument("--title", default="test tower", help="STL header text")
ap.add_argument("--level", type=float, default=6.0, help="level height, mm")
ap.add_argument("--radius", type=float, default=10.0, help="tube outer radius, mm")
ap.add_argument("--wall", type=float, default=0.5, help="single line wall, mm")
ap.add_argument("--thick", type=float, default=1.0, help="two-line wall of the digits, mm")
ap.add_argument("--plate", type=float, default=1.2, help="base plate thickness, mm")
ap.add_argument("--pin-radius", type=float, default=3.0)
ap.add_argument("--gap", type=float, default=12.0, help="air between tube and pin, mm")
a = ap.parse_args()
vals = [int(t) for t in a.values.split(",")]
R, W, PL, LV = a.radius, a.wall, a.plate, a.level
H = PL + LV * len(vals)
NT, DZ = 400, 0.2
th = np.linspace(-np.pi, np.pi, NT, endpoint=False)          # 0 = +X (right), pi/2 = +Y (back)
z = np.arange(0.0, H + 1e-9, DZ); NZ = len(z)
TH, Z = np.meshgrid(th, z, indexing="ij")                       # (NT, NZ)
tan35 = np.tan(np.radians(35))

r_out = np.full((NT, NZ), R)
thick = np.full((NT, NZ), W)
level = np.clip(((Z - PL) // LV).astype(int), 0, len(vals) - 1)
s = np.where(Z >= PL, Z - PL - level * LV, -1.0)                 # height inside the level

# front: digits, 7 segments, raised outward by (thick - wall)
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
       "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
DW, DH, ST, GAP = 2.6, 4.0, 0.8, 0.9                             # digit width, height, stroke, gap
u_front = R * np.angle(np.exp(1j * (TH + np.pi / 2)))           # increases to the viewer's right
digits = np.zeros((NT, NZ), bool)
for k, t in enumerate(vals):
    txt = str(t); total = len(txt) * DW + (len(txt) - 1) * GAP
    for i, ch in enumerate(txt):
        x = u_front - (-total / 2 + i * (DW + GAP)); y = s - 1.0   # digit box: x 0..DW, y 0..DH
        inlv = (level == k) & (Z >= PL)
        hx = (x >= 0) & (x <= DW); vx_l = (x >= 0) & (x <= ST); vx_r = (x >= DW - ST) & (x <= DW)
        lo = (y >= 0) & (y <= DH / 2 + ST / 2); hi = (y >= DH / 2 - ST / 2) & (y <= DH)
        seg = {"a": hx & (y >= DH - ST) & (y <= DH), "d": hx & (y >= 0) & (y <= ST),
               "g": hx & (np.abs(y - DH / 2) <= ST / 2), "b": vx_r & hi, "c": vx_r & lo,
               "f": vx_l & hi, "e": vx_l & lo}
        for c in SEG[ch]:
            digits |= seg[c] & inlv
thick = np.where(digits, a.thick, thick)

# digits get a 35 deg underside (slope limit, growing from below)
def limit_up(f, slope):
    f = f.copy()
    for j in range(1, NZ):
        f[:, j] = np.minimum(f[:, j], f[:, j - 1] + slope * DZ)
    return f
r_out = R + limit_up(np.where(digits, a.thick - W, 0.0), tan35)
r_in = np.minimum(R - W, r_out - W)

# ---- mesh: tube shell (outer, inner, bottom and top rings), plate, pin
def grid_quads(idx, flip):
    a_, b_ = idx[:, :-1], np.roll(idx, -1, axis=0)[:, :-1]
    c_, d_ = np.roll(idx, -1, axis=0)[:, 1:], idx[:, 1:]
    t1 = np.stack([a_, b_, c_], -1).reshape(-1, 3); t2 = np.stack([a_, c_, d_], -1).reshape(-1, 3)
    t = np.concatenate([t1, t2]); return t[:, ::-1] if flip else t
co, ci = np.cos(TH), np.sin(TH)
Vo = np.stack([r_out * co, r_out * ci, Z], -1).reshape(-1, 3)
Vi = np.stack([r_in * co, r_in * ci, Z], -1).reshape(-1, 3)
V = np.concatenate([Vo, Vi]); n = NT * NZ
io = np.arange(n).reshape(NT, NZ); ii = io + n
F = [grid_quads(io, False), grid_quads(ii, True)]
for j, flip in ((0, True), (NZ - 1, False)):
    ring = np.stack([io[:, j], ii[:, j]], 1)
    F.append(grid_quads(ring, not flip))
V_all = [V]; F_all = [np.concatenate(F)]
def nverts(): return sum(len(v) for v in V_all)
def cyl(cx, cy, rr, h, seg=64):
    t = np.linspace(0, 2 * np.pi, seg, endpoint=False); b0 = nverts()
    bot = np.stack([cx + rr * np.cos(t), cy + rr * np.sin(t), np.zeros(seg)], 1)
    v = np.concatenate([bot, bot + [0, 0, h], [[cx, cy, 0], [cx, cy, h]]])
    f = []
    for k in range(seg):
        k2 = (k + 1) % seg
        f += [[k, k2, seg + k2], [k, seg + k2, seg + k], [2 * seg, k2, k], [2 * seg + 1, seg + k, seg + k2]]
    V_all.append(v); F_all.append(np.array(f) + b0)
pin_y = R + a.gap + a.pin_radius
cyl(0, 0, R + 1.5, PL, 160)                                     # plate under the tube
cyl(0, pin_y, a.pin_radius, H, 48)                               # pin
cyl(0, pin_y, a.pin_radius + 2.0, PL, 48)                        # its foot
Vt = np.concatenate(V_all); Ft = np.concatenate(F_all)

out = os.path.abspath(a.out)
os.makedirs(os.path.dirname(out), exist_ok=True)
tri = Vt[Ft].astype(np.float32)
nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
rec = np.zeros(len(Ft), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
rec["n"], rec["v"] = nrm, tri
with open(out, "wb") as fh:
    fh.write(a.title.encode()[:80].ljust(80, b" ")); fh.write(struct.pack("<I", len(Ft))); fh.write(rec.tobytes())
levels = [{a.key: t, "z_from_mm": round(PL + k * LV, 2), "z_to_mm": round(PL + (k + 1) * LV, 2)} for k, t in enumerate(vals)]
rep = {"stl": os.path.relpath(out, os.path.dirname(os.path.abspath(a.levels))), "height_mm": round(H, 2), "triangles": int(len(Ft)),
       "tube_mm": 2 * R, "pin_mm": 2 * a.pin_radius, "gap_mm": a.gap, "levels": levels}
json.dump(rep, open(a.levels, "w"), indent=1)
print("REPORT", json.dumps(rep))
