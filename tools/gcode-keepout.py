# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Fail if a travel move crosses a keep-out area of the model (e.g. the slot of the fit test).

    python3 -I tools/gcode-keepout.py file.gcode model.stl keepout.json

keepout.json: {"polygon": [[x, y], ...] in model coordinates, "z_min": mm, "stl_min_xy": [x, y]}.
The model's position on the bed is found from the extruded lines (without skirt and purge line):
their lowest X and Y match the model's lowest X and Y. A travel is a G0, or a G1 that moves in
X/Y without adding filament; above z_min (the layers higher than it) none of them may touch the polygon.
"""
import json, re, sys

gcode, stl, kp = sys.argv[1:4]
K = json.load(open(kp))
poly = [tuple(p) for p in K["polygon"]]
moves, x, y, z, e, typ, body = [], 0.0, 0.0, 0.0, 0.0, None, False
minx = miny = 1e9
for n, line in enumerate(open(gcode, errors="replace"), 1):
    if line.startswith(";LAYER:"): body = True
    elif line.startswith(";TYPE:"): typ = line[6:].strip()
    code = line.split(";")[0].strip()
    if not code.startswith(("G0", "G1")):
        if code.startswith("G92"):
            m = re.search(r"E([-0-9.]+)", code); e = float(m.group(1)) if m else e
        continue
    d = {k: float(v) for k, v in re.findall(r"([XYZEF])([-0-9.]+)", code)}
    nx, ny, nz, ne = d.get("X", x), d.get("Y", y), d.get("Z", z), d.get("E", e)
    if body and (nx, ny) != (x, y):
        extr = ne > e + 1e-6 and code.startswith("G1")
        if extr and typ != "SKIRT":
            minx, miny = min(minx, x, nx), min(miny, y, ny)
        if not extr:
            moves.append((n, x, y, nx, ny, nz))
    x, y, z, e = nx, ny, nz, ne
dx, dy = minx - K["stl_min_xy"][0], miny - K["stl_min_xy"][1]
P = [(px + dx, py + dy) for px, py in poly]

def inside(px, py):
    c = False
    for (x1, y1), (x2, y2) in zip(P, P[1:] + P[:1]):
        if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c

def cross(a, b, c, d):
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0

bad = []
for n, x1, y1, x2, y2, zz in moves:
    if zz <= K["z_min"] + 1e-6:                  # layers up to z_min (the floor) may cross
        continue
    if inside(x1, y1) or inside(x2, y2) or any(cross((x1, y1), (x2, y2), p, q) for p, q in zip(P, P[1:] + P[:1])):
        bad.append((n, zz))
name = gcode.split("/")[-1]
if bad:
    print("%s: %d travel moves cross the keep-out area (first at lines %s)" % (name, len(bad), ", ".join("%d (z %.2f)" % b for b in bad[:5])))
    sys.exit(1)
print("%s: keep-out OK (%d travel moves above z %.1f, none crosses it; model at bed offset %.1f, %.1f)" % (
    name, sum(1 for m in moves if m[5] >= K["z_min"]), K["z_min"], dx, dy))
