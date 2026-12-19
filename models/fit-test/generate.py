# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Fit test: how much gap do two printed parts need to just slide together?

    ../../.venv/bin/python generate.py --out export/fit-test-v1.stl

Two parts: a block with a tapered slot (a long triangle, open at the front, closed at the back)
and a wedge with the same taper. Push the wedge in by hand until it is firm, then read the scale
on the wedge's top where it meets the block's front edge:

    reading = the gap (mm, total, both sides together) the model needs for the parts to just touch
    +1 ... the prints come out too big: give the model 1 mm more gap (0.5 mm per side)
     0 ... the prints are exact (the longest mark)
    -1 ... the prints come out too small

The taper is 1:20 per side (0.1 mm of width per 1 mm of length), so 0.1 on the scale is 1 mm of
travel: easy to read to about 0.05 mm. The slot is closed at the back and has a floor, so it cannot
bend open. The block has no engraving: every layer of it is one piece, so the nozzle never travels
across the slot (checked on the G-code with tools/gcode-keepout.py). The wedge has a chamfered foot
(no elephant foot) and stands 1 mm above the block; push it out from below through the floor hole.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from build123d import Axis, Pos, chamfer
from calib_parts import box, fuse, prism, text7, text_width, save

VERSION = 1
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--out", default=os.path.join(HERE, "export", "fit-test-v%d.stl" % VERSION))
ap.add_argument("--keepout", default=os.path.join(HERE, "export", "keepout.json"))
a = ap.parse_args()

TAPER = 0.05                   # per side: the half width shrinks 0.05 mm per mm -> width 0.1 per mm
W0, LS, END = 10.0, 31.0, 3.0  # slot width at the entry (x = 0), slot length, closed end wall
RAIL, FL, TOP = 5.0, 1.5, 5.5  # side walls, floor, block height
XB0, LW, WH = -12.0, 30.0, 6.5 # wedge back face at reading 0 (outside the slot), wedge length, height
GROOVE = 0.4                   # depth of the engraved scale on the wedge
hw = lambda x: W0 / 2 - TAPER * x                       # slot (and wedge) half width at x
LB, BW = LS + END, W0 + 2 * RAIL

block = box(0, -BW / 2, 0, LB, BW, TOP)
block = block - prism([(-1, hw(-1)), (LS, hw(LS)), (LS, -hw(LS)), (-1, -hw(-1))], FL, TOP)
block = block - box(12.0, -1.5, -1, 12.0, 3.0, FL + 2)                   # push-out hole in the floor

# wedge in reading-0 position: x from XB0 to XB0 + LW; s = x - XB0 runs from its back face
wedge = prism([(XB0, hw(XB0)), (XB0 + LW, hw(XB0 + LW)), (XB0 + LW, -hw(XB0 + LW)), (XB0, -hw(XB0))], 0, WH)
wedge = chamfer(wedge.edges().group_by(Axis.Z)[0], 0.5)
# scale: at reading r the block's front face (x = 0) meets the wedge at s = -XB0 + r / (2 * TAPER)
cuts = []
for k in range(-10, 11):
    x = XB0 + (-XB0 + (k / 10) / (2 * TAPER))           # in wedge coordinates at reading 0
    L = 5.0 if k == 0 else 3.5 if k % 5 == 0 else 2.0
    cuts.append(box(x - 0.25, hw(x) - L, WH - GROOVE, 0.5, L + 0.5, 1))   # notches open to the +Y edge
for r, txt in ((1, "+1"), (0, "0"), (-1, "-1")):
    x = XB0 + (-XB0 + r / (2 * TAPER))
    tw = text_width(txt, 2.0, 0.7, 0.5)
    x0 = min(max(x - tw / 2, XB0 + 0.8), XB0 + LW - tw - 0.8)
    cuts.append(text7(txt, x0, -hw(x0) + 1.0, WH - GROOVE, 1, h=3.0, w=2.0, st=0.7, gap=0.5))
wedge = wedge - fuse(cuts)
wedge = Pos(LB + 5.0 - XB0, 0, 0) * wedge               # printed behind the closed end

keep = {"note": "slot of the fit test, shrunk by 0.3 mm: no travel may cross it above the floor",
        "z_min": FL, "polygon": [[0.3, hw(0.3) - 0.3], [LS - 0.3, hw(LS - 0.3) - 0.3],
                                  [LS - 0.3, -hw(LS - 0.3) + 0.3], [0.3, -hw(0.3) + 0.3]]}
part = block + wedge
save(part, a.out, {"taper_per_side": TAPER, "slot_entry_mm": W0, "wedge_at_entry_mm": W0,
                   "wedge_back_mm": round(2 * hw(XB0), 2), "reading_range_mm": [-1, 1],
                   "block_mm": [LB, BW, TOP], "wedge_length_mm": LW})
bb = part.bounding_box()
keep["stl_min_xy"] = [round(bb.min.X, 3), round(bb.min.Y, 3)]
json.dump(keep, open(a.keepout, "w"), indent=1)
