# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Test tower for thin single-line walls (the way the lamp shades print): one STL, any setting per level.

    .venv/bin/python tools/test-tower.py --values 2,3,4,5,6,7,8 --key retraction_mm \
        --out models/<m>/export/<m>-v1.stl --levels models/<m>/export/levels.json --title "retraction tower v1"

Used by models/retraction-tower (and later towers); models/temperature-tower/generate.py is the
same geometry, kept as it was for its v1. A thin-walled tube (one 0.5 mm line) on a solid round
plate, split into levels; the slicer step changes one setting per level (tools/gcode-temps.py,
tools/gcode-retract.py). Every level has the same test features:
  front  the level's value, raised 7-segment digits (also a 2-line thickness test)
  right  a bump that leans out at 35 degrees (the lamp's limit)
  left   a bump that leans out at 45 degrees
  back   two short stripes that are two lines thick (like the lamp's dark fissures),
         between two free-standing pins (travel moves across air -> stringing test)
"""
import argparse, json, os, struct
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--values", required=True, help="the value of each level (whole numbers, shown on the front), bottom first")
ap.add_argument("--key", required=True, help="name of the value in levels.json, e.g. temp_C or retraction_mm")
ap.add_argument("--out", required=True, help="STL path")
ap.add_argument("--levels", required=True, help="levels.json path (heights of the levels, read by the G-code tools)")
ap.add_argument("--title", default="test tower", help="STL header text")
ap.add_argument("--level", type=float, default=7.0, help="level height, mm")
ap.add_argument("--radius", type=float, default=18.0, help="tube outer radius, mm")
ap.add_argument("--wall", type=float, default=0.5, help="single line wall, mm")
ap.add_argument("--thick", type=float, default=1.0, help="two-line wall of the stripes and digits, mm")
ap.add_argument("--plate", type=float, default=1.2, help="base plate thickness, mm")
a = ap.parse_args()
temps = [int(t) for t in a.values.split(",")]
R, W, PL, LV = a.radius, a.wall, a.plate, a.level
H = PL + LV * len(temps)
NT, DZ = 600, 0.2
th = np.linspace(-np.pi, np.pi, NT, endpoint=False)          # 0 = +X (right), pi/2 = +Y (back)
z = np.arange(0.0, H + 1e-9, DZ); NZ = len(z)
TH, Z = np.meshgrid(th, z, indexing="ij")                       # (NT, NZ)
tan35, tan45 = np.tan(np.radians(35)), np.tan(np.radians(45))

def ang_window(c, half):                                        # raised cosine around angle c
    d = np.angle(np.exp(1j * (TH - c)))
    return np.where(np.abs(d) < half, 0.5 + 0.5 * np.cos(np.pi * d / half), 0.0)

def tent(s, s0, s1, slope):                                     # up at slope, then down at slope
    mid = (s0 + s1) / 2
    return np.clip(np.minimum(s - s0, s1 - s) * slope, 0, (mid - s0) * slope)

r_out = np.full((NT, NZ), R)
thick = np.full((NT, NZ), W)
level = np.clip(((Z - PL) // LV).astype(int), 0, len(temps) - 1)
s = np.where(Z >= PL, Z - PL - level * LV, -1.0)                 # height inside the level

# bumps: right 35 deg, left 45 deg (amplitude follows from the slope)
r_out += ang_window(0.0, np.radians(22)) * tent(s, 1.0, 6.0, tan35)
r_out += ang_window(np.pi, np.radians(22)) * tent(s, 1.0, 6.0, tan45)

# back: two vertical two-line stripes, 3 mm wide, thickened inward
u_back = R * np.angle(np.exp(1j * (TH - np.pi / 2)))
stripe = ((np.abs(u_back + 4.0) < 1.5) | (np.abs(u_back - 4.0) < 1.5)) & (s >= 1.0) & (s <= 6.0)

# front: digits, 7 segments, raised outward by (thick - wall)
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
       "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
DW, DH, ST, GAP = 3.0, 5.0, 0.9, 1.2                             # digit width, height, stroke, gap
u_front = R * np.angle(np.exp(1j * (TH + np.pi / 2)))           # increases to the viewer's right
digits = np.zeros((NT, NZ), bool)
for k, t in enumerate(temps):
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
r_out += np.where(digits, a.thick - W, 0.0)
thick = np.where(stripe | digits, a.thick, thick)

# undersides of digits and stripes lean at most 35 deg (slope limit, growing from below)
def limit_up(f, sign, slope):                                   # sign +1: f may not grow faster upward
    f = f.copy()
    for j in range(1, NZ):
        f[:, j] = np.minimum(f[:, j], f[:, j - 1] + slope * DZ) if sign > 0 else np.maximum(f[:, j], f[:, j - 1] - slope * DZ)
    return f
bumps = r_out - np.where(digits, a.thick - W, 0.0)             # the bumps are exact already
r_out = bumps + limit_up(np.where(digits, a.thick - W, 0.0), +1, tan35)   # digits get a 35 deg underside
r_in = limit_up(r_out - thick, -1, tan35)
r_in = np.minimum(r_in, r_out - W)

# ---- mesh: tube shell (outer, inner, bottom and top rings), plate, two pins
tris = []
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
    ring = np.stack([io[:, j], ii[:, j]], 1)                    # (NT, 2) -> quads around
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
pin_r, pin_at = 24.0, np.radians(25)
cyl(0, 0, 27.5, PL, 180)                                        # plate
for sgn in (-1, 1):
    cyl(pin_r * np.cos(np.pi / 2 + sgn * pin_at), pin_r * np.sin(np.pi / 2 + sgn * pin_at), 2.0, H, 48)
Vt = np.concatenate(V_all); Ft = np.concatenate(F_all)

out = os.path.abspath(a.out)
os.makedirs(os.path.dirname(out), exist_ok=True)
tri = Vt[Ft].astype(np.float32)
nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
rec = np.zeros(len(Ft), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
rec["n"], rec["v"] = nrm, tri
with open(out, "wb") as fh:
    fh.write(a.title.encode()[:80].ljust(80, b" ")); fh.write(struct.pack("<I", len(Ft))); fh.write(rec.tobytes())
slope_out = np.degrees(np.arctan(np.max(np.diff(r_out, axis=1)) / DZ))
slope_in = np.degrees(np.arctan(np.max(-np.diff(r_in, axis=1)) / DZ))
levels = [{a.key: t, "z_from_mm": round(PL + k * LV, 2), "z_to_mm": round(PL + (k + 1) * LV, 2)} for k, t in enumerate(temps)]
rep = {"stl": os.path.relpath(out, os.path.dirname(os.path.abspath(a.levels))), "height_mm": round(H, 2), "triangles": int(len(Ft)),
       "max_lean_out_deg": round(float(slope_out), 1), "max_inner_lean_deg": round(float(slope_in), 1),
       "two_line_area_pct": round(100 * float(np.mean(thick[:, z > PL] > W + 0.1)), 1), "levels": levels}
json.dump(rep, open(a.levels, "w"), indent=1)
print("REPORT", json.dumps(rep))
