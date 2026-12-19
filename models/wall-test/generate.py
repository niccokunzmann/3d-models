# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Wall test: how thick does a wall of 1, 2, 3, 4 lines really print?

    ../../.venv/bin/python generate.py --out export/wall-test-v1.stl

Four L-shaped walls on small plates. The model thickness of each is what the slicer lays down
for that many lines (outer lines 0.5 mm, inner lines 0.4 mm): 0.5, 1.0, 1.4, 1.8 mm. Measure each
L at half height on the leg along X (that is the Y thickness) and on the leg along Y. The number
in the corner is the line count.
"""
import argparse, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from calib_parts import box, fuse, text7, save

VERSION = 1
WALLS = [(1, 0.5), (2, 1.0), (3, 1.4), (4, 1.8)]      # lines, thickness mm
ap = argparse.ArgumentParser()
ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "export", "wall-test-v%d.stl" % VERSION))
a = ap.parse_args()

LEG, H, PL, PITCH = 15.0, 8.0, 0.6, 19.0
parts = []
for i, (lines, t) in enumerate(WALLS):
    x0 = i * PITCH
    parts.append(box(x0, 0, 0, LEG, LEG, PL))                     # plate
    parts.append(box(x0, 0, PL - 0.01, LEG, t, H))                 # leg along X
    parts.append(box(x0, 0, PL - 0.01, t, LEG, H))                 # leg along Y
    parts.append(text7(str(lines), x0 + 6.0, 5.0, PL, 0.4, h=5.0, w=3.0, st=1.0))
save(fuse(parts), a.out, {"walls": [{"lines": l, "thickness_mm": t} for l, t in WALLS], "height_mm": H})
