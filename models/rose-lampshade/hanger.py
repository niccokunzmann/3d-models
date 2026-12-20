# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Hanger ring of the rose lamp shade: it hangs the shade from a UK B22 lampholder on three strings.

    ../../.venv/bin/python hanger.py export/rose-lampshade-v1-strings.json export/rose-lampshade-v1-hanger.stl

A flat disc with the 29.5 mm hole of the lampholder's shade ring (the ring screws on under it and clamps
it) and three arms. Each arm ends above one of the string holes of the rose (angles and radius from the
JSON that generate.py writes), with a hole for the string, so the strings hang straight down past the
petal tips. The bulb goes in through the open top of the rose: the shade hangs on its strings, apart from
the lampholder. Printed flat, solid enough to carry the shade.
"""

import json
import math
import sys

from build123d import Align, Box, Circle, Cylinder, Location, Pos, Rot, export_stl, extrude, fillet, Sketch

HOLDER_HOLE = 29.5   # UK B22 lampholder: the shade ring's thread passes through
DISC = 50.0          # outer diameter of the centre disc (the shade ring is about 39 mm across)
THICK = 3.2          # the shade ring clamps this; with the ribs the arms do not bend
ARM_W = 9.0
RIB_H = 3.0          # a rib on top of each arm
PAD = 11.0           # round end of an arm
STRING_HOLE = 3.0


def main(src, out):
    s = json.load(open(src))
    ra = float(s["arm_radius_mm"])
    sk = Sketch() + Circle(DISC / 2)
    for h in s["holes"]:
        a = float(h["angle_deg"])
        sk += Rot(0, 0, a) * Pos(ra / 2, 0) * __import__("build123d").Rectangle(ra, ARM_W)
        sk += Rot(0, 0, a) * Pos(ra, 0) * Circle(PAD / 2)
    part = extrude(sk, THICK)
    for h in s["holes"]:
        a = float(h["angle_deg"])
        r0, r1 = DISC / 2 - 2, ra - PAD / 2 - 1          # rib along the arm, clear of the disc's hole and the pad
        part += Rot(0, 0, a) * Pos((r0 + r1) / 2, 0, THICK) * Box(r1 - r0, 2.4, RIB_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        part -= Rot(0, 0, a) * Pos(ra, 0, 0) * Cylinder(STRING_HOLE / 2, 40)
    part -= Cylinder(HOLDER_HOLE / 2, 40)
    export_stl(part, out)
    bb = part.bounding_box()
    print("HANGER " + json.dumps({"arm_radius_mm": ra, "span_mm": round(bb.size.X, 1), "height_mm": round(bb.size.Z, 1),
                                  "volume_cm3": round(part.volume / 1000, 2), "out": out}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
