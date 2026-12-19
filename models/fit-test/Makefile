# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# fit-test: a calibration print (see generate.py and README.md).   make help
MODEL    := fit-test
# stiff: three walls, 30 % infill; no travel may cross the slot
TESTSET  := wall_line_count=3 infill_sparse_density=30
EXTRACHECK = python3 -I $(TOOLS)/gcode-keepout.py $@ $(STL) export/keepout.json
LAYERS   := 0.3,1.0,3.0,5.3,6.5
include ../../tools/calibration.mk
