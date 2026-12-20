# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Pick the frames for a scan: of every GROUP consecutive frames keep only the sharpest one.
A phone video has 30 frames a second that differ little; motion blur ruins some of them. Fewer, sharper
frames make COLMAP and OpenMVS much faster and the result better.

    scan-frames.py ALLDIR OUTDIR GROUP
"""

import shutil
import sys
from pathlib import Path

from PIL import Image, ImageFilter, ImageStat


def sharpness(p: Path) -> float:
    im = Image.open(p).convert("L")
    im.thumbnail((800, 800))
    return ImageStat.Stat(im.filter(ImageFilter.FIND_EDGES)).var[0]


src, out, group = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
frames = sorted(src.glob("*.jpg"))
kept = 0
for i in range(0, len(frames), group):
    best = max(frames[i : i + group], key=sharpness)
    shutil.copy(best, out / ("f%04d.jpg" % kept))
    kept += 1
print("kept %d of %d frames (the sharpest of every %d)" % (kept, len(frames), group))
