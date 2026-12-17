# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Summarise a G-code file from Cura; with --no-support fail if it contains support.
   python3 tools/gcode-check.py [--no-support] file.gcode"""
import math, re, sys, collections
args = [a for a in sys.argv[1:] if not a.startswith("--")]
f = args[0]
info = {}; types = collections.Counter(); layers = 0; temps = []
sup = collections.defaultdict(lambda: [1e9, 0])
z = 0.0; typ = None; x = y = 0.0
for line in open(f, errors="replace"):
    if line.startswith(";TIME:"): info["time_s"] = int(float(line[6:]))
    elif line.startswith(";Filament used:"): info["filament"] = line.split(":", 1)[1].strip()
    elif line.startswith(";MAXZ:"): info["max_z_mm"] = float(line[6:])
    elif line.startswith(";LAYER:"): layers += 1
    elif line.startswith(";TYPE:"): typ = line[6:].strip(); types[typ] += 1
    elif line[:4] in ("M104", "M109", "M140", "M190") and len(temps) < 4: temps.append(line.strip())
    elif line.startswith(("G0", "G1")):
        d = {k: float(v) for k, v in re.findall(r"([XYZE])([-0-9.]+)", line.split(";")[0])}
        z = d.get("Z", z); x, y = d.get("X", x), d.get("Y", y)
        if typ and typ.startswith("SUPPORT") and "E" in d:
            k = (round(x / 10) * 10, round(y / 10) * 10); sup[k][0] = min(sup[k][0], z); sup[k][1] = max(sup[k][1], z)
t = info.get("time_s", 0)
print("%s: %d layers, %d h %02d min, %s, %.1f mm tall" % (f.split("/")[-1], layers, t // 3600, t % 3600 // 60, info.get("filament", "?"), info.get("max_z_mm", 0)))
print("  temperatures:", " ".join(temps))
print("  sections:", dict(types))
if types.get("SUPPORT", 0) or types.get("SUPPORT-INTERFACE", 0):
    print("  SUPPORT at (x, y, from z, to z):", sorted((k[0], k[1], round(v[0], 1), round(v[1], 1)) for k, v in sup.items())[:20])
    if "--no-support" in sys.argv:
        sys.exit("support found")
elif "--no-support" in sys.argv:
    print("  no support: OK")
