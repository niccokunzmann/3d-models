# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Small helpers for the calibration test parts (build123d, run with .venv/bin/python).

All sizes in mm. Parts stand on z = 0. Text is 7-segment, made of boxes, so it prints with
straight lines and needs no font: digits, '-', '+', '.'.
"""
import json, os
from build123d import Align, Box, Plane, Polygon, Pos, Part, extrude, export_stl

MIN3 = (Align.MIN, Align.MIN, Align.MIN)
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
       "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g"}


def box(x, y, z, dx, dy, dz):
    """Axis-aligned box from its lowest corner."""
    return Pos(x, y, z) * Box(dx, dy, dz, align=MIN3)


def fuse(parts):
    out = None
    for p in parts:
        out = p if out is None else out + p
    return out


def prism(points, z0, h):
    """Extrude a polygon in XY (list of (x, y), either direction) from z0 up by h."""
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]))
    if area < 0:
        points = points[::-1]                         # counter-clockwise: the face points up (+Z)
    return Pos(0, 0, z0) * extrude(Polygon(*points, align=None), amount=h)


def prism_yz(points, x0, w):
    """Extrude a polygon given in (y, z) along +X from x0 by w (for leaning fins)."""
    return Pos(x0, 0, 0) * extrude(Plane.YZ * Polygon(*points, align=None), amount=w)


def glyph_width(ch, w, st):
    return st if ch == "." else w


def text_width(txt, w=2.6, st=0.8, gap=0.8):
    return sum(glyph_width(c, w, st) for c in txt) + gap * (len(txt) - 1)


def text7(txt, x, y, z, depth, h=4.0, w=2.6, st=0.8, gap=0.8):
    """7-segment text as boxes: lower left corner at (x, y), reading along +X, upright toward +Y,
    from z up by depth (raise it on a surface, or subtract it to engrave)."""
    boxes = []
    for ch in txt:
        if ch == ".":
            boxes.append(box(x, y, z, st, st, depth))
        elif ch == "+":
            boxes.append(box(x, y + h / 2 - st / 2, z, w, st, depth))
            boxes.append(box(x + w / 2 - st / 2, y + h / 2 - w / 2, z, st, w, depth))
        else:
            s = {"a": (x, y + h - st, w, st), "d": (x, y, w, st), "g": (x, y + h / 2 - st / 2, w, st),
                 "b": (x + w - st, y + h / 2, st, h / 2), "c": (x + w - st, y, st, h / 2),
                 "f": (x, y + h / 2, st, h / 2), "e": (x, y, st, h / 2)}
            for c in SEG[ch]:
                boxes.append(box(s[c][0], s[c][1], z, s[c][2], s[c][3], depth))
        x += glyph_width(ch, w, st) + gap
    return fuse(boxes)


def save(part, out, report):
    """Write the STL and print a REPORT line (size, volume) for the Makefile log."""
    out = os.path.abspath(out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    export_stl(part, out, tolerance=0.005, angular_tolerance=0.1)
    bb = part.bounding_box()
    report = dict(stl=os.path.basename(out), size_mm=[round(bb.size.X, 2), round(bb.size.Y, 2), round(bb.size.Z, 2)],
                  volume_mm3=round(part.volume, 1), **report)
    print("REPORT", json.dumps(report))
    json.dump(report, open(os.path.join(os.path.dirname(out), "report.json"), "w"), indent=1)
    return report
