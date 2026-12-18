# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Change the retraction length and speed at given heights (retraction towers).
   python3 tools/gcode-retract.py in.gcode out.gcode levels.json [--speed 40]
levels.json: {"levels": [{"retraction_mm": 3, "z_from_mm": 1.2}, ...]} (bottom first).
Works on Cura G-code with absolute extrusion (M82): a retraction is a "G1 F.. E.." line without X/Y
whose E goes back; it is rewritten to go back by the level's length at --speed mm/s. The matching
un-retraction (E forward to where it was) is only sped up, since E is absolute. Layers below the
first level keep the first level's length. Also writes "M117 Retract <n> mm" at each level."""
import argparse, json, re
ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst"); ap.add_argument("levels")
ap.add_argument("--speed", type=float, default=40.0, help="retract and prime speed, mm/s")
ap.add_argument("--key", default="retraction_mm")
a = ap.parse_args()
levels = json.load(open(a.levels))["levels"]
F = "F%d" % round(a.speed * 60)
pure_e = re.compile(r"^G1 F[0-9.]+ E(-?[0-9.]+)\s*$")
lines = open(a.src, errors="replace").read().split("\n")
out, e, z, lvl, shown, n = [], 0.0, 0.0, 0, None, {}
def level_at(zz):
    k = 0
    for i, l in enumerate(levels):
        if zz >= l["z_from_mm"] - 1e-6: k = i
    return k
for ln in lines:
    code = ln.split(";")[0].strip()
    if code.startswith(("G0", "G1")):
        mz = re.search(r"Z([-0-9.]+)", code)
        if mz: z = float(mz.group(1)); lvl = level_at(z)
    if ln.startswith(";LAYER:") and lvl != shown:
        out.append(ln); out.append("M117 Retract %s mm" % levels[lvl][a.key]); shown = lvl; continue
    m = pure_e.match(code)
    if m:
        new_e = float(m.group(1))
        if new_e < e - 1e-6:                              # retraction
            d = float(levels[lvl][a.key])
            out.append("G1 %s E%.5f ; retract %s mm" % (F, e - d, levels[lvl][a.key]))
            n[lvl] = n.get(lvl, 0) + 1
            continue                                      # e stays: the prime returns to it
        out.append("G1 %s E%.5f" % (F, new_e)); e = new_e; continue
    if code.startswith("G92"):
        me = re.search(r"E([-0-9.]+)", code)
        if me: e = float(me.group(1))
    elif code.startswith(("G0", "G1")):
        me = re.search(r"E([-0-9.]+)", code)
        if me: e = float(me.group(1))
    out.append(ln)
open(a.dst, "w").write("\n".join(out))
for i, l in enumerate(levels):
    print("level %d from z %.1f mm: retract %s mm at %g mm/s, %d retractions" % (i, l["z_from_mm"], l[a.key], a.speed, n.get(i, 0)))
