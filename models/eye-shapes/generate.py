#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# SPDX-License-Identifier: GPL-3.0-or-later
"""Eye shapes for expressions: a table (SVG, in mm) of mirrored pairs in several sizes.

The outlines are redrawn from a pencil sketch, in sketch units (1 unit = 0.0456 mm on paper;
only the proportions matter). Every eye is ONE closed path with its final coordinates in mm
(no transforms, no strokes), so it can be extruded or cut as it is.

Usage: python3 generate.py [output.svg]
"""
import math
import sys
from pathlib import Path

SIZES = [5, 6, 7, 8, 9, 10]  # mm, the longer side of one eye (without the lashes)
GAP = 0.4                    # between the two eyes, as a part of the size
KAPPA = 4 / 3


def smooth(points):
    """Closed outline through points; (x, y, 1) is a corner. Returns cubic segments."""
    n, segs = len(points), []

    def tangent(i):
        a, b = points[i - 1], points[(i + 1) % n]
        return ((b[0] - a[0]) / 6, (b[1] - a[1]) / 6)

    for i in range(n):
        p, q = points[i], points[(i + 1) % n]
        third = ((q[0] - p[0]) / 3, (q[1] - p[1]) / 3)
        t0 = third if len(p) == 3 else tangent(i)
        t1 = third if len(q) == 3 else tangent((i + 1) % n)
        segs.append((p[:2], (p[0] + t0[0], p[1] + t0[1]), (q[0] - t1[0], q[1] - t1[1]), q[:2]))
    return segs


def line(p, q):
    return [(p, tuple(a + (b - a) / 3 for a, b in zip(p, q)),
             tuple(a + (b - a) * 2 / 3 for a, b in zip(p, q)), q)]


def polygon(points):
    return [s for i, p in enumerate(points) for s in line(p, points[(i + 1) % len(points)])]


def arc(c, r, a0, a1):
    """Circle arc from angle a0 to a1 (radians) as cubics."""
    n = max(1, math.ceil(abs(a1 - a0) / (math.pi / 2) - 1e-9))
    d = (a1 - a0) / n
    k = KAPPA * math.tan(d / 4) * r
    segs = []
    for i in range(n):
        a, b = a0 + i * d, a0 + (i + 1) * d
        p = (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
        q = (c[0] + r * math.cos(b), c[1] + r * math.sin(b))
        segs.append((p, (p[0] - k * math.sin(a), p[1] + k * math.cos(a)),
                     (q[0] + k * math.sin(b), q[1] - k * math.cos(b)), q))
    return segs


def bar(p, q, width):
    """Bar with round ends."""
    a, r = math.atan2(q[1] - p[1], q[0] - p[0]), width / 2
    end, start = arc(q, r, a - math.pi / 2, a + math.pi / 2), arc(p, r, a + math.pi / 2, a + 3 * math.pi / 2)
    return end + line(end[-1][3], start[0][0]) + start + line(start[-1][3], end[0][0])


def cross(p, q, r, s, width):
    """Bars p-q and r-s as one outline with 12 corners; p, r, q, s go round the centre."""
    ends = [p, r, q, s]
    den = (p[0] - q[0]) * (r[1] - s[1]) - (p[1] - q[1]) * (r[0] - s[0])
    m, k = p[0] * q[1] - p[1] * q[0], r[0] * s[1] - r[1] * s[0]
    c = ((m * (r[0] - s[0]) - (p[0] - q[0]) * k) / den, (m * (r[1] - s[1]) - (p[1] - q[1]) * k) / den)
    h, out = width / 2, []
    dirs = [((e[0] - c[0]) / math.dist(e, c), (e[1] - c[1]) / math.dist(e, c)) for e in ends]
    for i, (e, u) in enumerate(zip(ends, dirs)):
        v = dirs[(i + 1) % 4]
        side = (-u[1], u[0])  # towards the next arm (clockwise on the page)
        out += [(e[0] - h * side[0], e[1] - h * side[1]), (e[0] + h * side[0], e[1] + h * side[1])]
        f = h / (u[0] * v[1] - u[1] * v[0])  # the inner corner is h away from both bars
        out.append((c[0] + f * (u[0] + v[0]), c[1] + f * (u[1] + v[1])))
    return polygon(out)


def lashes(c, r, tips, width):
    """Circle with lashes to the points in tips (clockwise), one outline."""
    segs, h, half = [], width / 2, math.asin(width / 2 / r)
    angles = [math.atan2(t[1] - c[1], t[0] - c[0]) for t in tips]
    for i, (t, a) in enumerate(zip(tips, angles)):
        cap = arc(t, h, a - math.pi / 2, a + math.pi / 2)
        after = angles[i + 1] if i + 1 < len(tips) else angles[0] + 2 * math.pi
        body = arc(c, r, a + half, after - half)
        foot = (c[0] + r * math.cos(a - half), c[1] + r * math.sin(a - half))
        segs += line(foot, cap[0][0]) + cap + line(cap[-1][3], body[0][0]) + body
    return segs


BODY = ((176, 230), 117)
# name, label, outline as drawn (= the eye on the right side of the picture)
SHAPES = [
    ("round", "round", arc((200, 200), 140, 0, 2 * math.pi)),
    ("lashes", "lashes", lashes(*BODY, [(264, 54), (308, 104), (331, 170)], 24)),
    ("half", "half closed", smooth([(17, 112, 1), (374, 136, 1), (380, 165), (330, 235), (225, 285),
                                    (120, 255), (45, 180)])),
    ("slant", "slanted", smooth([(120, 105, 1), (285, 240, 1), (250, 275), (185, 295), (143, 280),
                                 (118, 225), (112, 160)])),
    ("bowl", "bowl", smooth([(88, 200, 1), (110, 250), (145, 278), (195, 283), (245, 270), (280, 245),
                             (298, 180), (302, 112, 1), (250, 165), (185, 196), (130, 203)])),
    ("bowl-pointed", "bowl, pointed", smooth([(100, 186, 1), (125, 243), (185, 265), (255, 278), (297, 272, 1),
                                              (313, 210), (290, 120, 1), (250, 175), (195, 215, 1), (150, 202)])),
    ("arc-small", "arc, small", smooth([(115, 262, 1), (108, 200), (128, 152), (165, 132), (210, 145),
                                        (250, 195), (288, 252, 1), (265, 265, 1), (215, 218), (175, 202),
                                        (145, 215), (128, 250, 1)])),
    ("arc-wide", "arc, wide", smooth([(30, 280, 1), (55, 205), (100, 140), (165, 110), (230, 118), (300, 165),
                                      (350, 235), (355, 282, 1), (290, 240), (230, 222), (165, 215),
                                      (100, 225), (60, 245)])),
    ("closed", "closed", bar((108, 211), (290, 192), 24)),
    ("cross", "cross", cross((108, 90), (290, 318), (302, 108), (93, 302), 46)),
]


def bounds(segs):
    pts = [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
                 for a, b, c, d in zip(*s)) for s in segs for t in (i / 24 for i in range(25))]
    xs, ys = zip(*pts)
    return min(xs), min(ys), max(xs), max(ys)


