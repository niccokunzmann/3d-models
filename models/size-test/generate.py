# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Size test: how big do 5, 10, 15 and 20 mm come out in X, Y and Z?

    ../../.venv/bin/python generate.py --out export/size-test-v1.stl

A stepped block, all steps flush in one corner: 20 x 20, 15 x 15, 10 x 10 and 5 x 5 mm, each step
5 mm tall, so the tops are at 5, 10, 15 and 20 mm. Measure each step's width in X (the raised
arrow on the lowest step points to +X) and in Y, and the height of each step's top above the bed.
Much less filament than four cubes, and the same twelve numbers.
"""
import argparse, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from calib_parts import box, fuse, prism, save

VERSION = 1
SIZES = [20.0, 15.0, 10.0, 5.0]
STEP = 5.0
ap = argparse.ArgumentParser()
ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "export", "size-test-v%d.stl" % VERSION))
a = ap.parse_args()

parts = [box(0, 0, i * STEP - (0.01 if i else 0), s, s, STEP + (0.01 if i else 0)) for i, s in enumerate(SIZES)]
parts.append(prism([(15.8, 5.5), (19.2, 7.5), (15.8, 9.5)], STEP - 0.01, 0.41))   # arrow to +X on the first step
save(fuse(parts), a.out, {"steps": [{"width_mm": s, "top_mm": (i + 1) * STEP} for i, s in enumerate(SIZES)]})
