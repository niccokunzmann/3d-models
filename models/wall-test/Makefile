# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# wall-test: a calibration print (see generate.py and README.md).   make help
MODEL    := wall-test
# up to four lines become walls (the slicer then lays 1, 2, 3, 4 lines for 0.5, 1.0, 1.4, 1.8 mm)
TESTSET  := wall_line_count=4 infill_sparse_density=0
LAYERS   := 0.3,1.0,5.0
include ../../tools/calibration.mk
