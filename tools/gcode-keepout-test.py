# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Self-test of tools/gcode-keepout.py: a synthetic print with a slot; travels around it pass,
a travel across it (above the floor) must fail, one in the floor layer may pass.
    python3 -I tools/gcode-keepout-test.py"""
import json, os, subprocess, sys, tempfile

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gcode-keepout.py")
keep = {"z_min": 1.0, "polygon": [[2, 4], [18, 4], [18, 6], [2, 6]], "stl_min_xy": [0, 0]}

def gcode(cross_at):
    L = [";LAYER_COUNT:3", "G28", "G90", "M82", "G92 E0"]
    e = 0.0
    for i, z in enumerate((0.5, 1.0, 1.5)):
        L += [";LAYER:%d" % i, ";TYPE:WALL-OUTER", "G0 X100 Y100 Z%.1f" % z]
        for x, y in ((120, 100), (120, 110), (100, 110), (100, 100)):          # the U around the slot
            e += 1; L.append("G1 X%d Y%d E%.3f" % (x, y, e))
        if z == cross_at:
            L += ["G0 X110 Y101", "G0 X110 Y109", "G0 X101 Y109"]               # straight over the slot
        else:
            L += ["G0 X101 Y101", "G0 X101 Y109"]                               # around it, outside the slot
    return "\n".join(L) + "\n"

ok = True
with tempfile.TemporaryDirectory() as d:
    kp = os.path.join(d, "k.json"); json.dump(keep, open(kp, "w"))
    for name, cross, want in (("no crossing", None, 0), ("crossing in the floor layer", 1.0, 0), ("crossing above the floor", 1.5, 1)):
        g = os.path.join(d, "t.gcode"); open(g, "w").write(gcode(cross))
        r = subprocess.run([sys.executable, "-I", TOOL, g, "-", kp], capture_output=True, text=True)
        good = r.returncode == want and not r.stderr
        ok &= good
        print("%s %s (exit %d) %s" % ("ok  " if good else "FAIL", name, r.returncode, r.stderr.strip()[-200:]))
print("gcode-keepout: all checks passed" if ok else "gcode-keepout: FAILED")
sys.exit(0 if ok else 1)