def path(segs, f):
    """SVG path data; f maps sketch points to the page."""
    num = lambda p: "{:.3f},{:.3f}".format(*f(p))
    return "M" + num(segs[0][0]) + "".join(
        " C" + " ".join(num(p) for p in s[1:]) for s in segs) + " Z"


def table():
    left, top, label = 12, 14, 27
    widths = [s * (2 + GAP) + 6.5 for s in SIZES]
    heights = [16 if name == "lashes" else 14 for name, *_ in SHAPES]
    right, bottom = left + label + sum(widths), top + 9 + sum(heights)
    eyes, text, rules = [], [], []
    x = left + label
    for size, w in zip(SIZES, widths):
        text.append(f'<text x="{x + w / 2:.2f}" y="{top + 6}" text-anchor="middle">{size} mm</text>')
        rules.append(f"M{x:.2f},{top} V{bottom}")
        x += w
    y = top + 9
    for (name, title, segs), h in zip(SHAPES, heights):
        text.append(f'<text x="{left}" y="{y + h / 2 + 1.2:.2f}">{title}</text>')
        rules.append(f"M{left},{y} H{right:.2f}")
        x0, y0, x1, y1 = bounds(segs)
        cx, cy, unit = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0)
        if name == "lashes":  # the size is the eye, the lashes stick out
            cx, unit = BODY[0][0], 2 * BODY[1]
        x = left + label
        for size, w in zip(SIZES, widths):
            k, off = size / unit, size * (1 + GAP) / 2
            mx, my = x + w / 2, y + h / 2
            eyes.append(f'<g id="{name}-{size}mm">')
            for side, sign in (("left", -1), ("right", 1)):
                d = path(segs, lambda p: (mx + sign * (off + (p[0] - cx) * k), my + (p[1] - cy) * k))
                eyes.append(f'  <path id="{name}-{size}mm-{side}" d="{d}"/>')
            eyes.append("</g>")
            x += w
        y += h
    rules.append(f"M{left},{bottom} H{right:.2f}")
    W, H = right + left, bottom + top
    nl = "\n"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!-- SPDX-FileCopyrightText: 2026 Nicco Kunzmann -->
<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<svg xmlns="http://www.w3.org/2000/svg" width="{W:.2f}mm" height="{H:.2f}mm" viewBox="0 0 {W:.2f} {H:.2f}">
<title>Eye shapes for expressions, mirrored pairs, {SIZES[0]} to {SIZES[-1]} mm</title>
<g id="table" fill="none" stroke="#bbb" stroke-width="0.15"><path d="{' '.join(rules)}"/></g>
<g id="labels" fill="#555" font-family="sans-serif" font-size="3.4">
{nl.join(text)}
</g>
<g id="eyes" fill="#000">
{nl.join(eyes)}
</g>
</svg>
"""


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "export/eye-shapes-v1.svg"
    out.write_text(table())
    print(out)
