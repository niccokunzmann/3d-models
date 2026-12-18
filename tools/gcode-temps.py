# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Change the nozzle temperature at given heights (temperature towers).
   python3 tools/gcode-temps.py in.gcode out.gcode levels.json
levels.json: {"levels": [{"temp_C": 220, "z_from_mm": 1.2}, ...]} (bottom first). Inserts
"M104 S<t>" after the ;LAYER: line of the first layer at or above each z_from_mm (no waiting,
so no blob); the first level's temperature should be the slicing temperature."""
import json, re, sys
src, dst, lv = sys.argv[1:4]
levels = json.load(open(lv))["levels"]
lines = open(src, errors="replace").read().split("\n")
layer_z, cur = {}, None                      # layer index -> its print height
for ln in lines:
    if ln.startswith(";LAYER:"): cur = int(ln[7:])
    elif cur is not None and cur not in layer_z and ln.startswith(("G0", "G1")):
        m = re.search(r"Z([-0-9.]+)", ln.split(";")[0])
        if m: layer_z[cur] = float(m.group(1))
starts = {}
for k, l in enumerate(levels[1:], 1):
    cand = [i for i, zz in layer_z.items() if zz >= l["z_from_mm"] - 1e-6]
    if cand: starts[min(cand)] = l["temp_C"]
out = []
for ln in lines:
    out.append(ln)
    if ln.startswith(";LAYER:") and int(ln[7:]) in starts:
        t = starts[int(ln[7:])]
        out.append("M104 S%d ; temperature tower: %d C from here" % (t, t))
        out.append("M117 Tower %d C" % t)
open(dst, "w").write("\n".join(out))
for i in sorted(starts): print("layer %d (z %.2f mm): %d C" % (i, layer_z[i], starts[i]))
