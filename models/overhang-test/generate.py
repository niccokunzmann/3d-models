# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Overhang test: from which angle does a wall need support?

    ../../.venv/bin/python generate.py --out export/overhang-test-v1.stl

Flat: two rows of small fins on a thin plate, each fin leaning out (toward +Y, the back) at
30, 35 ... 70 degrees from vertical, with the angle printed in front of it.
  front row  fins one line thick (0.5 mm), the way the lamp shades print
  back row   fins four lines thick (1.8 mm = 0.5 + 0.4 + 0.4 + 0.5), like a solid part
Each fin is 10 mm long along its slope, so even the flattest one stays small.
Look from the side: the steepest angle whose underside is still smooth is the limit.
"""
import argparse, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from math import radians, sin, cos
from calib_parts import box, fuse, prism_yz, text7, text_width, save

VERSION = 1
ANGLES = [30, 35, 40, 45, 50, 55, 60, 65, 70]
ROWS = [(1, 0.5), (4, 1.8)]          # lines, horizontal thickness of the fin, mm
ap = argparse.ArgumentParser()
ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "export", "overhang-test-v%d.stl" % VERSION))
a = ap.parse_args()

FW, GAP, SL, PL = 6.0, 2.5, 10.0, 0.8     # fin width (x), gap, length along the slope, plate
LBL, LH = 5.5, 4.0                         # label band in front of the fins, label height
ROW_PITCH = LBL + 1.8 + SL * sin(radians(max(ANGLES))) + 4.0
x_end = len(ANGLES) * (FW + GAP) - GAP
parts = []
for r, (lines, t) in enumerate(ROWS):
    y0 = r * ROW_PITCH + LBL                                  # fin base, front edge
    parts.append(box(-6.0, y0 - LBL, 0, x_end + 7.0, LBL + t + 1.0, PL))
    parts.append(text7(str(lines), -5.0, y0 - LBL + 0.8, PL, 0.4, h=LH))          # lines in this row
    for i, ang in enumerate(ANGLES):
        x = i * (FW + GAP)
        dy, dz = SL * sin(radians(ang)), SL * cos(radians(ang))
        parts.append(prism_yz([(y0, PL - 0.01), (y0 + t, PL - 0.01), (y0 + t + dy, PL + dz), (y0 + dy, PL + dz)], x, FW))
        lab = str(ang)
        parts.append(text7(lab, x + (FW - text_width(lab)) / 2, y0 - LBL + 0.8, PL, 0.4, h=LH))
save(fuse(parts), a.out, {"angles_deg": ANGLES, "rows": [{"lines": l, "thickness_mm": t} for l, t in ROWS]})
