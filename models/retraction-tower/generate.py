# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Retraction tower: finds the retraction length that strings least on thin single-line walls.

    ../../.venv/bin/python generate.py            -> export/retraction-tower-v<N>.stl + export/levels.json

The geometry is the shared test tower (tools/test-tower.py, the same as the temperature tower):
a single-line tube with two free pins at the back that the nozzle travels to every layer.
Each level is labelled with its retraction length in mm; make gcode sets it (tools/gcode-retract.py).
"""
import os, subprocess, sys

VERSION = 2
VALUES = "8,9,10,11,12,13,14"            # retraction length per level, mm, bottom first
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "..", "tools", "test-tower.py")
name = "retraction-tower-v%d" % VERSION
cmd = [sys.executable, TOOL, "--values", VALUES, "--key", "retraction_mm",
       "--out", os.path.join(HERE, "export", name + ".stl"),
       "--levels", os.path.join(HERE, "export", "levels.json"), "--title", name.replace("-", " ")] + sys.argv[1:]
sys.exit(subprocess.call(cmd))
