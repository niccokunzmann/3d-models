# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# overhang-test: a calibration print (see generate.py and README.md).   make help
MODEL    := overhang-test
# fins of one and four lines: two walls, no infill (the profile's); they need overhangs on purpose
TESTSET  := wall_line_count=2 infill_sparse_density=0
CHECK    := no
LAYERS   := 0.3,1.5,4.0,8.0
include ../../tools/calibration.mk
