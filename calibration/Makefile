# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Calibration prints and results for one printer and one filament.   make help
PRINTER  ?= anycubic-vyper
FILAMENT ?= geeetech-wood-walnut
TESTS    := temperature-tower retraction-tower overhang-test wall-test size-test fit-test
PASS      = PRINTER=$(PRINTER) FILAMENT=$(FILAMENT)

.PHONY: help gcode sd new report check list
help:
	@echo "Calibration for PRINTER=$(PRINTER) FILAMENT=$(FILAMENT) (set both to change)"
	@echo "make gcode    slice all tests ($(TESTS)); each is checked by the G-code lint"
	@echo "make sd       copy all their G-code to the SD card"
	@echo "make list     the G-code file names"
	@echo "make new      start results/$(PRINTER)/$(FILAMENT).yaml (fill in what you measure)"
	@echo "make report   what the results mean, and suggested settings"
	@echo "make check    every results and filament file is valid YAML"
	@echo "One test: make -C ../models/<test> help"

gcode:
	for t in $(TESTS); do $(MAKE) -C ../models/$$t model gcode $(PASS) || exit 1; done
sd:
	for t in $(TESTS); do $(MAKE) -C ../models/$$t sd $(PASS) || exit 1; done
list:
	@for t in $(TESTS); do $(MAKE) -s -C ../models/$$t name $(PASS); done
new:
	python3 -I ../tools/calibration.py new $(PRINTER) $(FILAMENT)
report:
	python3 -I ../tools/calibration.py report $(PRINTER) $(FILAMENT)
check:
	python3 -I ../tools/calibration.py check
