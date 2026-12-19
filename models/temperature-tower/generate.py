# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Temperature tower: finds the nozzle temperature for thin single-line walls.

    ../../.venv/bin/python generate.py --out export/temperature-tower-v<N>-<range>.stl   (+ export/levels.json)

The geometry is the shared minimal test tower (tools/test-tower.py): a 20 mm single-line tube with
the temperature on the front and a 6 mm pin behind it that the nozzle travels to every layer.
make gcode prints each level at its temperature (tools/gcode-temps.py). Version 1 (git tag
temperature-tower-v1) was a bigger tube with overhang bumps, made by this file itself.
"""
import os, subprocess, sys

VERSION = 2
VALUES = "220,215,210,205,200,195,190"   # nozzle C per level, bottom first
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "..", "tools", "test-tower.py")
name = "temperature-tower-v%d" % VERSION
cmd = [sys.executable, TOOL, "--values", VALUES, "--key", "temp_C",
       "--out", os.path.join(HERE, "export", name + ".stl"),
       "--levels", os.path.join(HERE, "export", "levels.json"), "--title", name.replace("-", " ")] + sys.argv[1:]
sys.exit(subprocess.call(cmd))
